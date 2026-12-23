
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException

from app.clients.mem0_client import (
    client,
    search_memories,
    save_conversation
)

from app.service.retrieval import retrieve_contract_chunks
from app.database import contracts_collection


def generate_chat_response(
    query: str,
    user_id: str,
    contract_id: str,
    chat_history: list = None
):

    # 1. Validate contract ID
    try:
        object_id = ObjectId(contract_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid contract ID"
        )

    # 2. Verify contract ownership
    contract = contracts_collection.find_one({
        "_id": object_id,
        "user_id": user_id
    })

    if not contract:
        raise HTTPException(
            status_code=404,
            detail="Contract not found"
        )

    # 3. Retrieve relevant memories from Mem0
    memories = search_memories(
        query=query,
        user_id=user_id
    )

    memory_context = "\n".join(
        [
            f"- {item.get('memory', '')}"
            for item in memories
        ]
    )

    # 4. Retrieve relevant contract chunks from Qdrant
    documents = retrieve_contract_chunks(
        query=query,
        contract_id=contract_id,
        user_id=user_id
    )

    contract_context = "\n\n".join(
        [doc.page_content for doc in documents]
    )

    # 5. Prepare system prompt
    system_prompt = f"""
    You are Vakeel, an AI-powered contract assistant.

    User memories:
    {memory_context}

    Contract information:
    {contract_context}

    Instructions:
    - Answer using the provided contract information.
    - Never invent contract clauses.
    - If information is unavailable, clearly say so.
    - Explain legal terminology in simple language.
    - Do not present yourself as a lawyer.
    """

    # 6. Prepare conversation messages
    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    if chat_history:
        messages.extend(chat_history[-10:])

    messages.append({
        "role": "user",
        "content": query
    })

    # 7. Generate Gemini response
    response = client.chat.completions.create(
        model="gemini-2.5-flash",
        messages=messages
    )

    answer = response.choices[0].message.content

    # 8. Save conversation in Mem0
    save_conversation(
        query=query,
        answer=answer,
        user_id=user_id
    )

    return answer
