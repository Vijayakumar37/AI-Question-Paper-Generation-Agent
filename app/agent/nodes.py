import os
import json
from langchain_core.messages import HumanMessage, AIMessage
from langchain_groq import ChatGroq
from typing import TypedDict, List, Dict, Any
from app.api.question_routes import get_db
from app.models.subject import Subject
from app.rag.retriever import get_retriever
from app.services.llm_service import generate_questions
from app.database.db import SessionLocal
from app.models.question import Question

class AgentState(TypedDict):
    messages: List[Any]
    intent: str
    parameters: Dict[str, Any]
    response: str
    intermediate_result: str

def get_llm():
    return ChatGroq(temperature=0, model_name="llama-3.1-8b-instant", groq_api_key=os.getenv("GROQ_API_KEY"))

def parse_intent(state: AgentState) -> AgentState:
    llm = get_llm()
    last_message = state["messages"][-1].content
    
    prompt = f"""
    You are an intent parser for an AI Question Paper Generation system.
    Analyze the following user query and extract the intent and parameters.
    
    Possible Intents:
    - "generate_questions": User wants to generate specific questions (e.g., "Generate 10 two-mark questions from Unit 3 for Computer Networks").
    - "general_chat": Any other greeting or question.
    
    Extract these parameters if present:
    - "subject_name": Name of the subject.
    - "unit": Integer unit number.
    - "marks": Integer marks (2 or 16).
    - "count": Integer number of questions to generate.
    
    Respond STRICTLY with a valid JSON object. No Markdown, no comments.
    Format:
    {{
        "intent": "generate_questions" | "general_chat",
        "parameters": {{
            "subject_name": "Context or None",
            "unit": 1,
            "marks": 2,
            "count": 5
        }}
    }}
    
    User Query: {last_message}
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.replace("```json", "").replace("```", "").strip()
        parsed = json.loads(content)
        return {
            "intent": parsed.get("intent", "general_chat"),
            "parameters": parsed.get("parameters", {})
        }
    except Exception as e:
        return {"intent": "general_chat", "parameters": {}}

def execute_action(state: AgentState) -> AgentState:
    if state.get("intent") == "generate_questions":
        params = state.get("parameters", {})
        subject_name = params.get("subject_name")
        unit = params.get("unit", 1)
        marks = params.get("marks", 2)
        count = params.get("count", 5)
        
        db = SessionLocal()
        try:
            subject = None
            if subject_name:
                subject = db.query(Subject).filter(Subject.name.ilike(f"%{subject_name}%")).first()
            if not subject:
                # Default to the first subject if not found for demo purposes
                subject = db.query(Subject).first()
                
            if not subject:
                return {"intermediate_result": "No subjects found in the database. Please add a subject first."}
                
            # Perform RAG
            retriever = get_retriever()
            # Fetch context for the unit
            docs = retriever.invoke(f"Unit {unit}")
            context = "\n".join([doc.page_content for doc in docs])
            
            if not context.strip():
                 return {"intermediate_result": f"Could not find any PDF context for Unit {unit}. Make sure a PDF is uploaded."}

            generated_text = generate_questions(context, marks, count)
            
            # Store in DB
            q = Question(
                subject_id=subject.id,
                unit=unit,
                marks=marks,
                question_text=generated_text,
                generated_by=1 # Dummy ID for chatbot
            )
            db.add(q)
            db.commit()
            
            return {"intermediate_result": f"Successfully generated questions for {subject.name} - Unit {unit}:\n\n{generated_text}"}
        except Exception as e:
            return {"intermediate_result": f"Error generating questions: {str(e)}"}
        finally:
            db.close()
            
    return {"intermediate_result": ""}

def generate_response(state: AgentState) -> AgentState:
    llm = get_llm()
    last_message = state["messages"][-1].content
    intent = state.get("intent", "general_chat")
    
    if intent == "generate_questions" and state.get("intermediate_result"):
        response_text = state["intermediate_result"]
    else:
        # General chat
        prompt = f"You are a helpful AI assistant for a Question Paper Generation system. Answer the user nicely. User: {last_message}"
        resp = llm.invoke([HumanMessage(content=prompt)])
        response_text = resp.content
        
    messages = state.get("messages", []) + [AIMessage(content=response_text)]
    return {"messages": messages, "response": response_text}
