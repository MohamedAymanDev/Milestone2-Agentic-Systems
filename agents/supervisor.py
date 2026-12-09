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