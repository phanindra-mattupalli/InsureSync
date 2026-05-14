from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from nodes.policy_shaper import policy_shaper_node
from nodes.billing_parser import billing_parser_node
from nodes.auditor import auditor_node
from schemas import FinancialAuditResult

class AuditState(TypedDict, total=False):
    # Inputs
    policy_text: str
    billing_text: str
    
    # Node B Outputs
    extracted_line_items: List[Dict[str, Any]]
    
    # Node A Outputs
    policy_constraints: Dict[str, Any]
    
    # Node C (Auditor) Outputs
    analysis: Dict[str, Any]  # Matches your Auditor's return structure
    total_leakage: float
    audit_findings: List[str]
    
    # Metadata
    notes: List[str]

def build_graph():
    builder = StateGraph(AuditState)
    
    builder.add_node("policy_shaper", policy_shaper_node)
    builder.add_node("billing_parser", billing_parser_node)
    builder.add_node("auditor", auditor_node)
    
    builder.add_edge(START, "policy_shaper")
    builder.add_edge("policy_shaper", "billing_parser")
    builder.add_edge("billing_parser", "auditor")
    builder.add_edge("auditor", END)
    
    return builder.compile()

graph = build_graph()

def run_workflow(policy_text: str, billing_text: str) -> FinancialAuditResult:
    # 1. Execute the graph
    final_state = graph.invoke({
        "policy_text": policy_text, 
        "billing_text": billing_text, 
        "notes": []
    })
    
    # 2. Extract Auditor results
    # Your auditor returns an 'analysis' dict AND top-level keys
    res = final_state.get("analysis", {})
    
    # 3. Map to the Final Result Object
    return FinancialAuditResult(
        total_bill=res.get("total_bill", 0.0),
        non_payables=res.get("non_payables", 0.0),
        insurance_payout=res.get("insurance_payout", 0.0),
        patient_liability=res.get("patient_liability", 0.0),
        revenue_leakage=final_state.get("total_leakage", 0.0),
        analysis_status=res.get("analysis_status", "COMPLETE"),
        audit_findings=final_state.get("audit_findings", []),
        policy_constraints=final_state.get("policy_constraints", {}),
        notes=final_state.get("notes", [])
    )