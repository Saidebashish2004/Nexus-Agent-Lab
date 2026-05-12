from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import os

def architect_agent(state):
    print("\n--- 🏗️  PHASE 4: ARCHITECTURAL CODE GENERATION ---")
    
    design_doc = state.get("research_paper", "")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview", 
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.1  # Very low temperature for high precision code
    )
    
    prompt = f"""
    You are the Lead Systems Architect. Based on this Final Design Document:
    {design_doc}
    
    Your task is to generate the "Boilerplate Core" for the GridVibe Sentinel project.
    
    Follow these specific requirements from the document:
    1. Define the 'PhysicalConstraints' using Pydantic V2.
    2. Create the 'GridState' data class to track SoC and load.
    3. Implement the 'GuardrailProxy' function that intercepts an LLM action 
       and validates it against the physical constraints (SoC 10%-95%).
    
    Provide the code in a single, production-ready Python block.
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # We pass the design doc forward but also add the new code_files
    return {
        "status": "Architecture and Core Logic Ready",
        "code_files": [{"name": "core_logic.py", "content": response.content}]
    }