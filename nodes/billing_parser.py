import re
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from typing import List

class BillItem(BaseModel):
    name: str = Field(description="Name of the service or item")
    price: str = Field(description="The price as a string, e.g., '7,000' or '1,20,000'")
    count: str = Field(default="1", description="Quantity or days")

class BillingOutput(BaseModel):
    items: List[BillItem]
    total_amount: str

def billing_parser_node(state):
    raw_text = state.get("billing_text", "")
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)
    structured_llm = llm.with_structured_output(BillingOutput)

    prompt = f"""
    Extract all charges from this hospital bill. 
    IMPORTANT: Extract the prices exactly as written (e.g., "1,20,000"). Do not remove commas.
    
    BILL TEXT:
    {raw_text}
    """

    try:
        result = structured_llm.invoke(prompt)
        draft_items = result.items
    except Exception as e:
        return {"error": f"LLM Failure: {e}", "extracted_line_items": []}

    structured_items = []
    
    for item in draft_items:
        # CLEANING LOGIC: Remove commas and currency symbols
        def clean_num(text):
            if not text: return 0.0
            # Remove anything that isn't a digit or a decimal point
            cleaned = re.sub(r'[^\d.]', '', str(text))
            return float(cleaned) if cleaned else 0.0

        name = item.name
        price = clean_num(item.price)
        count = int(clean_num(item.count))

        if price > 0:
            structured_items.append({
                "name": name,
                "price": price,
                "count": count,
                "subtotal": price * count,
                "category": "Pharmacy" if any(x in name.lower() for x in ["tab", "inj", "gloves", "mask", "bandage"]) else "Service"
            })

    return {
        "extracted_line_items": structured_items,
        "total_bill": clean_num(result.total_amount),
        "notes": state.get("notes", []) + [f"Successfully itemized {len(structured_items)} items."]
    }