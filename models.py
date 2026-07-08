from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    message: str = Field(..., description="The user's natural language business analytics question")

class ChatResponse(BaseModel):
    answer: str = Field(..., description="Data-backed natural language response")
    sql_query: Optional[str] = Field(None, description="The SQL query that was executed to get the answer")
    error: Optional[str] = Field(None, description="Any database error message that occurred")
