"""
LangGraph Workflow for Insurance Claim Processing
Defines the StateGraph with nodes, edges, and conditional routing
"""
from typing import Literal
from langgraph.graph import StateGraph, END
from state import ClaimState
from nodes import (
    claim_validation_node,
    policy_verification_node,
    document_verification_node,
    fraud_detection_node,
    risk_assessment_node,
    recommendation_node,
    human_review_node
)


def should_route_to_rejection(state: ClaimState) -> Literal["recommendation_node", "policy_verification"]:
    """
    Conditional edge: Route to rejection if validation failed
    """
    if state.get('validation_status') == "INVALID":
        return "recommendation_node"
    return "policy_verification"


def should_route_after_policy(state: ClaimState) -> Literal["recommendation_node", "document_verification"]:
    """
    Conditional edge: Route to rejection if policy not eligible
    """
    if not state.get('policy_eligible', False):
        return "recommendation_node"
    return "document_verification"


def should_route_after_documents(state: ClaimState) -> Literal["human_review", "fraud_detection"]:
    """
    Conditional edge: Route to human review if missing documents
    """
    if state.get('missing_documents'):
        return "human_review"
    return "fraud_detection"


def should_route_after_fraud(state: ClaimState) -> Literal["human_review", "risk_assessment"]:
    """
    Conditional edge: Route to human review if fraud score > 60
    """
    if state.get('fraud_score', 0) > 60:
        return "human_review"
    return "risk_assessment"


def should_route_after_risk(state: ClaimState) -> Literal["end", "human_review", "recommendation_node"]:
    """
    Conditional edge: Route based on risk score
    - Risk < 40: END (auto-approve)
    - Risk 40-70: human_review
    - Risk > 70: recommendation_node (may reject)
    """
    risk_score = state.get('risk_score', 0)
    
    if risk_score < 40:
        return "end"
    elif risk_score < 70:
        return "human_review"
    else:
        return "recommendation_node"


def should_route_after_recommendation(state: ClaimState) -> Literal["end", "human_review"]:
    """
    Conditional edge: Route based on recommendation
    - APPROVE: END
    - REJECT: END
    - MANUAL_REVIEW: human_review
    """
    recommendation = state.get('recommendation')
    
    if recommendation == "MANUAL_REVIEW":
        return "human_review"
    return "end"


def create_claim_processing_graph() -> StateGraph:
    """
    Create the complete insurance claim processing workflow graph
    """
    # Create the graph
    workflow = StateGraph(ClaimState)
    
    # Add nodes
    workflow.add_node("claim_validation", claim_validation_node)
    workflow.add_node("policy_verification", policy_verification_node)
    workflow.add_node("document_verification", document_verification_node)
    workflow.add_node("fraud_detection", fraud_detection_node)
    workflow.add_node("risk_assessment", risk_assessment_node)
    workflow.add_node("recommendation_node", recommendation_node)
    workflow.add_node("human_review", human_review_node)
    
    # Set entry point
    workflow.set_entry_point("claim_validation")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "claim_validation",
        should_route_to_rejection,
        {
            "recommendation_node": "recommendation_node",
            "policy_verification": "policy_verification"
        }
    )
    
    workflow.add_conditional_edges(
        "policy_verification",
        should_route_after_policy,
        {
            "recommendation_node": "recommendation_node",
            "document_verification": "document_verification"
        }
    )
    
    workflow.add_conditional_edges(
        "document_verification",
        should_route_after_documents,
        {
            "human_review": "human_review",
            "fraud_detection": "fraud_detection"
        }
    )
    
    workflow.add_conditional_edges(
        "fraud_detection",
        should_route_after_fraud,
        {
            "human_review": "human_review",
            "risk_assessment": "risk_assessment"
        }
    )
    
    workflow.add_conditional_edges(
        "risk_assessment",
        should_route_after_risk,
        {
            "end": END,
            "human_review": "human_review",
            "recommendation_node": "recommendation_node"
        }
    )
    
    workflow.add_conditional_edges(
        "recommendation_node",
        should_route_after_recommendation,
        {
            "end": END,
            "human_review": "human_review"
        }
    )
    
    # Human review always goes to END
    workflow.add_edge("human_review", END)
    
    # Compile the graph
    return workflow.compile()


def process_claim(claim_data: dict) -> dict:
    """
    Process a claim through the workflow
    
    Args:
        claim_data: Dictionary containing claim information
        
    Returns:
        Final state after processing
    """
    # Initialize state
    initial_state = {
        "claim_id": claim_data.get("claim_id", ""),
        "customer_name": claim_data.get("customer_name", ""),
        "policy_number": claim_data.get("policy_number", ""),
        "claim_type": claim_data.get("claim_type", "HEALTH"),
        "claim_amount": claim_data.get("claim_amount", 0),
        "incident_date": claim_data.get("incident_date", ""),
        "description": claim_data.get("description", ""),
        "documents_uploaded": claim_data.get("documents_uploaded", []),
        "missing_documents": [],
        "validation_status": "PENDING",
        "validation_reason": "",
        "policy_status": "",
        "coverage_amount": 0,
        "policy_eligible": False,
        "coverage_reason": "",
        "fraud_score": 0,
        "fraud_indicators": [],
        "risk_score": 0,
        "risk_level": "LOW",
        "recommendation": "PENDING",
        "recommendation_reason": "",
        "reviewer_decision": None,
        "reviewer_comments": None,
        "final_decision": None,
        "audit_log": [],
        "created_at": claim_data.get("created_at", "")
    }
    
    # Create and run graph
    graph = create_claim_processing_graph()
    result = graph.invoke(initial_state)
    
    return result
