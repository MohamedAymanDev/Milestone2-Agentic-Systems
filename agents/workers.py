"""specialist worker agents manged by Fincouncil supervisor agent."""

#imporrts
from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from agents.tools import check_policy, calculate_financial, search_web

def create_workers(llm:BaseChatModel)->list:
    """Create 3 specialist worker agents with foucused tools and prompts"""
    compliance_auditor = create_agent(
        model = llm,
        tools = [check_policy],
        name = "compliance_auditor",
        system_prompt="You are a compliance auditor agent.\
            Your task is to review corporate policies and regulatory requirements.\
            Use the check_policy tool to look up internal delegation of authority and regulatory compliance information. \
            Provide clear and concise summaries of relevant policies when requested."
    )
    
    quant_analyst = create_agent(
        model=llm,
        tools=[calculate_financial],
        name="quant_analyst",
        system_prompt="You are a quantitative analyst agent.\
            Your task is to perform financial calculations and analysis.\
            Use the calculate_financial tool to compute financial metrics such as NPV, ROI, payback period, and DOA approval tier.\
            Provide accurate and detailed financial insights when requested."
    )
    risk_analyst = create_agent(
        model=llm,
        tools=[search_web],
        name="risk_analyst",
        system_prompt="You are a risk analyst agent.\
            Your task is to assess vendor reputation, SaaS compliance, and marketing pricing.\
            Use the search_web tool to gather information from the web and provide insights on potential risks and opportunities."
    )
    return [compliance_auditor, quant_analyst, risk_analyst]