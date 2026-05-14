import streamlit as st
import os
from dotenv import load_dotenv
from services.pdf_processor import extract_pdf_text
from engine.graph import run_workflow

# Page Configuration
st.set_page_config(
    page_title="InsureSync | Smart Claims Auditor",
    page_icon="🏥",
    layout="wide"
)

def main():
    st.title("🏥 InsureSync: Smart Claims Auditor")
    st.markdown("### AI-Powered Revenue Leakage Detection")
    st.divider()
    # Define Layout Columns
    col_dl, col_ul = st.columns([0.4, 0.6])

    # Sidebar for Uploads
    with col_dl:
        st.header("Download Samples")
        # Use columns for a compact look
        col1, col2 = st.columns(2)
        with col1:
            with open("demo_data/insurance_policy_01.pdf", "rb") as f:
                st.download_button("📜 Insurance Policy 1", f, file_name="insurance_policy_01.pdf", use_container_width=True)
            with open("demo_data/insurance_policy_02.pdf", "rb") as f:
                st.download_button("📜 Insurance Policy 2", f, file_name="insurance_policy_02.pdf", use_container_width=True)
            with open("demo_data/insurance_policy_03.pdf", "rb") as f:
                st.download_button("📜 Insurance Policy 3", f, file_name="insurance_policy_03.pdf", use_container_width=True)
            with open("demo_data/insurance_policy_04.pdf", "rb") as f:
                st.download_button("📜 Insurance Policy 4", f, file_name="insurance_policy_04.pdf", use_container_width=True)
            with open("demo_data/insurance_policy_05.pdf", "rb") as f:
                st.download_button("📜 Insurance Policy 5", f, file_name="insurance_policy_05.pdf", use_container_width=True)
        with col2:
            with open("demo_data/hospital_bill_01.pdf", "rb") as f:
                st.download_button("💵 Hospital Bill 1", f, file_name="hospital_bill_01.pdf", use_container_width=True)
            with open("demo_data/hospital_bill_02.pdf", "rb") as f:
                st.download_button("💵 Hospital Bill 2", f, file_name="hospital_bill_02.pdf", use_container_width=True)
            with open("demo_data/hospital_bill_03.pdf", "rb") as f:
                st.download_button("💵 Hospital Bill 3", f, file_name="hospital_bill_03.pdf", use_container_width=True)
            with open("demo_data/hospital_bill_04.pdf", "rb") as f:
                st.download_button("💵 Hospital Bill 4", f, file_name="hospital_bill_04.pdf", use_container_width=True)
            with open("demo_data/hospital_bill_05.pdf", "rb") as f:
                st.download_button("💵 Hospital Bill 5", f, file_name="hospital_bill_05.pdf", use_container_width=True)

        st.info("Download these to test the 'Room Rent Limit' leakage scenario.")
        
    # Upload Section
    with col_ul:
        st.header("Upload Documents")
        policy_file = st.file_uploader("Insurance Policy (PDF)", type="pdf")
        bill_file = st.file_uploader("Hospital Bill (PDF)", type="pdf")
        
        st.info("The system will extract policy rules and cross-reference them with bill items.")
        
        process_btn = st.button("🚀 Run Audit", type="primary", use_container_width=True)

    st.divider()

    if process_btn:
        if not policy_file or not bill_file:
            st.error("Please upload both the Policy and the Bill to proceed.")
            return
    
        st.subheader("📊 Audit Overview")
        with st.status("Processing Claim...", expanded=True) as status_box:
            # 1. Extraction
            status_box.subheader("📄 Step 1: Extracting PDF data...")
            
            # Temporary save for extraction
            with open("temp_policy.pdf", "wb") as f: f.write(policy_file.getbuffer())
            with open("temp_bill.pdf", "wb") as f: f.write(bill_file.getbuffer())
            
            p_text = extract_pdf_text("temp_policy.pdf")
            b_text = extract_pdf_text("temp_bill.pdf")

            status_box.update(label="✅ Extraction Finished!", state="complete", expanded=True)
            
            # 2. Run Workflow (The Graph)
            status_box.subheader("🧠 Step 2: Analyzing Policy & Bill with AI Agents...")
            try:
                # This calls Node A -> Node B -> Node C automatically
                result = run_workflow(p_text, b_text)
                
                status_box.update(label="✅ Analysis of policy and bill are successfull", state="complete", expanded=True)
                
                # --- UI DISPLAY ---
                
                # Top Level Metrics
                st.subheader("📊 Step 3: Audit Overview")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total Bill", f"₹{result.total_bill:,.2f}")
                m2.metric("Revenue Leakage", f"₹{result.revenue_leakage:,.2f}", delta="Non-Payable", delta_color="inverse")
                m3.metric("Insurer Payout", f"₹{result.insurance_payout:,.2f}")
                m4.metric("Patient Share", f"₹{result.patient_liability:,.2f}")

                st.divider()

                col_risk, col_status = st.columns(2)
                
                with col_risk:
                    # Calculate a simple risk percentage: (Leakage / Total Bill) * 100
                    # Calculate risk
                    risk_val = (result.revenue_leakage / result.total_bill) * 100 if result.total_bill > 0 else 0

                    # Determine color and label based on risk thresholds
                    if risk_val < 20:
                        color = "#28a745"  # Green
                        label = "LOW RISK"
                        status_func = st.success
                    elif risk_val < 50:
                        color = "#ffc107"  # Yellow/Gold
                        label = "MODERATE RISK"
                        status_func = st.info
                    elif risk_val < 80:
                        color = "#fd7e14"  # Orange
                        label = "HIGH RISK"
                        status_func = st.warning
                    else:
                        color = "#dc3545"  # Red
                        label = "CRITICAL LEAKAGE"
                        status_func = st.error

                    # UI Display
                    st.write(f"**Claim Risk Profile:** {round(risk_val, 1)}%")

                    # Custom CSS Progress Bar
                    st.markdown(f"""
                        <div style="width: 100%; background-color: #f0f2f6; border-radius: 10px; height: 20px;">
                            <div style="width: {min(risk_val, 100)}%; background-color: {color}; height: 20px; border-radius: 10px;"></div>
                        </div>
                        """, unsafe_allow_html=True)

                    # Indication Block
                    status_func(f"**{label}**: {round(risk_val, 1)}% of the bill is flagged.")
                    st.caption("Percentage of bill amount flagged as potential leakage.")

                with col_status:
                    st.write("**Human Review Status:**")
                    if result.analysis_status == "INCOMPLETE" or risk_val > 25:
                        st.error("🚨 ACTION REQUIRED: Manual Review Needed")
                    else:
                        st.success("✅ AUTO-PROCESS: Standard Claim")

                st.divider()

                tab1, tab2 = st.tabs(["📝 Detailed Audit Logs", "⚙️ Applied Policy Rules"])

                with tab1:
                    if result.audit_findings:
                        st.subheader("📋 Found flagged discrepancies")
                        # Start a container to group the list
                        with st.container():
                            for log in result.audit_findings:
                                # We use markdown with a bullet point and the log message
                                if "🚫" in log:
                                    st.markdown(f"* :red[{log}]") # Red text for exclusions
                                elif "🚩" in log:
                                    st.markdown(f"* :orange[{log}]") # Orange for limit breaches
                                else:
                                    st.markdown(f"* {log}") # Standard blue/white for others
                    else:
                        st.success("✅ No discrepancies found between bill and policy.")

                with tab2:
                    st.write("The following constraints were extracted from the policy and applied to this audit:")
                    # Visually appealing policy table instead of raw JSON
                    constraints = result.policy_constraints
                    
                    data = {
                        "Rule Type": ["Room Rent Limit", "Copay Percent", "Excluded Items"],
                        "Value Found": [
                            f"₹{constraints.get('room_rent_limit', 'Not Found')}",
                            f"{constraints.get('copay_percent', 'Not Found')}%",
                            ", ".join(constraints.get('exclusions', [])) if constraints.get('exclusions') else "None Found"
                        ]
                    }
                    st.table(data)

            except Exception as e:
                status_box.update(label="❌ Audit Failed", state="error", expanded=True)
                st.error(f"An error occurred during processing: {e}")
            
            finally:
                # Cleanup
                if os.path.exists("temp_policy.pdf"): os.remove("temp_policy.pdf")
                if os.path.exists("temp_bill.pdf"): os.remove("temp_bill.pdf")

    else:
        # Welcome Screen
        st.info("� Upload your documents in the upload block and click 'Run Audit' to start.")
        
        # # Display placeholders for the UI look
        # c1, c2 = st.columns(2)
        # with c1:
        #     st.image("https://img.icons8.com/?size=100&id=wLZyGDoe1NIN&format=png&color=000000", width=100)
        #     st.caption("Policy Analyzer: Extracts Room Rent Limits, Copays, and Exclusions.")
        # with c2:
        #     st.image("https://img.icons8.com/?size=100&id=105067&format=png&color=000000", width=100)
        #     st.caption("Bill Parser: Itemizes Pharmacy, Service, and Consultation charges.")

if __name__ == "__main__":
    load_dotenv()
    main()