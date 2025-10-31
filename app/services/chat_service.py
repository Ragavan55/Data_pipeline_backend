# backend/app/services/chat_service.py
from typing import Dict, Any
from langchain_openai import ChatOpenAI # Or another LLM provider
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os

# --- Configuration ---
# You would load this from settings or environment variables
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai") # Or "huggingface", "local", etc.
if LLM_PROVIDER == "openai":
    API_KEY = os.getenv("OPENAI_API_KEY") # Ensure this is set
    if API_KEY:
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.1, api_key=API_KEY) # Or gpt-4
    else:
        print("Warning: OPENAI_API_KEY not found. Chat functionality will not work.")
        llm = None
else:
    # Fallback or local model initialization
    # Example: llm = HuggingFaceEndpoint(repo_id="...") or Ollama(model="...")
    print(f"Warning: LLM provider {LLM_PROVIDER} not configured. Chat functionality will not work.")
    llm = None # Placeholder

# --- Prompt Templates ---
PROMPT_TEMPLATE = """
You are an AI assistant specialized in data quality and analytics.
The user has performed data quality checks on a dataset.
The results of the analysis are provided in JSON format under the key 'analysis_results'.
Based on these results, answer the user's query in a clear, concise, and informative way.
If the query is about trends or historical data, note that only the latest analysis result is provided here.
Always respond in the language specified by the user (language_code).
If the query is unrelated to the analysis results, politely inform the user.

Analysis Results:
{analysis_results}

User Query:
{query}

Language Code:
{language_code}

Response:
"""

# --- Core Function ---
def get_ai_insights(query: str, analysis_results: Dict[str, Any], language_code: str = "en") -> str:
    """
    Queries the LLM with analysis results and a user query to generate insights.
    """
    if not llm:
        return "LLM is not configured or API key is missing. Please set up an LLM provider and API key."

    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    chain = prompt | llm | StrOutputParser()

    try:
        response = chain.invoke({
            "analysis_results": analysis_results,
            "query": query,
            "language_code": language_code
        })
        return response
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return f"Sorry, I encountered an error processing your request: {str(e)}"

# Example usage in chat endpoint
# query = "Summarize anomalies in this batch"
# analysis_results = { ... } # from database or session
# response = get_ai_insights(query, analysis_results, "en")