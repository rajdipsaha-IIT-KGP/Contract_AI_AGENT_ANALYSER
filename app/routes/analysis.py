from fastapi import APIRouter,HTTPException
from app.config import GEMINI_API_KEY
from app.database import contracts_collection,analysis_collection
from bson import ObjectId
from bson.errors import InvalidId
from app.service.gemini import gemini_analyze_contract

router = APIRouter(
    prefix="/analysis",
    tags=["analysis"]
)


@router.post("/analyze/{contract_id}")
async def analyze_contract(contract_id: str):
    """
    Analyze the contract with the given ID.
    """
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is not set in the environment variables."
        )

    contract = contracts_collection.find_one({"_id": ObjectId(contract_id)})

    if not contract.get("text_content"):
        raise HTTPException(
            status_code=404,
            detail=f"Contract with ID {contract_id} not found or has no text content."
        )

    contracts_collection.update_one(
        {"_id": ObjectId(contract_id)},
        {"$set": {"status": "analyzing"}}
    )

    result = await gemini_analyze_contract(contract_id, contract["text_content"])
    doc = result.model_dump()
    insert_result = analysis_collection.insert_one(doc)
    result.id = str(insert_result.inserted_id)

    contracts_collection.update_one(
            {"_id": ObjectId(contract_id)},
            {"$set": {"status": "analyzing done"}}
        )
    
    return {
        "message": "Contract analysis completed successfully",
        "analysis_id": result.id,
        "contract_id": contract_id,
        "status": "completed",
        "summary": result.summary,
        "overall_risk_level": result.overall_risk_level,
        "recommendations": result.recommendations,
        "key_clauses": [clause.model_dump() for clause in result.key_clauses],
        "risk_flags": [risk.model_dump() for risk in result.risk_flags]
    }