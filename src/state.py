"""
State definition for Insurance Claim Processing LangGraph
"""
from typing import TypedDict, List, Optional, Literal
from datetime import datetime


class ClaimState(TypedDict):
    """Shared state for insurance claim processing workflow"""
    
    # Basic claim information
    claim_id: str
    customer_name: str
    policy_number: str
    
    # Claim details
    claim_type: str
    claim_amount: float
    incident_date: str
    description: str
    
    # Document verification
    documents_uploaded: List[str]
    missing_documents: List[str]
    
    # Claim validation output
    validation_status: Literal["VALID", "INVALID"]
    validation_reason: str
    
    # Policy verification output
    policy_status: str
    coverage_amount: float
    policy_eligible: bool
    coverage_reason: str
    
    # Fraud detection output
    fraud_score: float
    fraud_indicators: List[str]
    
    # Risk assessment output
    risk_score: float
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    
    # Recommendation output
    recommendation: Literal["APPROVE", "REJECT", "MANUAL_REVIEW"]
    recommendation_reason: str
    
    # Human review output
    reviewer_decision: Optional[Literal["APPROVE", "REJECT", "REQUEST_INFO"]]
    reviewer_comments: Optional[str]
    
    # Final decision
    final_decision: Optional[Literal["APPROVED", "REJECTED", "PENDING_REVIEW"]]
    
    # Audit trail
    audit_log: List[str]
    
    # Timestamp
    created_at: str
