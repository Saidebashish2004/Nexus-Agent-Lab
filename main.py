import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from state import ProjectState

# Importing all 4 Agents
from agents.scout import scout_agent 
from agents.critic import critic_agent
from agents.scholar import scholar_agent
from agents.architect import architect_agent

load_dotenv()

# 1. Initialize the Graph
builder = StateGraph(ProjectState)

# 2. Add Nodes
builder.add_node("scout", scout_agent)
builder.add_node("critic", critic_agent)
builder.add_node("scholar", scholar_agent)
builder.add_node("architect", architect_agent)

# 3. Define the Flow: Scout -> Critic -> Scholar -> Architect
builder.add_edge(START, "scout")
builder.add_edge("scout", "critic")
builder.add_edge("critic", "scholar")
builder.add_edge("scholar", "architect")
builder.add_edge("architect", END)

# 4. Compile
app = builder.compile()

def format_ai_response(data):
    if isinstance(data, list):
        return "".join([item.get("text", "") for item in data if isinstance(item, dict)])
    return str(data)

if __name__ == "__main__":
    print("\n" + "="*60)
    print("--- 🛠️  NEXUS AGENT FACTORY: FULL PRODUCTION LINE ---")
    print("="*60)
    
    user_topic = input("\nEnter your project topic: ")
    
    initial_inputs = {
        "topic": user_topic, 
        "code_files": [], 
        "status": "Initializing"
    }
    
    print(f"\n[SYSTEM]: Processing '{user_topic}' through 4-agent orchestration...")
    
    try:
        for output in app.stream(initial_inputs):
            for node_name, state_update in output.items():
                print(f"\n>>> NODE COMPLETED: {node_name.upper()}")
                
                # Display Textual Reports (Scout, Critic, Scholar)
                if "research_paper" in state_update and state_update["research_paper"]:
                    clean_content = format_ai_response(state_update["research_paper"])
                    titles = {
                        "scout": "🚀 PHASE 1: STRATEGIC SCOUTING",
                        "critic": "⚖️  PHASE 2: TECHNICAL AUDIT",
                        "scholar": "📜 PHASE 3: FINAL DESIGN DOCUMENT"
                    }
                    if node_name in titles:
                        print(f"\n--- {titles[node_name]} ---")
                        print(clean_content)
                
                # Display Generated Code (Architect)
                if "code_files" in state_update and state_update["code_files"]:
                    print("\n--- 🛠️  PHASE 4: ARCHITECTED CORE LOGIC ---")
                    for file in state_update["code_files"]:
                        print(f"FILE: {file['name']}\n")
                        print(format_ai_response(file['content']))
                
                print("\n" + "-"*40)

    except Exception as e:
        print(f"\n[FATAL ERROR]: {e}")