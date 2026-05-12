from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from tools.search_tool import get_web_search_tool
import os

def scout_agent(state):
    """
    AGENT 1: THE SCOUT
    Updated for Gemini 3.x (May 2026)
    """
    print("\n--- 🚀 PHASE 1: SCOUTING TOPIC & DIFFICULTY ---")
    
    google_key = os.getenv("GOOGLE_API_KEY")
    if not google_key:
        return {"status": "Error", "research_paper": "GOOGLE_API_KEY missing in .env"}

    topic = state.get("topic", "AI/ML Trends")
    
    try:
        # Using Gemini 3 Flash - The 2026 standard for agentic speed
        llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview", 
            google_api_key=google_key,
            temperature=0.7
        )
        
        search = get_web_search_tool()
        
        print(f"Browsing the live web for breakthroughs in: {topic}...")
        results = search.invoke(f"Current technical breakthroughs and project gaps in {topic} May 2026")
        
        prompt = f"""
        You are a Strategic AI Planner. 
        Analyze these real-time search results: {results}
        
        The user wants a project about: '{topic}'
        
        Suggest exactly 3 project paths:
        1. [EASY]: Simple logic, 1-2 files, minimal dependencies.
        2. [MEDIUM]: Full-stack, API integration, database usage.
        3. [HARD]: Advanced AI (GNN, Agents), IoT, or complex system architecture.
        
        Format your response in clean Markdown. End with a recommendation on which path is trending.
        """
        
        response = llm.invoke([HumanMessage(content=prompt)])
        
        return {
            "status": "Scouting Complete", 
            "research_paper": response.content,
            "difficulty": "Selection Pending"
        }

    except Exception as e:
        error_info = f"Agent 1 failed: {str(e)}"
        print(f"[ERROR] {error_info}")
        return {"status": "Error", "research_paper": error_info}