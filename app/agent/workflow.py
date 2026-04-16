from langgraph.graph import StateGraph, END
from app.agent.nodes import AgentState, parse_intent, execute_action, generate_response

def build_workflow():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("parse_intent", parse_intent)
    workflow.add_node("execute_action", execute_action)
    workflow.add_node("generate_response", generate_response)
    
    workflow.set_entry_point("parse_intent")
    
    workflow.add_edge("parse_intent", "execute_action")
    workflow.add_edge("execute_action", "generate_response")
    workflow.add_edge("generate_response", END)
    
    app = workflow.compile()
    
    return app
