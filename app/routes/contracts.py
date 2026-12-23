
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)

import os
import uuid

from bson import ObjectId
from bson.errors import InvalidId

from app.config import (
    ALLOWED_EXTENSIONS,
    MAX_FILE_SIZE_MB,
    UPLOAD_DIRECTORY
)

from app.service.document_parser import extract_text, get_page_count
from app.Model.models import Contract
from app.database import contracts_collection
from app.auth import get_current_user

# RQ
from app.clients.rq_client import queue
from app.queues.indexing_worker import process_contract


router = APIRouter(
    prefix="/contracts",
    tags=["contracts"]
)


# UPLOAD CONTRACT
@router.post("/upload")
async def upload_contract(
    file: UploadFile = File(...),
    current_user_id: str = Depends(get_current_user)
):

    # 1. Validate extension
    ext = os.path.splitext(file.filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are allowed."
        )

    # 2. Read file
    content = await file.read()

    # 3. Validate size
    size = len(content) / (1024 * 1024)

    if size > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds {MAX_FILE_SIZE_MB} MB."
        )

    # 4. Save file
    os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)

    unique_filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIRECTORY, unique_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    # 5. Extract text
    parsed_text = extract_text(file_path)

    # 6. Create contract object
    contract_data = Contract(
        filename=unique_filename,
        original_name=file.filename,
        text_content=parsed_text,
        page_count=get_page_count(file_path),
        word_count=len(parsed_text.split()),
        status="indexing"
    )

    # 7. Add authenticated user ID
    doc = contract_data.model_dump()
    doc["user_id"] = current_user_id

    result = contracts_collection.insert_one(doc)

    contract_id = str(result.inserted_id)
    contract_data.id = contract_id

    # 8. Enqueue background indexing
    try:
        job = queue.enqueue(
    process_contract,
    parsed_text,
    contract_id,
    unique_filename,
    current_user_id
)

    except Exception as e:
        contracts_collection.update_one(
            {"_id": result.inserted_id},
            {"$set": {"status": "indexing_failed"}}
        )

        print(f"Failed to enqueue indexing: {e}")

        raise HTTPException(
            status_code=500,
            detail="Contract uploaded but indexing could not be scheduled."
        )

    return {
        "message": "Contract uploaded successfully",
        "filename": unique_filename,
        "word_count": contract_data.word_count,
        "id": contract_id,
        "status": "indexing",
        "job_id": job.id
    }


# LIST USER'S CONTRACTS
@router.get("/")
async def list_contracts(
    current_user_id: str = Depends(get_current_user)
):

    contracts = list(
        contracts_collection.find({
            "user_id": current_user_id
        })
    )

    for contract in contracts:
        contract["id"] = str(contract["_id"])
        del contract["_id"]

    return contracts


# GET A PARTICULAR CONTRACT
@router.get("/{contract_id}")
async def get_contract(
    contract_id: str,
    current_user_id: str = Depends(get_current_user)
):

    try:
        object_id = ObjectId(contract_id)

    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid contract ID"
        )

    contract = contracts_collection.find_one({
        "_id": object_id,
        "user_id": current_user_id
    })

    if not contract:
        raise HTTPException(
            status_code=404,
            detail="Contract not found"
        )

    contract["id"] = str(contract["_id"])
    del contract["_id"]

    return contract
