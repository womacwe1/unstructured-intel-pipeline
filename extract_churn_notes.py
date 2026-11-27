import duckdb
import pandas as pd
from pydantic import BaseModel, Field
from typing import Literal
from openai import OpenAI

# 1. Define a strict governance schema (Data Contract)
class ChurnInsight(BaseModel):
    customer_id: int
    primary_driver: Literal["Pricing", "Missing Feature", "Support Experience", "Budget Cuts", "Competitor Switch"]
    competitor_mentioned: str = Field(description="Competitor name if mentioned, otherwise 'None'")
    sentiment_score: int = Field(description="1 (Very Negative) to 5 (Neutral/Positive)")
    executive_summary: str = Field(description="One-sentence summary of the root cause")
    winback_opportunity: bool = Field(description="True if customer indicated willingness to return later")

# 2. Sample messy, unstructured exit interview & CRM notes
raw_notes = [
    {"customer_id": 102, "note": "Spoke with VP of Ops at Globex. They loved our support team, but the 25% renewal hike forced their CFO to pause. Said to reach back out in Q2 if we offer tiered pricing."},
    {"customer_id": 104, "note": "Vertex Logistics churned after 3 critical API outages last month. Their engineering lead moved their workload over to Snowflake native connectors. Very frustrated."},
    {"customer_id": 106, "note": "Summit Media laid off 30% of their marketing staff last week. Purely a macro budget freeze—no complaints about the product, just zero spend right now."}
]

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",  # Required by the OpenAI library, ignored locally
)
structured_records = []

# 3. Extract structured JSON using strict schema enforcement
for item in raw_notes:
    response = client.beta.chat.completions.parse(
        model="llama3.2",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict data extraction engine. Extract structured churn intelligence "
                    "ONLY from the provided customer note. Use 'None' if no competitor is explicitly named."
                )
            },
            {"role": "user", "content": f"Customer ID: {item['customer_id']}\nNote: {item['note']}"}
        ],
        response_format=ChurnInsight,
        temperature=0
    )
    parsed_data = response.choices[0].message.parsed.model_dump()
    structured_records.append(parsed_data)

# 4. Load clean, typed records into DuckDB
df = pd.DataFrame(structured_records)
con = duckdb.connect("customer_intel.duckdb")
con.execute("CREATE OR REPLACE TABLE churn_insights AS SELECT * FROM df")
print("Extracted & Governed Table:\n")
print(con.execute("SELECT * FROM churn_insights").df())
con.close()