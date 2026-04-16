from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List
from langchain_core.messages import HumanMessage, AIMessage
from app.agent.workflow import build_workflow
from app.core.security import get_current_user

router = APIRouter(prefix="/agent", tags=["AI Agent"])

class ChatRequest(BaseModel):
    message: str
    history: List[dict] = [] # [{"role": "user", "content": "..."}, {"role": "ai", "content": "..."}]

def convert_history(history: List[dict]):
    messages = []
    for msg in history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))
    return messages

@router.post("/chat")
def chat_with_agent(request: ChatRequest, current_user = Depends(get_current_user)):
    messages = convert_history(request.history)
    messages.append(HumanMessage(content=request.message))
    
    app = build_workflow()
    
    # Run the graph
    initial_state = {
        "messages": messages,
        "intent": "unknown",
        "parameters": {},
        "intermediate_result": "",
        "response": ""
    }
    
    result = app.invoke(initial_state)
    
    return {"reply": result["response"]}
