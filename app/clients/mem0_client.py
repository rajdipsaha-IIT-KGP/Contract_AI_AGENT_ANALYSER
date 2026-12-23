
import os

from dotenv import load_dotenv
from mem0 import Memory
from openai import OpenAI

load_dotenv()

# Gemini client
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# Mem0 configuration
config = {
    "version": "v1.1",

    "embedder": {
        "provider": "gemini",
        "config": {
            "model": "models/gemini-embedding-001",
            "api_key": os.getenv("GEMINI_API_KEY"),
            "embedding_dims": 768
        }
    },

    "llm": {
        "provider": "gemini",
        "config": {
            "model": "gemini-2.5-flash",
            "api_key": os.getenv("GEMINI_API_KEY")
        }
    },

    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "gemini_memories",
            "embedding_model_dims": 768
        }
    }
}

# Initialize Mem0
mem_client = Memory.from_config(config)


def search_memories(query: str, user_id: str):
    """Retrieve relevant memories for a user."""

    result = mem_client.search(
        query=query,
        filters={"user_id": user_id}
    )

    return result.get("results", [])


def save_conversation(query: str, answer: str, user_id: str):
    """Save the conversation in Mem0."""

    mem_client.add(
        user_id=user_id,
        messages=[
            {
                "role": "user",
                "content": query
            },
            {
                "role": "assistant",
                "content": answer
            }
        ]
    )
