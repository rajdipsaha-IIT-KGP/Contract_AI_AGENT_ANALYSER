
import os

from dotenv import load_dotenv
from qdrant_client import QdrantClient, models
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore

load_dotenv()

# Initialize Gemini embeddings
embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    task_type="RETRIEVAL_QUERY",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

# Connect to Qdrant
qdrant_client = QdrantClient(
    url="http://localhost:6333"
)

# Connect to contract collection
vector_store = QdrantVectorStore(
    client=qdrant_client,
    collection_name="Vakeel_Gemini_chunks",
    embedding=embedding_model
)


def retrieve_contract_chunks(
    query: str,
    contract_id: str,
    user_id: str,
    k: int = 4
):
    """Retrieve contract chunks belonging to a specific user."""

    search_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="metadata.contract_id",
                match=models.MatchValue(value=contract_id)
            ),
            models.FieldCondition(
                key="metadata.user_id",
                match=models.MatchValue(value=user_id)
            )
        ]
    )

    results = vector_store.similarity_search(
        query=query,
        k=k,
        filter=search_filter
    )

    return results
