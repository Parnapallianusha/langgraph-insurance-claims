"""
Streamlit Application for Insurance Claim Processing System
"""
import streamlit as st
from datetime import datetime
from graph import process_claim, create_claim_processing_graph
from state import ClaimState

# Page configuration
st.set_page_config(
    page_title="Insurance Claim Processing System",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if 'claims' not in st.session_state:
    st.session_state.claims = []
if 'current_claim' not in st.session_state:
    st.session_state.current_claim = None
if 'graph' not in st.session_state:
    st.session_state.graph = create_claim_processing_graph()

# Header
st.title("🏥 Insurance Claim Processing System")
st.markdown("---")

# Sidebar for navigation
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Select Page", ["Claim Submission", "Agent Dashboard", "Manual Review Queue", "Claim History"])
    
    st.markdown("---")
    st.markdown("### System Info")
    st.markdown("""
    **Multi-Agent Workflow:**
    - Claim Validation
    - Policy Verification
    - Document Verification
    - Fraud Detection
    - Risk Assessment
    - Recommendation
    - Human Review
    """)

# Page 1: Claim Submission
if page == "Claim Submission":
    st.header("📝 Submit New Claim")
    
    with st.form("claim_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            claim_id = st.text_input("Claim ID", value=f"CLAIM{len(st.session_state.claims) + 1:04d}")
            customer_name = st.text_input("Customer Name")
            policy_number = st.selectbox("Policy Number", ["POL123456", "POL789012", "POL345678"])
            claim_type = st.selectbox("Claim Type", ["HEALTH", "MOTOR", "HOME", "TRAVEL", "LIFE"])
        
        with col2:
            claim_amount = st.number_input("Claim Amount (₹)", min_value=0, value=100000)
            incident_date = st.date_input("Incident Date")
            description = st.text_area("Incident Description", height=100)
        
        st.markdown("### Documents Uploaded")
        docs_options = {
            "HEALTH": ["hospital_report", "medical_bills", "discharge_summary"],
            "MOTOR": ["repair_bill", "police_fir", "vehicle_images"],
            "HOME": ["damage_report", "repair_estimate", "police_fir"],
            "TRAVEL": ["medical_report", "travel_tickets", "police_report"],
            "LIFE": ["death_certificate", "medical_records", "identity_proof"]
        }
        
        available_docs = docs_options.get(claim_type, [])
        documents_uploaded = st.multiselect("Select Documents", available_docs, default=available_docs)
        
        submitted = st.form_submit_button("Submit Claim")
        
        if submitted and customer_name:
            claim_data = {
                "claim_id": claim_id,
                "customer_name": customer_name,
                "policy_number": policy_number,
                "claim_type": claim_type,
                "claim_amount": claim_amount,
                "incident_date": incident_date.strftime("%Y-%m-%d"),
                "description": description,
                "documents_uploaded": documents_uploaded,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Process claim through graph
            with st.spinner("Processing claim through multi-agent workflow..."):
                result = process_claim(claim_data)
            
            # Store result
            st.session_state.current_claim = result
            st.session_state.claims.append(result)
            
            st.success("Claim submitted successfully!")
            st.markdown("---")
            st.header("Processing Results")
            
            # Display results
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Validation Status", result['validation_status'])
                st.metric("Policy Status", result['policy_status'])
            
            with col2:
                st.metric("Fraud Score", f"{result['fraud_score']:.0f}")
                st.metric("Risk Score", f"{result['risk_score']:.0f}")
            
            with col3:
                st.metric("Risk Level", result['risk_level'])
                st.metric("Recommendation", result['recommendation'])
            
            if result['final_decision']:
                st.metric("Final Decision", result['final_decision'])
            
            # Display audit log
            with st.expander("Audit Log"):
                for log in result['audit_log']:
                    st.write(f"• {log}")

# Page 2: Agent Dashboard
elif page == "Agent Dashboard":
    st.header("🤖 LangGraph Agent Dashboard")
    
    if not st.session_state.claims:
        st.info("No claims submitted yet. Go to Claim Submission to submit a claim.")
    else:
        # Select claim to view
        claim_options = [f"{c['claim_id']} - {c['customer_name']}" for c in st.session_state.claims]
        selected_claim_idx = st.selectbox("Select Claim", range(len(claim_options)), format_func=lambda x: claim_options[x])
        
        claim = st.session_state.claims[selected_claim_idx]
        
        # Display claim information
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Claim Information")
            st.write(f"**Claim ID:** {claim['claim_id']}")
            st.write(f"**Customer:** {claim['customer_name']}")
            st.write(f"**Policy:** {claim['policy_number']}")
            st.write(f"**Type:** {claim['claim_type']}")
            st.write(f"**Amount:** ₹{claim['claim_amount']:,.0f}")
        
        with col2:
            st.subheader("Agent Outputs")
            st.write(f"**Validation:** {claim['validation_status']}")
            st.write(f"**Policy Eligible:** {claim['policy_eligible']}")
            st.write(f"**Fraud Score:** {claim['fraud_score']:.0f}")
            st.write(f"**Risk Score:** {claim['risk_score']:.0f}")
            st.write(f"**Risk Level:** {claim['risk_level']}")
        
        # Graph progression
        st.markdown("---")
        st.subheader("Graph Progression")
        
        steps = [
            ("Claim Validation", claim['validation_status']),
            ("Policy Verification", "✓" if claim['policy_eligible'] else "✗"),
            ("Document Verification", "✓" if not claim['missing_documents'] else "⚠"),
            ("Fraud Detection", f"{claim['fraud_score']:.0f}"),
            ("Risk Assessment", claim['risk_level']),
            ("Recommendation", claim['recommendation'])
        ]
        
        for step, status in steps:
            if status in ["VALID", "✓", "LOW"]:
                st.success(f"✓ {step}: {status}")
            elif status in ["INVALID", "✗", "HIGH"]:
                st.error(f"✗ {step}: {status}")
            else:
                st.warning(f"⚠ {step}: {status}")
        
        # Detailed outputs
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Fraud Indicators")
            if claim['fraud_indicators']:
                for indicator in claim['fraud_indicators']:
                    st.warning(f"• {indicator}")
            else:
                st.info("No fraud indicators detected")
            
            st.subheader("Missing Documents")
            if claim['missing_documents']:
                for doc in claim['missing_documents']:
                    st.error(f"• {doc}")
            else:
                st.success("All required documents present")
        
        with col2:
            st.subheader("Recommendation")
            st.write(f"**Decision:** {claim['recommendation']}")
            st.write(f"**Reason:** {claim['recommendation_reason']}")
            
            if claim['final_decision']:
                st.subheader("Final Decision")
                if claim['final_decision'] == "APPROVED":
                    st.success(f"✅ {claim['final_decision']}")
                else:
                    st.error(f"❌ {claim['final_decision']}")

# Page 3: Manual Review Queue
elif page == "Manual Review Queue":
    st.header("👥 Manual Review Queue")
    
    # Filter claims that need manual review
    review_claims = [c for c in st.session_state.claims if c['recommendation'] == "MANUAL_REVIEW" or c['final_decision'] == "PENDING_REVIEW"]
    
    if not review_claims:
        st.info("No claims pending manual review.")
    else:
        for i, claim in enumerate(review_claims):
            with st.expander(f"Claim {claim['claim_id']} - {claim['customer_name']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Claim Type:** {claim['claim_type']}")
                    st.write(f"**Amount:** ₹{claim['claim_amount']:,.0f}")
                    st.write(f"**Risk Score:** {claim['risk_score']:.0f}")
                    st.write(f"**Fraud Score:** {claim['fraud_score']:.0f}")
                
                with col2:
                    st.write(f"**Missing Docs:** {', '.join(claim['missing_documents']) if claim['missing_documents'] else 'None'}")
                    st.write(f"**Recommendation:** {claim['recommendation']}")
                    st.write(f"**Reason:** {claim['recommendation_reason']}")
                
                st.markdown("---")
                st.subheader("Reviewer Action")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button(f"Approve {claim['claim_id']}", key=f"approve_{i}"):
                        claim['reviewer_decision'] = "APPROVE"
                        claim['reviewer_comments'] = "Approved after manual review"
                        claim['final_decision'] = "APPROVED"
                        claim['audit_log'].append("Human Review: APPROVED by reviewer")
                        st.success("Claim approved!")
                        st.rerun()
                
                with col2:
                    if st.button(f"Reject {claim['claim_id']}", key=f"reject_{i}"):
                        claim['reviewer_decision'] = "REJECT"
                        claim['reviewer_comments'] = "Rejected after manual review"
                        claim['final_decision'] = "REJECTED"
                        claim['audit_log'].append("Human Review: REJECTED by reviewer")
                        st.error("Claim rejected!")
                        st.rerun()
                
                with col3:
                    if st.button(f"Request Info {claim['claim_id']}", key=f"info_{i}"):
                        claim['reviewer_decision'] = "REQUEST_INFO"
                        claim['reviewer_comments'] = "Additional information requested"
                        claim['final_decision'] = "PENDING_REVIEW"
                        claim['audit_log'].append("Human Review: Additional info requested")
                        st.warning("Information requested!")
                        st.rerun()
                
                comments = st.text_area("Reviewer Comments", key=f"comments_{i}")
                if st.button("Submit Comments", key=f"submit_comments_{i}"):
                    claim['reviewer_comments'] = comments
                    st.success("Comments submitted!")

# Page 4: Claim History
elif page == "Claim History":
    st.header("📋 Claim History / Audit Trail")
    
    if not st.session_state.claims:
        st.info("No claims in history.")
    else:
        for claim in reversed(st.session_state.claims):
            with st.expander(f"Claim {claim['claim_id']} - {claim['customer_name']} ({claim['created_at']})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Type:** {claim['claim_type']}")
                    st.write(f"**Amount:** ₹{claim['claim_amount']:,.0f}")
                
                with col2:
                    st.write(f"**Risk Level:** {claim['risk_level']}")
                    st.write(f"**Final Decision:** {claim['final_decision'] or 'PENDING'}")
                
                with col3:
                    if claim['final_decision'] == "APPROVED":
                        st.success("✅ APPROVED")
                    elif claim['final_decision'] == "REJECTED":
                        st.error("❌ REJECTED")
                    else:
                        st.warning("⏳ PENDING")
                
                st.markdown("---")
                st.subheader("Audit Log")
                for log in claim['audit_log']:
                    st.write(f"• {log}")

# Footer
st.markdown("---")
st.markdown("© 2024 Insurance Claim Processing System | Powered by LangGraph")
