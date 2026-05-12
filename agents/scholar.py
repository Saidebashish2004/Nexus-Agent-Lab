from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import os

def scholar_agent(state):
    print("\n--- 📜 PHASE 3: SCHOLARLY DOCUMENTATION ---")
    
    # We take the refined report from the state
    refined_spec = state.get("research_paper", "")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview", 
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    prompt = f"""
    You are a Research Scientist and Technical Writer. 
    Transform the following technical specification into a formal Project Design Document:
    {refined_spec}
    
    Structure the document with:
    1. **Title**: A catchy 2026-era project name.
    2. **Abstract**: 3-4 sentences on the project's impact.
    3. **Architecture Overview**: Describe the LangGraph + MCP + Guardrail flow.
    4. **Tech Stack**: Finalized list of libraries and frameworks.
    
    This document will serve as the 'Source of Truth' for the coding phase.
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    return {
        "status": "Documentation Complete",
        "research_paper": response.content 
    }