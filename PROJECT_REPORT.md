# LangGraph Insurance Claims Processing System - Project Report

## Executive Summary

The Insurance Claim Processing System is an advanced multi-agent workflow application built with LangGraph StateGraph, demonstrating sophisticated AI-powered insurance claim processing with specialized agents, conditional routing, and human-in-the-loop review capabilities. This Python-based system showcases modern agentic AI architecture for BFSI (Banking, Financial Services, and Insurance) use cases.

## Project Overview

**Project Name:** Insurance Claim Processing System  
**Technology Stack:** Python 3.9+, LangGraph, Streamlit  
**Type:** Multi-Agent AI Workflow System  
**Framework:** LangGraph StateGraph  
**Purpose:** Insurance claim processing with AI agents and human review

## Technology Stack

### Core Technologies
- **Python 3.9+** - Programming language
- **LangGraph (>=0.2.0)** - Multi-agent workflow framework
- **LangChain (>=0.3.0)** - LLM integration framework
- **LangChain OpenAI (>=0.2.0)** - OpenAI integration
- **Streamlit (>=1.29.0)** - Web UI framework
- **python-dotenv (>=1.0.0)** - Environment variable management

### AI/ML Components
- **StateGraph** - LangGraph's state management system
- **TypedDict** - Structured state definition
- **Conditional Routing** - Dynamic workflow branching
- **Multi-Agent Architecture** - Specialized agent nodes

## Architecture & Components

### Project Structure
```
langgraph-insurance-claims/
├── src/
│   ├── __init__.py                    # Package initialization
│   ├── state.py                       # ClaimState TypedDict definition
│   ├── nodes.py                       # Graph node implementations
│   ├── graph.py                       # StateGraph with conditional routing
│   └── app.py                         # Streamlit web application
├── data/                              # Data storage directory
├── venv/                              # Python virtual environment
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variables template
└── README.md                          # Project documentation
```

### Core Components

#### 1. State Management (`state.py`)
- **ClaimState**: TypedDict defining the shared state across all agents
- Contains 20+ fields for claim information, validation results, fraud scores, risk assessment, and audit trails
- Ensures consistent data flow between agents

#### 2. Agent Nodes (`nodes.py`)
Seven specialized AI agents implemented as graph nodes:

- **Claim Validation Node**: Validates mandatory fields, dates, amounts, and claim types
- **Policy Verification Node**: Checks policy eligibility, active status, premium payments, and coverage limits
- **Document Verification Node**: Verifies document availability (hospital reports, repair bills, police FIR, images)
- **Fraud Detection Node**: Identifies suspicious patterns (duplicate claims, high amounts, repeated claims, suspicious text)
- **Risk Assessment Node**: Calculates risk level based on fraud score, policy results, claim amount, and claim type
- **Recommendation Node**: Generates AI recommendations based on all prior node outputs
- **Human Review Node**: Manual decision workflow for reviewer actions and comments

#### 3. Graph Workflow (`graph.py`)
- **StateGraph**: Orchestrates the multi-agent workflow
- **Conditional Routing**: Dynamic path selection based on business rules
- **Edge Logic**: Six conditional edges for intelligent workflow branching
- **Process Function**: Main entry point for claim processing

#### 4. Web Interface (`app.py`)
Streamlit-based UI with four main pages:
- **Claim Submission**: Form for submitting new insurance claims
- **Agent Dashboard**: Real-time view of agent outputs and graph progression
- **Manual Review Queue**: Interface for human review of flagged claims
- **Claim History**: Audit trail showing all processed claims

## Multi-Agent Workflow Design

### Agent Responsibilities

#### 1. Claim Validation Agent
- Validates mandatory fields (claim_id, customer_name, policy_number)
- Checks date validity (incident date not in future)
- Validates claim amount (positive values)
- Verifies claim type (HEALTH, MOTOR, HOME, TRAVEL, LIFE)
- Sets validation_status and validation_reason

#### 2. Policy Verification Agent
- Checks policy eligibility against database
- Verifies policy active status
- Validates premium payment status
- Checks coverage amount limits
- Sets policy_status, coverage_amount, and policy_eligible

#### 3. Document Verification Agent
- Verifies required documents based on claim type
- Type-specific document requirements:
  - HEALTH: hospital_report, medical_bills, discharge_summary
  - MOTOR: repair_bill, police_fir, vehicle_images
  - HOME: damage_report, repair_estimate, police_fir
  - TRAVEL: medical_report, travel_tickets, police_report
  - LIFE: death_certificate, medical_records, identity_proof
- Sets missing_documents list

#### 4. Fraud Detection Agent
- Calculates fraud score (0-100)
- Identifies fraud indicators:
  - Duplicate claims detection
  - Unusually high claim amounts
  - Repeated claims from same customer
  - Suspicious text patterns in description
