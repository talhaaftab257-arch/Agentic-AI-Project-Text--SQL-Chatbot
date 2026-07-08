import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models import ChatRequest, ChatResponse
from agent.agent import sql_agent

load_dotenv()

app = FastAPI(
    title="Agentic AI Text-to-SQL Analytics API",
    description="Backend API exposing a LangGraph agent that translates natural language queries into SQL analytics answers.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Translates a natural language question to a data-backed response.
    """
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY environment variable is missing. Please set it in your environment or a .env file."
        )
        
    try:
        # Run LangGraph SQL Agent
        inputs = {"question": request.message}
        results = sql_agent.invoke(inputs)
        
        return ChatResponse(
            answer=results.get("final_answer", "Sorry, I could not process your query."),
            sql_query=results.get("sql_query"),
            error=results.get("error")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent processing error: {str(e)}")

@app.get("/health")
def health_check():
    return {"status": "healthy"}
