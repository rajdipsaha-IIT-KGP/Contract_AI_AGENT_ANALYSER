
from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=10000)


class ChatResponse(BaseModel):
    chat_id: str
    answer: str
