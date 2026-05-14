from langchain_groq import ChatGroq # Or your preferred provider
from pydantic import BaseModel, Field
from typing import List

# 1. Define the Schema (The "Skeleton" for the LLM)
class PolicyConstraints(BaseModel):
    room_rent_limit: float = Field(description="Max daily room rent allowed in INR")
    copay_percent: float = Field(description="Decimal value of copay (e.g., 0.1 for 10%)")
    waiting_period_months: int = Field(description="Waiting period for pre-existing diseases")
    exclusions: List[str] = Field(description="List of specific non-payable items or treatments")

def policy_shaper_node(state):
    """
    The Brain: Uses an LLM to transform messy PDF text into structured JSON logic.
    """
    raw_text = state.get("policy_text", "")
    
    # 2. Call the LLM with Structured Output
    # We use 'with_structured_output' to ensure it returns our Pydantic model
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)
    structured_llm = llm.with_structured_output(PolicyConstraints)
    
    prompt = f"""
    Analyze the following insurance policy text and extract the financial constraints.
    If a limit is '1% of Sum Insured' and the Sum Insured is 5,00,000, return 5000.
    
    POLICY TEXT:
    {raw_text[:15000]} # Limit text to stay within context windows
    """
    
    try:
        constraints = structured_llm.invoke(prompt)
        constraints_dict = constraints.dict()
    except Exception as e:
        # Fallback if LLM fails
        constraints_dict = {"error": str(e), "room_rent_limit": 0, "copay_percent": 0.0, "exclusions": []}

    return {
        "policy_constraints": constraints_dict,
        "notes": state.get("notes", []) + ["Policy parsed via Structured LLM."]
    }