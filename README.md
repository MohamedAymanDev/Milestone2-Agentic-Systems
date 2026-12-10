# FinCouncil – AI-Powered Financial Decision System

An AI-powered multi-agent system designed to review business proposals, evaluate financial metrics, check corporate policies, and generate structured decision memos.

FinCouncil uses specialized AI agents coordinated through LangGraph to support financial decision-making while maintaining human oversight.

## Project Overview

Organizations receive business proposals that require financial analysis, policy compliance checks, and risk assessment.

FinCouncil automates parts of this review process through a multi-agent workflow.

Given a proposal, the system can:

- Analyze financial metrics such as ROI, NPV, and payback period.
- Check internal corporate policies.
- Evaluate Delegation of Authority (DOA) requirements.
- Research vendor reputation and market information.
- Assess proposal risks.
- Generate a structured decision memo.
- Identify cases requiring human approval.

## Architecture

The system is organized into three main layers:

### 1. Core Layer
Contains the business logic and data models.

- Pydantic models for proposal validation and decision memos.
- Financial calculations.
- Delegation of Authority rules.
- Human sign-off requirements.

### 2. Agents Layer
Contains the multi-agent workflow components.

- **Supervisor Agent:** Coordinates the review process.
- **Worker Agents:** Handle specialized review tasks.
- **Tools:** Provide policy lookup, financial calculations, and web search capabilities.

### 3. Infrastructure Layer
Handles application configuration and LLM integration.

- Environment-based configuration.
- Groq LLM integration.
- LangSmith tracing and observability.

## Tech Stack

- Python
- LangChain
- LangGraph
- LangGraph Supervisor
- Groq
- Pydantic
- Pydantic Settings
- LangSmith
- Docker

## Project Structure

```text
FinCouncil/
│
├── agents/
│   ├── supervisor.py
│   ├── workers.py
│   └── tools.py
│
├── core/
│   ├── models.py
│   └── rules.py
│
├── data/
│   ├── policies.json
│   └── sample_cases.json
│
├── infra/
│   ├── config.py
│   ├── llm.py
│   └── .env.example
│
├── tests/
│   └── test_models.py
│
├── main.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
└── README.md
```

## Getting Started

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd FinCouncil
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `infra/.env.example` as a reference.

Configure your required API keys and settings.

Never commit your `.env` file or expose API keys publicly.

### 5. Run the Application

```bash
python main.py --case 0
```

You can change the case index to run another sample proposal.

## Running with Docker

Build the Docker image:

```bash
docker build -t fincouncil:v1 .
```

Run the application:

```bash
docker run --rm --env-file .env fincouncil:v1 --case 0
```

## Observability

FinCouncil integrates with LangSmith to trace and monitor LLM execution.

This helps inspect agent interactions, execution traces, and application behavior.

## Human-in-the-Loop

FinCouncil is designed to support financial decision-making, not replace human authorities.

Proposals that require additional approval or review are flagged for human intervention.

## Current Development Status

The project is under active development.

Current focus areas include:

- Multi-agent orchestration.
- Financial rule validation.
- Policy compliance checks.
- Structured decision memo generation.
- Docker-based deployment.
- Testing and observability.

## Disclaimer

FinCouncil is an experimental decision-support system. Its outputs should be reviewed by qualified human decision-makers before any real financial or organizational action is taken.