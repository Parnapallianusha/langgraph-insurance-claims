"""
LangGraph Nodes for Insurance Claim Processing
Each node represents a specialized agent in the workflow
"""
from typing import Dict, Any
from datetime import datetime
from state import ClaimState


def claim_validation_node(state: ClaimState) -> ClaimState:
    """
    Node: Claim Validation Agent
    Validates claim request for mandatory fields, date, amount, and claim type
    """
    print(f"[Claim Validation Node] Processing claim {state['claim_id']}")
    
    validation_issues = []
    
    # Validate mandatory fields
    if not state.get('customer_name'):
        validation_issues.append("Customer name is required")
    if not state.get('policy_number'):
        validation_issues.append("Policy number is required")
    if not state.get('claim_type'):
        validation_issues.append("Claim type is required")
    
    # Validate claim amount
    if state.get('claim_amount', 0) <= 0:
        validation_issues.append("Claim amount must be positive")
    elif state.get('claim_amount', 0) > 10000000:
        validation_issues.append("Claim amount exceeds maximum limit of ₹1 crore")
    
    # Validate incident date
    try:
        incident_date = datetime.strptime(state.get('incident_date', ''), '%Y-%m-%d')
        if incident_date > datetime.now():
            validation_issues.append("Incident date cannot be in the future")
    except:
        validation_issues.append("Invalid incident date format")
    
    # Validate claim type
    valid_claim_types = ["HEALTH", "MOTOR", "HOME", "TRAVEL", "LIFE"]
    if state.get('claim_type') not in valid_claim_types:
        validation_issues.append(f"Invalid claim type. Must be one of: {', '.join(valid_claim_types)}")
    
    # Update state
    state['validation_status'] = "VALID" if not validation_issues else "INVALID"
    state['validation_reason'] = "; ".join(validation_issues) if validation_issues else "All validations passed"
    
    # Add to audit log
    state['audit_log'].append(f"Validation: {state['validation_status']} - {state['validation_reason']}")
    
    print(f"[Claim Validation Node] Result: {state['validation_status']}")
    return state


def policy_verification_node(state: ClaimState) -> ClaimState:
    """
    Node: Policy Verification Agent
    Checks policy eligibility, active status, premium payment, and coverage limits
    """
    print(f"[Policy Verification Node] Verifying policy {state['policy_number']}")
    
    # Simulate policy check (in real system, would query database)
    policy_number = state['policy_number']
    
    # Mock policy data
    policy_data = {
        "POL123456": {"status": "ACTIVE", "premium_paid": True, "coverage": 500000, "eligible": True},
        "POL789012": {"status": "ACTIVE", "premium_paid": True, "coverage": 1000000, "eligible": True},
        "POL345678": {"status": "LAPSED", "premium_paid": False, "coverage": 0, "eligible": False},
    }
    
    policy_info = policy_data.get(policy_number, {"status": "NOT_FOUND", "premium_paid": False, "coverage": 0, "eligible": False})
    
    # Check coverage
    claim_amount = state.get('claim_amount', 0)
    coverage_sufficient = claim_amount <= policy_info['coverage']
    
    # Update state
    state['policy_status'] = policy_info['status']
    state['coverage_amount'] = policy_info['coverage']
    state['policy_eligible'] = policy_info['eligible'] and coverage_sufficient
    
    if not policy_info['eligible']:
        state['coverage_reason'] = f"Policy {policy_info['status']}"
    elif not coverage_sufficient:
        state['coverage_reason'] = f"Claim amount ₹{claim_amount:,.0f} exceeds coverage ₹{policy_info['coverage']:,.0f}"
    else:
        state['coverage_reason'] = "Policy active and coverage sufficient"
    
    # Add to audit log
    state['audit_log'].append(f"Policy Verification: {state['policy_status']} - {state['coverage_reason']}")
    
    print(f"[Policy Verification Node] Result: Eligible={state['policy_eligible']}")
    return state


def document_verification_node(state: ClaimState) -> ClaimState:
    """
    Node: Document Verification Agent
    Verifies document availability (hospital report, repair bill, police FIR, images)
    """
    print(f"[Document Verification Node] Checking documents for claim {state['claim_id']}")
    
    required_docs = {
        "HEALTH": ["hospital_report", "medical_bills", "discharge_summary"],
        "MOTOR": ["repair_bill", "police_fir", "vehicle_images"],
        "HOME": ["damage_report", "repair_estimate", "police_fir"],
        "TRAVEL": ["medical_report", "travel_tickets", "police_report"],
        "LIFE": ["death_certificate", "medical_records", "identity_proof"]
    }
    
    claim_type = state.get('claim_type', 'HEALTH')
    uploaded_docs = state.get('documents_uploaded', [])
    
    required = required_docs.get(claim_type, [])
    missing = [doc for doc in required if doc not in uploaded_docs]
    
    state['missing_documents'] = missing
    
    # Add to audit log
    if missing:
        state['audit_log'].append(f"Document Verification: Missing documents - {', '.join(missing)}")
    else:
        state['audit_log'].append("Document Verification: All required documents present")
    
    print(f"[Document Verification Node] Missing: {len(missing)} documents")
    return state


