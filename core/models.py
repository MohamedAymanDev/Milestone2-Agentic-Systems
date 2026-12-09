from typing import Literal
from pydantic import BaseModel, Field 

class ProposalInput(BaseModel):
    """
    input describing a business ,vendor , or proposal for thw ai council
    """
    title: str=Field(...,description="The title of the proposal")
    department: str=Field(...,description="The department associated with the proposal")
    vendor: str=Field(...,description="The vendor associated with the proposal")
    amount: float=Field(gt=0,description="The amount of the proposal")
    expected_annual_benefit: float=Field(gt=0,description="The expected annual benefit of the proposal")
    description: str=Field(...,description="A detailed description of the proposal")
    project_year:int = Field(...,description="number of year for project horizon")
    
class FinancialMetrics(BaseModel):
    """
    deterministic financial calculations for the proposal based on the input data
    """
    total_cost: float=Field(...,description="The total cost of the proposal")
    total_benefit: float=Field(...,description="The total benefit of the proposal")
    roi: float=Field(...,description="The return on investment of the proposal")
    net_benefit: float=Field(...,description="The net benefit of the proposal")
    payback_months: float=Field(...,description="The payback period in months for the proposal")
    npv: float=Field(...,description="The net present value of the proposal")
    
    
class DecisionMemo(BaseModel):
    """
    structured decision memo for the proposal based on the input data and financial metrics
    """    
    decision: Literal["approve", "reject"]=Field(...,description="The decision for the proposal")
    risk_level: Literal["low", "medium", "high"]=Field(...,description="The risk level of the proposal")
    doa_tier: Literal["tier1", "tier2", "tier3"]=Field(...,description="The delegation of authority tier for the proposal")
    need_human_review: bool=Field(...,description="Whether the proposal needs human review")
    executive_summary: str=Field(...,description="A brief executive summary of the proposal")
    recommendation_action: str=Field(...,description="The recommended action for the proposal")
    
    
    
class AgentStepTrace(BaseModel):
    """
    human readable log entry of one agent tool for ui and cli display

    """
    speaker:str=Field(...,description="speaker of agent step trace")
    step_type:Literal["tool","reasoning"]=Field(...,description="type of agent step trace")
    content:str=Field(...,description="content of agent step trace")
    
    
class CouncilResult(BaseModel):
    """
    complete output returned by ai council for a proposal 
    """
    proposal_input: ProposalInput
    memo: DecisionMemo
    trace: list[AgentStepTrace]=Field(default_factory=list) 