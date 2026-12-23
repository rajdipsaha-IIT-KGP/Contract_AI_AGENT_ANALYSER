
from bson import ObjectId

from app.database import contracts_collection
from app.service.index import index_contract


def process_contract(
    text_content: str,
    contract_id: str,
    filename: str,
    user_id: str
):
    print(f"Starting indexing for contract: {contract_id}")

    try:

        # 1. Generate embeddings and store chunks in Qdrant
        total_chunks = index_contract(
            text_content=text_content,
            contract_id=contract_id,
            filename=filename,
            user_id=user_id
        )

        # 2. Update MongoDB status
        contracts_collection.update_one(
            {"_id": ObjectId(contract_id)},
            {
                "$set": {
                    "status": "indexed",
                    "total_chunks": total_chunks
                }
            }
        )

        print("Contract indexed successfully!")

        return {
            "status": "success",
            "contract_id": contract_id,
            "user_id": user_id,
            "total_chunks": total_chunks
        }

    except Exception as e:

        contracts_collection.update_one(
            {"_id": ObjectId(contract_id)},
            {
                "$set": {
                    "status": "indexing_failed"
                }
            }
        )

        print(f"Indexing failed: {e}")

        raise
