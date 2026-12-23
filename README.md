# ⚖️ Vakeel — AI-Powered Contract Analysis & Conversational Assistant

<p align="center">
  <b>Understand Contracts. Identify Risks. Ask Questions. Remember Everything.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white" />
  <img src="https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white" />
  <img src="https://img.shields.io/badge/Qdrant-DC244C?style=for-the-badge&logo=qdrant&logoColor=white" />
  <img src="https://img.shields.io/badge/Mem0-FF6B35?style=for-the-badge&logo=mem0&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Valkey-9933CC?style=for-the-badge&logo=redis&logoColor=white" />
</p>

---

## 📌 Overview

**Vakeel** is an AI-powered contract analysis and conversational assistant designed to simplify the understanding of complex legal documents.

It combines Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), vector databases, and long-term conversational memory to help users understand contracts, identify potentially risky clauses, and obtain context-aware answers.

Users can upload PDF or TXT documents, receive structured contract analysis, explore potential risks, and interact with an AI assistant that can remember relevant user preferences across different chat sessions.

Rather than simply generating responses using an LLM, Vakeel retrieves relevant information from uploaded documents and combines it with user-specific memories to produce more contextual responses.

## ✨ Key Features

### 📄 1. Intelligent Contract Upload
- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Calculate document word counts and page counts.
- Store contract information and extracted text in MongoDB.
- Generate unique identifiers for uploaded contracts.

### 🧠 2. AI-Powered Contract Analysis
- Analyze uploaded documents using Google Gemini.
- Generate structured contract summaries.
- Identify important clauses and explain their meanings.
- Detect potentially risky provisions.
- Classify risks into LOW, MEDIUM, HIGH, and CRITICAL.
- Generate recommendations to help users understand potential risks.

### 🔍 3. Retrieval-Augmented Generation (RAG)
- Split extracted contract text into smaller chunks.
- Generate semantic embeddings using Gemini Embeddings.
- Store document embeddings in Qdrant.
- Retrieve relevant document chunks using semantic similarity search.
- Apply contract-level and user-level filters.
- Generate context-aware answers using Gemini.

### 💬 4. Conversational AI Assistant
- Create separate chat sessions for uploaded contracts.
- Ask questions about specific contract provisions.
- Receive contextual answers based on retrieved contract information.
- Maintain conversation history.
- Explain complex legal terminology in simple language.

### 🧩 5. Long-Term Conversational Memory with Mem0
- Extract potentially useful information from conversations.
- Store relevant user preferences and facts.
- Retrieve relevant memories when answering future questions.
- Support memory retrieval across separate chat sessions.
- Generate personalized responses using retrieved memories.

### 🔐 6. Authentication & User Management
- User registration and login.
- Password hashing.
- JWT-based authentication.
- Protected API endpoints.
- User-specific contract and chat access.

### ⚙️ 7. Asynchronous Background Processing
- Use RQ for background job execution.
- Use Valkey as the job queue backend.
- Process document indexing outside the main HTTP request.
- Track indexing status.
- Handle indexing failures.

### 💾 8. Persistent Storage
- MongoDB stores user information, contracts, analysis results, and chat history.
- Qdrant stores contract embeddings and Mem0 memories in separate collections.

---

# 🏗️ System Architecture

Vakeel uses a modular architecture that separates API handling, document processing, retrieval, memory management, and background execution.

## High-Level Architecture

```mermaid
flowchart TD
    A["User"] --> B["FastAPI Backend"]

    B --> C["Authentication - JWT"]
    B --> D["Contract Upload"]
    B --> E["Chat API"]
    B --> F["Contract Analysis API"]

    D --> G["Text Extraction"]
    G --> H["MongoDB"]
    G --> I["Valkey Job Queue"]

    I --> J["RQ Background Worker"]
    J --> K["Text Chunking"]
    K --> L["Gemini Embeddings"]
    L --> M[("Qdrant Contract Collection")]

    F --> N["Google Gemini"]
    N --> H

    E --> O["Chat Service"]
    O --> P["Mem0 Memory Retrieval"]
    O --> Q["Qdrant RAG Retrieval"]

    P --> R[("Qdrant Memory Collection")]
    Q --> M

    P --> S["Context Construction"]
    Q --> S

    S --> T["Google Gemini"]
    T --> U["AI Response"]

    U --> H
    U --> V["User"]
```

---

# 🔄 Complete Workflow

## 1. User Authentication

Users register and log in through the FastAPI authentication endpoints.

The authentication workflow:

1. User submits registration details.
2. Password is securely hashed.
3. User information is stored in MongoDB.
4. During login, submitted credentials are verified.
5. A JWT access token is generated.
6. Protected endpoints validate the token before allowing access.

## 2. Contract Upload Workflow

When a user uploads a contract:

