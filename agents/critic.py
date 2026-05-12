from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import os

def critic_agent(state):
    print("\n--- ⚖️  PHASE 2: TECHNICAL CRITIQUE ---")
    
    # We take the scouting report from the state
    report = state.get("research_paper", "")
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview", 
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    prompt = f"""
    You are a Senior Technical Architect. Review the following project proposal:
    {report}
    
    Focusing specifically on the [MEDIUM] path, identify:
    1. Technical Risks: (e.g., API rate limits for weather data).
    2. Logic Gaps: (e.g., What happens if the battery is already full?).
    3. Security Concerns: (e.g., Protecting the decision logs).
    
    Provide a "Refined Specification" that Agent 4 (The Architect) can use to write code.
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # We update the state with the critique
    return {
        "status": "Critique Complete",
        "research_paper": response.content # We overwrite or append the refined plan
    }