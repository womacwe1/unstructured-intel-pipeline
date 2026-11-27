# Unstructured Intelligence Pipeline (Structured Extraction & RAG)

A governed AI pipeline that transforms unstructured customer notes into typed analytical tables and provides hallucination-guarded Q&A over internal playbooks.

## Business Problem & Architectural Approach

Growth-stage companies capture valuable churn drivers and competitive intel in raw CRM notes, while operational policies sit locked in static documents. This repository demonstrates two production-minded patterns using **Python, Pydantic, DuckDB, ChromaDB, and local Ollama (llama3.2)**:

* **Schema-Enforced Extraction (extract_churn_notes.py):** Uses Pydantic data contracts (ChurnInsight) to extract standardized fields (primary_driver, competitor_mentioned, sentiment_score, winback_opportunity) from raw exit notes and loads them into a typed DuckDB table.
* **Grounded Policy RAG (policy_rag.py):** Embeds internal SLA and discount playbooks into ChromaDB vector storage and enforces strict system guardrails (	emperature=0) so the LLM answers exclusively from retrieved company context.
* **Zero-Cost Local Execution:** Configured to run locally via Ollama's OpenAI-compatible endpoint (http://localhost:11434/v1), eliminating API token spend and keeping sensitive customer data private.

## Quickstart

1. **Set up environment & local LLM:**
   * Ensure [Ollama](https://ollama.com) is installed and pull the model: ollama pull llama3.2
   * Create virtual environment and install dependencies:
     pip install openai pydantic duckdb pandas chromadb

2. **Run Structured Churn Extraction:**
   python extract_churn_notes.py

3. **Run Grounded Policy Q&A:**
   python policy_rag.py

## Repository Structure

* extract_churn_notes.py — Pydantic schema enforcement and DuckDB ingestion pipeline
* policy_rag.py — ChromaDB vector retrieval and anti-hallucination policy assistant
* .gitignore — Excludes virtual environments and local database files