1. FastAPI receives the uploaded PDF or TXT file.
2. The file is saved with a unique filename.
3. Text is extracted from the uploaded document.
4. Contract metadata and extracted text are stored in MongoDB.
5. An indexing job is submitted to the RQ queue.
6. The API returns the contract ID and indexing job ID without waiting for the entire indexing process.

## 3. Background Document Indexing

The background worker processes the document independently.

```mermaid
flowchart TD
    A["Extracted Contract Text"] --> B["Recursive Text Splitter"]
    B --> C["Document Chunks"]
    C --> D["Gemini Embedding Model"]
    D --> E["Vector Embeddings"]
    E --> F["Qdrant Vector Database"]
    F --> G["Update Contract Status"]
    G --> H["Indexed Successfully"]
```

**Indexing process:**

- Split text into smaller chunks.
- Maintain overlapping context between chunks.
- Generate embeddings using `gemini-embedding-001`.
- Attach metadata such as contract ID, filename, and user ID.
- Store embeddings and metadata in Qdrant.
- Update the MongoDB contract status after successful indexing.

## 4. Contract Risk Analysis

When the user requests contract analysis:

1. The backend retrieves the contract text from MongoDB.
2. The extracted content is sent to Google Gemini.
3. Gemini analyzes the document.
4. Important clauses are identified and explained.
5. Potential risks are categorized by severity.
6. Recommendations are generated.
7. The structured analysis is stored in MongoDB.

The analysis includes:

| Output | Description |
|---|---|
| Summary | Overall document summary |
| Contract Type | Classification of the document |
| Key Clauses | Important provisions and explanations |
| Risk Flags | Potentially problematic provisions |
| Risk Level | LOW, MEDIUM, HIGH, CRITICAL |
| Recommendations | Suggested actions and precautions |

## 5. RAG-Based Question Answering

When a user asks a question about a contract, Vakeel performs semantic retrieval.

```mermaid
flowchart TD
    A["User Question"] --> B["Query Embedding"]
    B --> C["Gemini Embedding Model"]
    C --> D["Semantic Similarity Search"]
    D --> E[("Qdrant")]
    E --> F["Relevant Contract Chunks"]
    F --> G["Context Construction"]
    G --> H["Gemini LLM"]
    H --> I["Context-Aware Answer"]
```

**How it works:**

1. Receive the user's question.
2. Generate a query embedding using Gemini.
3. Search the Qdrant contract collection.
4. Filter results using contract ID and user ID.
5. Retrieve the most relevant chunks.
6. Construct a prompt containing the retrieved context.
7. Send the prompt to Gemini.
8. Return the generated answer.

This approach helps the model answer questions using the uploaded document rather than relying only on its general knowledge.

## 6. Long-Term Memory with Mem0

Vakeel integrates Mem0 to provide persistent conversational memory.

Unlike ordinary chat history, Mem0 extracts and retrieves potentially useful information from previous conversations.

```mermaid
flowchart TD
    A["User Message"] --> B["Chat Service"]
    B --> C["Mem0 Memory Search"]
    C --> D[("Qdrant Memory Collection")]
    D --> E["Relevant User Memories"]

    B --> F["Contract RAG Retrieval"]
    F --> G["Relevant Contract Context"]

    E --> H["Context Construction"]
    G --> H

    H --> I["Gemini LLM"]
    I --> J["Personalized AI Response"]

    A --> K["Mem0 Memory Extraction"]
    J --> K
    K --> L["Mem0 Memory Storage"]
    L --> D
```

**Memory workflow:**

1. User sends a message.
2. Mem0 searches for relevant user-specific memories.
3. Relevant memories are retrieved from the memory vector collection.
4. Contract information is retrieved independently through RAG.
5. Both contexts are supplied to Gemini.
6. Gemini generates a personalized response.
7. The conversation is submitted to Mem0 for memory extraction and storage.

**Example:**

User in Chat 1:

> My name is Rajdip. I prefer simple explanations with practical examples.

Later, in Chat 2:

> What is my name?

Vakeel can retrieve the previously stored information and respond:

> Your name is Rajdip.

This allows the assistant to personalize conversations across separate chat sessions.

---

# 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend API framework |
| Google Gemini | LLM for contract analysis and chat |
| Gemini Embeddings | Semantic document and query embeddings |
| LangChain | Document processing and vector retrieval integration |
| Qdrant | Vector database for RAG and memory |
| Mem0 | Long-term conversational memory |
| MongoDB | Persistent application database |
| Valkey | Background job queue backend |
| RQ | Asynchronous task processing |
| PyJWT | JWT authentication |
| pwdlib | Password hashing |
| Docker | Containerized infrastructure |
| Uvicorn | ASGI server |

---

# 🗄️ Database Design

Vakeel uses MongoDB and Qdrant for different storage requirements.

## MongoDB Collections