def fraud_detection_node(state: ClaimState) -> ClaimState:
    """
    Node: Fraud Detection Agent
    Finds suspicious patterns (duplicate claims, high amount, repeated claims, suspicious text)
    """
    print(f"[Fraud Detection Node] Analyzing claim {state['claim_id']} for fraud indicators")
    
    fraud_indicators = []
    fraud_score = 0.0
    
    # Check for high claim amount
    if state.get('claim_amount', 0) > 500000:
        fraud_indicators.append("High claim amount")
        fraud_score += 20
    
    # Check for suspicious keywords in description
    suspicious_keywords = ["accident", "suspicious", "unusual", "immediate", "urgent"]
    description = state.get('description', '').lower()
    found_keywords = [kw for kw in suspicious_keywords if kw in description]
    
    if found_keywords:
        fraud_indicators.append(f"Suspicious keywords: {', '.join(found_keywords)}")
        fraud_score += 10
    
    # Check for repeated claims (simulated)
    # In real system, would query database for claim history
    if state['claim_id'] == "CLAIM999":  # Simulated duplicate
        fraud_indicators.append("Potential duplicate claim detected")
        fraud_score += 30
    
    # Cap fraud score at 100
    fraud_score = min(fraud_score, 100)
    
    state['fraud_score'] = fraud_score
    state['fraud_indicators'] = fraud_indicators
    
    # Add to audit log
    state['audit_log'].append(f"Fraud Detection: Score={fraud_score}, Indicators={len(fraud_indicators)}")
    
    print(f"[Fraud Detection Node] Fraud Score: {fraud_score}")
    return state


def risk_assessment_node(state: ClaimState) -> ClaimState:
    """
    Node: Risk Assessment Agent
    Calculates risk level based on fraud score, policy result, claim amount, and claim type
    """
    print(f"[Risk Assessment Node] Calculating risk for claim {state['claim_id']}")
    
    # Base risk factors
    risk_score = 0.0
    
    # Fraud score impact (40% weight)
    risk_score += state.get('fraud_score', 0) * 0.4
    
    # Policy eligibility impact (30% weight)
    if not state.get('policy_eligible', False):
        risk_score += 30
    
    # Claim amount impact (20% weight)
    claim_amount = state.get('claim_amount', 0)
    if claim_amount > 500000:
        risk_score += 20
    elif claim_amount > 200000:
        risk_score += 10
    
    # Claim type impact (10% weight)
    high_risk_types = ["LIFE", "HEALTH"]
    if state.get('claim_type') in high_risk_types:
        risk_score += 10
    
    # Cap at 100
    risk_score = min(risk_score, 100)
    
    # Determine risk level
    if risk_score < 40:
        risk_level = "LOW"
    elif risk_score < 70:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"
    
    state['risk_score'] = risk_score
    state['risk_level'] = risk_level
    
    # Add to audit log
    state['audit_log'].append(f"Risk Assessment: Score={risk_score:.1f}, Level={risk_level}")
    
    print(f"[Risk Assessment Node] Risk Level: {risk_level}")
    return state


def recommendation_node(state: ClaimState) -> ClaimState:
    """
    Node: Recommendation Agent
    Generates AI recommendation based on all prior node outputs
    """
    print(f"[Recommendation Node] Generating recommendation for claim {state['claim_id']}")
    
    # Collect factors
    validation_valid = state.get('validation_status') == "VALID"
    policy_eligible = state.get('policy_eligible', False)
    fraud_score = state.get('fraud_score', 0)
    risk_score = state.get('risk_score', 0)
    missing_docs = state.get('missing_documents', [])
    
    recommendation = "MANUAL_REVIEW"
    reason = ""
    
    # Decision logic
    if not validation_valid:
        recommendation = "REJECT"
        reason = f"Claim validation failed: {state.get('validation_reason')}"
    elif not policy_eligible:
        recommendation = "REJECT"
        reason = f"Policy not eligible: {state.get('coverage_reason')}"
    elif fraud_score > 60:
        recommendation = "MANUAL_REVIEW"
        reason = f"High fraud score ({fraud_score}) requires manual investigation"
    elif missing_docs:
        recommendation = "MANUAL_REVIEW"
        reason = f"Missing documents: {', '.join(missing_docs)}"
    elif risk_score < 40:
        recommendation = "APPROVE"
        reason = f"Low risk claim (score: {risk_score:.1f}) can be auto-approved"
    elif risk_score > 70:
        recommendation = "MANUAL_REVIEW"
        reason = f"High risk claim (score: {risk_score:.1f}) requires officer validation"
    else:
        recommendation = "MANUAL_REVIEW"
        reason = f"Medium risk claim (score: {risk_score:.1f}) requires review"
    
    state['recommendation'] = recommendation
    state['recommendation_reason'] = reason
    
    # Add to audit log
    state['audit_log'].append(f"Recommendation: {recommendation} - {reason}")
    
    print(f"[Recommendation Node] Recommendation: {recommendation}")
    return state


def human_review_node(state: ClaimState) -> ClaimState:
    """
    Node: Human Review Agent
    Manual decision workflow for reviewer action and comments
    """
    print(f"[Human Review Node] Awaiting human review for claim {state['claim_id']}")
    
    # In a real system, this would wait for human input
    # For demo, we'll simulate based on reviewer_decision if provided
    
    if state.get('reviewer_decision'):
        decision = state['reviewer_decision']
        
        if decision == "APPROVE":
            state['final_decision'] = "APPROVED"
        elif decision == "REJECT":
            state['final_decision'] = "REJECTED"
        elif decision == "REQUEST_INFO":
            state['final_decision'] = "PENDING_REVIEW"
        
        # Add to audit log
        state['audit_log'].append(f"Human Review: Decision={decision}, Comments={state.get('reviewer_comments', 'None')}")
    else:
        state['final_decision'] = "PENDING_REVIEW"
        state['audit_log'].append("Human Review: Pending reviewer decision")
    
    print(f"[Human Review Node] Final Decision: {state['final_decision']}")
    return state
