
from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime, timezone
from uuid import uuid4

from app.auth import get_current_user
from app.database import chats_collection, contracts_collection
from app.Model.chat_models import ChatMessageRequest
from app.service.chat_service import generate_chat_response

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


# Create a new chat for a contract
@router.post("/create/{contract_id}")
async def create_chat(
    contract_id: str,
    user_id: str = Depends(get_current_user)
):
    if not ObjectId.is_valid(contract_id):
        raise HTTPException(status_code=400, detail="Invalid contract ID")

    contract = contracts_collection.find_one({
        "_id": ObjectId(contract_id),
        "user_id": user_id
    })

    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")

    chat_id = str(uuid4())

    chat_document = {
        "chat_id": chat_id,
        "user_id": user_id,
        "contract_id": contract_id,
        "messages": [],
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }

    chats_collection.insert_one(chat_document)

    return {
        "message": "Chat created successfully",
        "chat_id": chat_id,
        "contract_id": contract_id
    }


# Send a message
@router.post("/{chat_id}/message")
async def send_message(
    chat_id: str,
    request: ChatMessageRequest,
    user_id: str = Depends(get_current_user)
):
    chat = chats_collection.find_one({
        "chat_id": chat_id,
        "user_id": user_id
    })

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    chat_history = chat.get("messages", [])

    try:
        answer = generate_chat_response(
            query=request.query,
            user_id=user_id,
            contract_id=chat["contract_id"],
            chat_history=chat_history
        )

        now = datetime.now(timezone.utc)

        messages = [
            {
                "role": "user",
                "content": request.query,
                "timestamp": now
            },
            {
                "role": "assistant",
                "content": answer,
                "timestamp": now
            }
        ]

        chats_collection.update_one(
            {
                "chat_id": chat_id,
                "user_id": user_id
            },
            {
                "$push": {"messages": {"$each": messages}},
                "$set": {"updated_at": now}
            }
        )

        return {
            "chat_id": chat_id,
            "answer": answer
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate response: {str(e)}"
        )


# Get chat history
@router.get("/{chat_id}/history")
async def get_chat_history(
    chat_id: str,
    user_id: str = Depends(get_current_user)
):
    chat = chats_collection.find_one({
        "chat_id": chat_id,
        "user_id": user_id
    })

    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    return {
        "chat_id": chat_id,
        "messages": chat.get("messages", [])
    }