| Collection | Purpose |
|---|---|
| `users` | User accounts and authentication information |
| `contracts` | Uploaded contract metadata and extracted text |
| `analysis` | Contract analysis results |
| `chats` | Chat sessions and conversation history |

## Qdrant Collections

| Collection | Purpose |
|---|---|
| `Vakeel_Gemini_chunks` | Contract chunks and their embeddings |
| `gemini_memories` | User-specific conversational memories |

Keeping contract embeddings and conversational memories in separate collections helps maintain separation between document retrieval and user memory.

---

# 📡 API Endpoints

The following endpoints are implemented in the current backend.

## Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/signup` | Register a new user |
| POST | `/auth/login` | Authenticate a user |
| POST | `/auth/token` | Obtain an OAuth2-compatible access token |
| GET | `/auth/me` | Retrieve the authenticated user's information |

## Contract Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/contracts/upload` | Upload a contract |
| GET | `/contracts/...` | Contract retrieval and management routes |

## Contract Analysis

| Method | Endpoint | Description |
|---|---|---|
| POST | `/analysis/...` | Contract analysis routes |

## Conversational Assistant

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat/create/{contract_id}` | Create a chat session |
| POST | `/chat/{chat_id}/message` | Send a message and receive an AI response |
| GET | `/chat/{chat_id}/history` | Retrieve chat history |

> Additional contract and analysis route paths may vary according to the router implementation.

---

# 🚀 Getting Started

Follow these instructions to run Vakeel locally.

## Prerequisites

Make sure you have installed:

- Python 3.11+
- Docker Desktop
- Git
- MongoDB
- Qdrant
- Valkey
- Google Gemini API key

## 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL

cd Vakeel
```

## 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

For Windows:

```bash
venv\Scripts\activate
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key

BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
API_KEY=your_gemini_api_key
MODEL=gemini-2.5-flash

MONGODB_URI=your_mongodb_connection_string

JWT_SECRET_KEY=your_secure_random_secret
```

Add any additional environment variables required by your local configuration.

**Important:** Never commit your `.env` file or expose API keys and authentication secrets publicly.

## 5. Start Infrastructure Services

Start Docker Desktop.

Run Qdrant and Valkey using your Docker Compose configuration.

```bash
docker compose up -d
```

Make sure MongoDB is also running and accessible using your configured connection URI.

## 6. Start FastAPI

From the project root:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

## 7. Start the RQ Background Worker

Open a separate terminal.

Activate the virtual environment and navigate to the project directory.

Run:

```bash
rq worker --worker-class rq.worker.SpawnWorker
```

The worker listens for background jobs and processes contract indexing tasks.

---

# 📁 Project Structure

The following is a high-level representation of the backend organization.

```text
Vakeel/
│
├── app/
│   ├── clients/
│   │   ├── mem0_client.py
│   │   └── rq_client.py
│   │
│   ├── Model/
│   │   ├── models.py
│   │   ├── auth_models.py
│   │   └── chat_models.py
│   │
│   ├── routes/
│   │   ├── auth.py
│   │   ├── contracts.py
│   │   ├── analysis.py
│   │   └── chat.py
│   │
│   ├── queues/
│   │   └── indexing_worker.py
│   │
│   ├── service/
│   │   ├── index.py
│   │   ├── retrieval.py
│   │   └── chat_service.py
│   │
│   ├── database.py
│   ├── auth.py
│   ├── config.py
│   └── main.py
│
├── uploads/
├── venv/
├── .env
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

*Note: This illustrates the main modules and may need adjustment to match the exact repository structure.*

---

# 🔮 Future Improvements

The following features are planned for future development:

- [ ] React + TypeScript frontend.
- [ ] Real-time streaming responses using Server-Sent Events.
- [ ] Contract comparison and clause-level comparison.
- [ ] Source citations with page and clause references.
- [ ] Advanced document search across multiple contracts.
- [ ] Improved hallucination detection and RAG evaluation.
- [ ] Automated unit and integration testing.
- [ ] Production deployment and monitoring.
- [ ] Document version management.

---

# 🎯 Project Objective

The goal of Vakeel is to make contract understanding more accessible through AI.

By combining RAG, semantic search, long-term memory, and LLM-powered analysis, Vakeel aims to provide an intelligent assistant that understands uploaded documents, remembers relevant user context, and helps users make more informed decisions.

---

# ⚠️ Disclaimer

Vakeel is an AI-powered document analysis and informational assistant. It is not a substitute for professional legal advice.

AI-generated summaries, explanations, and risk assessments may contain inaccuracies. Users should consult a qualified legal professional before making legal decisions.

---

<p align="center">
  <b>Built with ❤️ using Python, FastAPI, Gemini, RAG, Qdrant and Mem0.</b>
</p>

<p align="center">
  ⭐ If you find this project interesting, consider giving the repository a star!
</p>