- Sets fraud_score and fraud_indicators

#### 5. Risk Assessment Agent
- Calculates comprehensive risk score (0-100)
- Determines risk level (LOW, MEDIUM, HIGH)
- Considers multiple factors:
  - Fraud score weight
  - Policy eligibility result
  - Claim amount magnitude
  - Claim type risk factor
- Sets risk_score and risk_level

#### 6. Recommendation Agent
- Generates final recommendation (APPROVE, REJECT, MANUAL_REVIEW)
- Provides detailed recommendation_reason
- Synthesizes all previous agent outputs
- Sets recommendation field

#### 7. Human Review Agent
- Provides manual review interface
- Captures reviewer_decision (APPROVE, REJECT, REQUEST_INFO)
- Records reviewer_comments
- Updates final_decision based on human input
- Adds to audit_log

### Conditional Routing Logic

The system uses intelligent conditional routing to determine workflow paths:

1. **After Claim Validation**:
   - If INVALID → Recommendation/REJECTED path
   - If VALID → Continue to Policy Verification

2. **After Policy Verification**:
   - If not eligible → Recommendation/REJECTED path
   - If eligible → Continue to Document Verification

3. **After Document Verification**:
   - If missing mandatory documents → Human Review Node
   - If all documents present → Continue to Fraud Detection

4. **After Fraud Detection**:
   - If fraud_score > 60 → Human Review Node
   - If fraud_score ≤ 60 → Continue to Risk Assessment

5. **After Risk Assessment**:
   - If risk_score < 40 → END with APPROVED (auto-approve)
   - If risk_score 40-70 → Human Review Node
   - If risk_score > 70 → Human Review Node or REJECTED path

6. **After Recommendation**:
   - If MANUAL_REVIEW → Human Review Node
   - If APPROVE/REJECT → Set final_decision

## State Management

### ClaimState Fields

**Basic Claim Information:**
- claim_id, customer_name, policy_number
- claim_type, claim_amount, incident_date, description
- documents_uploaded, created_at

**Validation Outputs:**
- validation_status (VALID/INVALID)
- validation_reason

**Policy Outputs:**
- policy_status (ACTIVE/INACTIVE)
- coverage_amount
- policy_eligible (True/False)

**Document Verification:**
- missing_documents (list)

**Fraud Detection:**
- fraud_score (0-100)
- fraud_indicators (list)

**Risk Assessment:**
- risk_score (0-100)
- risk_level (LOW/MEDIUM/HIGH)

**Recommendation:**
- recommendation (APPROVE/REJECT/MANUAL_REVIEW)
- recommendation_reason

**Human Review:**
- reviewer_decision
- reviewer_comments

**Final:**
- final_decision (APPROVED/REJECTED/PENDING_REVIEW)
- audit_log (list of workflow steps)

## Features

### 1. Multi-Agent Processing
- Seven specialized AI agents working in sequence
- Each agent has specific responsibilities and expertise
- Shared state ensures consistent information flow

### 2. Intelligent Conditional Routing
- Dynamic workflow paths based on business rules
- Automatic approval for low-risk claims
- Human review for ambiguous or high-risk cases
- Automatic rejection for clearly invalid claims

### 3. Comprehensive Fraud Detection
- Multiple fraud detection algorithms
- Pattern recognition for suspicious activities
- Score-based fraud assessment (0-100)

### 4. Risk Assessment Engine
- Multi-factor risk calculation
- Weighted scoring system
- Risk level categorization (LOW/MEDIUM/HIGH)

### 5. Human-in-the-Loop Review
- Manual review queue for flagged claims
- Reviewer decision capture
- Comments and reasoning documentation
- Audit trail maintenance

### 6. Streamlit Web Interface
- Modern, user-friendly interface
- Four functional pages
- Real-time agent output visualization
- Interactive claim submission form

### 7. Audit Trail
- Complete workflow history
- Step-by-step processing log
- Decision rationale documentation
- Compliance and transparency support

## API & Usage

### Programmatic Usage

```python
from src.graph import process_claim

claim_data = {
    "claim_id": "CLAIM0001",
    "customer_name": "John Doe",
    "policy_number": "POL123456",
    "claim_type": "HEALTH",
    "claim_amount": 150000,
    "incident_date": "2024-01-15",
    "description": "Hospitalization due to accident",
    "documents_uploaded": ["hospital_report", "medical_bills", "discharge_summary"],
    "created_at": "2024-01-20 10:00:00"
}

result = process_claim(claim_data)
print(result['final_decision'])
print(result['audit_log'])
```

### Web Interface Usage

1. **Start the application:**
```bash
streamlit run src/app.py
```

2. **Access the UI:** http://localhost:8501

