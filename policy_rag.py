import chromadb
from openai import OpenAI

# 1. Initialize local LLM client (Ollama) and in-memory vector database
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",  # Required by the OpenAI library, ignored locally
)
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="company_playbooks")

# 2. Sample internal policy & playbook chunks
documents = [
    "Enterprise SLA Policy: Critical priority tickets for Enterprise accounts require a 1-hour initial response and 4-hour resolution target. Missed SLAs qualify for a 10% service credit.",
    "Renewal Discount Playbook: Account managers may offer up to a 15% multi-year renewal discount for Mid-Market and Enterprise accounts citing budget constraints. Discounts above 15% require VP of Finance approval.",
    "Winback Program Guidelines: Churned accounts flagged as high winback opportunity are eligible for a 60-day free onboarding pilot if they return within 6 months."
]

collection.add(
    documents=documents,
    ids=["doc_sla", "doc_discount", "doc_winback"]
)

# 3. Retrieve relevant policy & generate grounded answer
def ask_playbook(question: str):
    results = collection.query(query_texts=[question], n_results=1)
    retrieved_context = results["documents"][0][0]

    response = client.chat.completions.create(
        model="llama3.2",
        messages=[
            {"role": "system", "content": "Answer ONLY using the provided company policy context. If the answer is not in the context, say 'I do not have policy documentation on that.'"},
            {"role": "user", "content": f"Context: {retrieved_context}\n\nQuestion: {question}"}
        ],
        temperature=0
    )
    print(f"Question: {question}")
    print(f"Grounded Source: {retrieved_context}")
    print(f"AI Answer: {response.choices[0].message.content}\n")

ask_playbook("What discount can an account manager offer a Mid-Market client with budget issues?")
ask_playbook("What is our policy on employee parental leave?")