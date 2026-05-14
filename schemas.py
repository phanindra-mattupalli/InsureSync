from pydantic import BaseModel, Field
from typing import List, Dict, Any

class FinancialAuditResult(BaseModel):
    total_bill: float
    non_payables: float
    insurance_payout: float
    patient_liability: float
    revenue_leakage: float
    analysis_status: str = "COMPLETE"
    audit_findings: List[str] = Field(default_factory=list)
    policy_constraints: Dict[str, Any] = Field(default_factory=dict)
    notes: List[str] = Field(default_factory=list)