3. **Navigate between pages:**
   - Submit new claims
   - View agent outputs
   - Perform manual reviews
   - Check claim history

## Sample Test Data

### Approved Case (Low Risk)
```python
{
    "claim_id": "CLAIM0001",
    "customer_name": "Alice Smith",
    "policy_number": "POL123456",
    "claim_type": "HEALTH",
    "claim_amount": 100000,
    "incident_date": "2024-01-15",
    "description": "Routine medical checkup",
    "documents_uploaded": ["hospital_report", "medical_bills", "discharge_summary"]
}
```

### Rejected Case (Policy Not Eligible)
```python
{
    "claim_id": "CLAIM0002",
    "customer_name": "Bob Johnson",
    "policy_number": "POL345678",
    "claim_type": "HEALTH",
    "claim_amount": 200000,
    "incident_date": "2024-01-10",
    "description": "Emergency surgery",
    "documents_uploaded": ["hospital_report", "medical_bills"]
}
```

### Manual Review Case (High Risk)
```python
{
    "claim_id": "CLAIM0003",
    "customer_name": "Carol White",
    "policy_number": "POL123456",
    "claim_type": "MOTOR",
    "claim_amount": 600000,
    "incident_date": "2024-01-18",
    "description": "Suspicious accident - immediate claim",
    "documents_uploaded": ["repair_bill"]
}
```

## Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Virtual environment (recommended)

### Installation Steps

1. **Clone the repository:**
```bash
git clone <repository-url>
cd langgraph-insurance-claims
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key if needed
```

5. **Run the application:**
```bash
streamlit run src/app.py
```

## Learning Outcomes

This project demonstrates advanced AI/ML concepts:

1. **LangGraph StateGraph**: Multi-agent workflow orchestration
2. **Agent Design**: Specialized agents with specific responsibilities
3. **Conditional Routing**: Dynamic workflow branching
4. **State Management**: Shared state across agents
5. **Human-in-the-Loop**: AI + human collaboration
6. **Streamlit Integration**: Web UI for AI workflows
7. **BFSI Applications**: Insurance domain implementation

## Evaluation Criteria

- **LangGraph Design (30%)**: Correct StateGraph, nodes, edges, and conditional routing
- **Multi-Agent Thinking (20%)**: Clear separation of agent responsibilities and outputs
- **Streamlit UI (20%)**: Usable claim submission, dashboard, manual review, and history screens
- **HITL Flow (15%)**: Manual review queue and reviewer decision capture
- **Explainability (10%)**: Clear recommendation reason, fraud indicators, and risk score
- **Code Quality and Demo (5%)**: Readable code, sample data, and smooth execution

## Strengths & Advantages

### Technical Strengths
1. **Modern AI Architecture**: Uses cutting-edge LangGraph framework
2. **Multi-Agent Design**: Clear separation of concerns
3. **Conditional Routing**: Intelligent workflow automation
4. **Type Safety**: TypedDict for state management
5. **Web Interface**: Modern Streamlit UI

### Business Strengths
1. **Comprehensive Processing**: End-to-end claim workflow
2. **Fraud Detection**: Multi-factor fraud assessment
3. **Risk Management**: Sophisticated risk scoring
4. **Human Oversight**: Critical decision review
5. **Audit Trail**: Complete compliance support

### Educational Strengths
1. **Agentic AI**: Practical multi-agent implementation
2. **BFSI Domain**: Real-world insurance use case
3. **State Management**: Complex state handling
4. **Workflow Design**: Business logic implementation

## Potential Use Cases

1. **Insurance Companies**: Automated claim processing system
2. **Fintech Applications**: Fraud detection and risk assessment
3. **Educational Projects**: Learning multi-agent AI systems
4. **Research**: Agentic AI workflow research
5. **Compliance**: Audit trail and decision documentation

## Future Enhancement Opportunities

1. **Database Integration**: Connect to actual policy and claims databases
2. **ML Models**: Replace rule-based logic with machine learning models
3. **Document Processing**: Add OCR and document verification
4. **API Integration**: Connect to external fraud detection services
5. **Real-time Processing**: Stream processing for high-volume claims
6. **Advanced Analytics**: Claims trend analysis and reporting
7. **Notification System**: Email/SMS updates for claim status
8. **Multi-language Support**: International deployment capability

## Conclusion

The Insurance Claim Processing System represents a sophisticated implementation of multi-agent AI workflows using LangGraph. It demonstrates advanced concepts in agentic AI, conditional routing, and human-in-the-loop systems. The project provides excellent educational value for understanding modern AI architectures while offering practical functionality for insurance claim processing. The combination of automated processing with human oversight creates a balanced approach that leverages AI efficiency while maintaining critical human judgment.

---
**Report Generated:** July 12, 2026  
**Project Version:** 1.0.0  
**Status:** Complete & Functional
