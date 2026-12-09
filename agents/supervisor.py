"""Supervisor orchestration graph and the main run_council() entrypoint."""

#imporrt
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage , HumanMessage
from langgraph_supervisor import create_supervisor
from pydantic import BaseModel , Field

from agents.workers import create_workers
from core.models import AgentStepTrace , CouncilResult ,DecisionMemo , ProposalInput
from core.rules import evaluate_signoff_requirements ,get_doa_tier
# from infra.config import get_settings
# from infra.llm import get_qroq_llm

SUPERVISOR_PROMPT = str ="""
You are the chair (supervisor) of Fincouncil , an investment and complianca commitee.
For each proposal:
1. Delegate to `compliance_auditor` to check DoA and regulatory rules.
2. Delegate to `quant_analyst` to calculate NPV , ROI % ,payback months , DoA tier
3. Delegate to `market_researcher` to check external vendor/market context.
4. one all three specialist have reported back, write a concise committee summary convering:
    - Recommended decision [APPROVE,APPROVE_WITH_CONDITIONS,REJECT,or ESCALATE]
    - Risk level (LOW,MEDIUM,or HIGH)
    - key compliance , financial , and market finding
    - Required next actions.
Do not repeat worker call once you their reports.    

"""
class _MemoDraft(BaseModel):
   """Schema used to convert the commitee discussion into a typed DecisoinMemo"""
   decisoin: str =Field(
       default='ESCALATE',
       description='One of :APPROVE,APPROVE_WITH_CONDITIONS,REJECT, ESCALATE'
   ) 
   risk_level: str =Field(
       default='MEDIUM',
       description='one of: LOW,MEDIUM, HIGH '
   )
   executive_summary:str
   complianca_findings: list[str] = Field(default_factory=list)
   financial_findings: list[str] = Field(default_factory=list)
   market_findings = list[str] = Field(default_factory=list)
   recommended_actions:list[str] = Field(default_factory=list)
   
def build_council_graph(llm:BaseChatModel):
    """Build and compile and LangGraph Supervisor workflow.
    Accepting `llm` as an argument (Dependenacy Injection) lets test swap in a fake LLM.
    """   
    workers = create_workers(llm)
    workflow = create_supervisor(
        agents=workers,
        model=llm,
        prompt=SUPERVISOR_PROMPT,
        supervisor_name='council_chair',
        output_mode='full_history'
    )
    return workflow.compile()


def format_proposal_prompt(proposal:ProposalInput)-> str:
    """Format a ProposalInput into a clear prompt for Supervisor."""
    return(
        f"Review this prposal:\n"
        f"- Title: {proposal.title}\n"
        f"- Department: {proposal.department}\n"
        f"- Vendor: {proposal.vendor}\n"
        f"- Cost (USD): ${proposal.amount:,.2f}\n"
        f"Expexted Annual Benefit (USD): ${proposal.expected_annual_benefit:,.2f}\n"
        f"- Project Horizon : {proposal.project_year}years\n"
        f"- Details : {proposal.description}"
    )
    
  
def extract_trac(messages:list[BaseMessage])-> list[AgentStepTrace]:
    """Convert LangGraph ,essage into a clean , readable trace for UI/CLI."""
    trace: list[AgentStepTrace]=[]
    for msg in messages:
        speaker = getattr(msg,"name",None) or msg.type
        content = str(msg.content).strip()
        tool_calls = getattr(msg,"tool_calls",None)or []
        
        
        if tool_calls:
            calls_desc = ", ".join(f"{tc['name']}({tc.get('args', {})})" for tc in tool_calls)
            trace.append(AgentStepTrace(speaker=speaker,step_type="tool_call",content=calls_desc))
        elif content:
            trace.append(AgentStepTrace(speaker=speaker,step_type=msg.type,content=calls_desc))    
    return trace

def _Synthesize_memo(
    llm:BaseChatModel,
    proposal:ProposalInput,
    message:list[BaseMessage],
)-> DecisionMemo:
    """Extract a structured DesioinMemo and apply deterministic Core rules"""
    doa_tier = get_doa_tier(proposal.amount)
    final_text = str(message[-1].content).strip() if message else "No Committee output "
    
    try:
        structured_llm = llm.with_structured_output(-_MemoDraft)
        draft = structured_llm.invoke(
            [
                HumanMessage{
                    content=(
                        "convert this FinCouncil review into the required structured memo.\n\n"
                        f"Prposal:{proposal.title}(${prposal.amount:,.2f})\n\n"
                        f"Committee Output:\n{final_text}"
                    )
                }
            ]
        )
        decision = (
            draft.decision
            if draft.decision in {"APPROVE", "APPROVE_WITH_CONDITIONS", "REJECT", "ESCALATE"}
            else "ESCALATE"
        )
        risk_level = draft.risk_level if draft.risk_level in {"LOW", "MEDIUM", "HIGH"} else "MEDIUM"
        summary = draft.executive_summary
        compliance_findings = draft.compliance_findings
        financial_findings = draft.financial_findings
        market_findings = draft.market_findings
        recommended_actions = draft.recommended_actions

    except Exception:
            # Fallback if a fake/minimal LLM does not implement structured output
            decision = "APPROVE_WITH_CONDITIONS"
            risk_level = "MEDIUM"
            summary = final_text
            compliance_findings = []
            financial_findings = []
            market_findings = []
            recommended_actions = ["Review detailed agent trace before final sign-off."]    

        needs_signoff, signoff_reason = evaluate_signoff_requirement(
        amount_usd=proposal.amount,
        decision=decision,
        risk_level=risk_level,
    )

    return DecisionMemo(
        decision=decision,
        risk_level=risk_level,
        doa_tier=doa_tier,
        needs_human_review=needs_signoff,
        signoff_reason=signoff_reason,
        executive_summary=summary,
        compliance_findings=compliance_findings,
        financial_findings=financial_findings,
        market_finding=market_findings,
        recommended_action=recommended_actions,
    )
        
        
