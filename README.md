# Insurance Claim Processing System

A multi-agent insurance claim processing workflow built with LangGraph StateGraph, featuring specialized graph nodes, conditional routing, and human-in-the-loop review.

## Features

### Multi-Agent Workflow
- **Claim Validation Node**: Validates claim request for mandatory fields, date, amount, and claim type
- **Policy Verification Node**: Checks policy eligibility, active status, premium payment, and coverage limits
- **Document Verification Node**: Verifies document availability (hospital report, repair bill, police FIR, images)
- **Fraud Detection Node**: Finds suspicious patterns (duplicate claims, high amount, repeated claims, suspicious text)
- **Risk Assessment Node**: Calculates risk level based on fraud score, policy result, claim amount, and claim type
- **Recommendation Node**: Generates AI recommendation based on all prior node outputs
- **Human Review Node**: Manual decision workflow for reviewer action and comments

### Conditional Routing
- Validation failed → Recommendation/REJECTED path
- Policy not eligible → Recommendation/REJECTED path
- Missing mandatory documents → Human Review Node
- Fraud Score > 60 → Human Review Node
- Risk Score < 40 → END with APPROVED (auto-approve)
- Risk Score 40-70 → Human Review Node
- Risk Score > 70 → Human Review Node or REJECTED path

### Streamlit UI
- **Claim Submission**: Submit new insurance claims with document uploads
- **Agent Dashboard**: View outputs from each LangGraph node and graph progression
- **Manual Review Queue**: Review claims routed to Human Review Node with approve/reject actions
- **Claim History**: Audit trail showing graph path, node outputs, and final decisions

## Technology Stack

- **Framework**: LangGraph (StateGraph)
- **Frontend**: Streamlit
- **Language**: Python 3.9+
- **State Management**: TypedDict (ClaimState)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd LangGraphInsuranceClaims
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Streamlit App

```bash
streamlit run src/app.py
```

The application will open at `http://localhost:8501`

### Using the Graph Programmatically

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

## Project Structure

```
LangGraphInsuranceClaims/
├── src/
│   ├── state.py          # TypedDict state definition
│   ├── nodes.py          # Graph node implementations
│   ├── graph.py          # StateGraph with conditional routing
│   └── app.py            # Streamlit application
├── data/                 # Data storage (if needed)
├── requirements.txt
├── .env.example
└── README.md
```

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

## Graph Design

### State Fields
- Basic claim info: claim_id, customer_name, policy_number
- Claim details: claim_type, claim_amount, incident_date, description
- Document verification: documents_uploaded, missing_documents
- Validation output: validation_status, validation_reason
- Policy output: policy_status, coverage_amount, policy_eligible
- Fraud output: fraud_score, fraud_indicators
- Risk output: risk_score, risk_level
- Recommendation: recommendation, recommendation_reason
- Human review: reviewer_decision, reviewer_comments
- Final: final_decision, audit_log

### Conditional Edges
1. After Claim Validation → Rejection if invalid
2. After Policy Verification → Rejection if not eligible
3. After Document Verification → Human Review if missing docs
4. After Fraud Detection → Human Review if fraud > 60
5. After Risk Assessment → Auto-approve if risk < 40, else review/reject
6. After Recommendation → Human Review if MANUAL_REVIEW

## Learning Outcomes

By completing this case study, you will learn:
- Designing BFSI multi-agent workflows using LangGraph
- Modeling agents as graph nodes with shared state
- Using conditional routing for business decision paths
- Integrating LangGraph workflow with Streamlit UI
- Implementing human-in-the-loop review for risky claims
- Explaining AI-assisted decisions through node-level outputs

## Evaluation Criteria

- **LangGraph Design (30%)**: Correct StateGraph, nodes, edges, and conditional routing
- **Multi-Agent Thinking (20%)**: Clear separation of agent responsibilities and outputs
- **Streamlit UI (20%)**: Usable claim submission, dashboard, manual review, and history screens
- **HITL Flow (15%)**: Manual review queue and reviewer decision capture
- **Explainability (10%)**: Clear recommendation reason, fraud indicators, and risk score
- **Code Quality and Demo (5%)**: Readable code, sample data, and smooth execution

## Notes

- The system uses mock data for policy verification
- In production, nodes would connect to actual databases and APIs
- The graph can be extended with additional nodes for complex scenarios
- State persistence can be added using LangGraph checkpointer

## License

MIT License
