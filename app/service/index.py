
import os
import time

from dotenv import load_dotenv
from qdrant_client import QdrantClient

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# 1. Create chunks with ownership metadata
def creating_chunks(text_content, contract_id, filename, user_id):

    document = Document(
        page_content=text_content,
        metadata={
            "contract_id": str(contract_id),
            "filename": filename,
            "user_id": str(user_id)
        }
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    return splitter.split_documents([document])


# 2. Initialize Gemini embeddings
embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=api_key,
    task_type="RETRIEVAL_DOCUMENT"
)


# 3. Connect to Qdrant
QDRANT_URL = "http://localhost:6333"

client = QdrantClient(url=QDRANT_URL)

collection_name = "Vakeel_Gemini_chunks"


# 4. Index contract
def index_contract(text_content, contract_id, filename, user_id):

    chunks = creating_chunks(
        text_content,
        contract_id,
        filename,
        user_id
    )

    if not chunks:
        raise ValueError("No chunks generated from contract.")

    print(f"Total chunks: {len(chunks)}")

    BATCH_SIZE = 10
    RETRIES = 3

    vector_store = None

    collection_exists = client.collection_exists(collection_name)

    if collection_exists:
        vector_store = QdrantVectorStore(
            client=client,
            collection_name=collection_name,
            embedding=embedding_model
        )

    for i in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[i:i + BATCH_SIZE]

        print(
            f"\nProcessing chunks "
            f"{i + 1} to {i + len(batch)} "
            f"out of {len(chunks)}"
        )

        for attempt in range(RETRIES):

            try:

                if vector_store is None:

                    vector_store = QdrantVectorStore.from_documents(
                        documents=batch,
                        embedding=embedding_model,
                        url=QDRANT_URL,
                        collection_name=collection_name
                    )

                else:

                    vector_store.add_documents(batch)

                print("Batch successfully indexed!")
                break

            except Exception as e:

                error_message = str(e)

                if (
                    "429" in error_message
                    or "RESOURCE_EXHAUSTED" in error_message
                ):

                    if attempt < RETRIES - 1:

                        wait_time = 65 * (attempt + 1)

                        print(
                            f"Rate limit reached. "
                            f"Retrying after {wait_time} seconds..."
                        )

                        time.sleep(wait_time)

                    else:
                        raise

                else:
                    raise

        else:
            raise RuntimeError(
                f"Failed to index batch starting at chunk {i + 1}"
            )

        if i + BATCH_SIZE < len(chunks):
            time.sleep(10)

    print("\n================================")
    print("INDEXING COMPLETED SUCCESSFULLY!")
    print(f"Contract ID: {contract_id}")
    print(f"User ID: {user_id}")
    print(f"Total chunks indexed: {len(chunks)}")
    print(f"Qdrant collection: {collection_name}")
    print("================================")

    return len(chunks)
