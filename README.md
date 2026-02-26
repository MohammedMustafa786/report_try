# HR Query & Policy Assistance Chatbot

**A Production-Ready Retrieval-Augmented HR Intelligence System**

---

## Executive Summary

The HR Query & Policy Assistance Chatbot is a production-grade, retrieval-augmented generation (RAG) system designed to deliver accurate, context-aware responses to HR policy queries.

Instead of relying on generic language model outputs, this system grounds every answer in real policy documents. It retrieves relevant sections from verified HR manuals and generates responses strictly from those sources, ensuring factual integrity, traceability, and transparency.

Built with a modular architecture, the platform can be seamlessly adapted to any organization’s HR documentation ecosystem.

---

## Core Capabilities

* Multi-format document ingestion (PDF, DOCX, TXT)
* Vector-based semantic search using FAISS or Chroma
* Context-aware conversational memory
* Structured source citations with page references
* Query logging and feedback tracking
* Streamlit-based web interface with admin controls
* REST API via Flask for system integration
* Docker-based containerized deployment
* Automated test suites and evaluation framework

---

## Knowledge Base Sources

The default implementation includes the following public HR references:

1. **Indian Institute of Management Ahmedabad – HR Policy Manual 2023**
   [https://www.iima.ac.in/sites/default/files/2022-12/HR%20Policy%20Manual%202023.pdf](https://www.iima.ac.in/sites/default/files/2022-12/HR%20Policy%20Manual%202023.pdf)

2. **Public Counsel – Employee Handbook for Nonprofits and Small Businesses**
   [https://publiccounsel.org/wp-content/uploads/2021/12/Employee-Handbook-for-Nonprofits-and-Small-Businesses.pdf](https://publiccounsel.org/wp-content/uploads/2021/12/Employee-Handbook-for-Nonprofits-and-Small-Businesses.pdf)

3. Project Report: HR Query and Policy Assistance Chatbot Using LangChain and GPT Models

The system is designed so these documents can be replaced entirely with your organization’s internal HR policies.

---

## Technology Stack

* Python 3.13 (compatible with 3.10+)
* LangChain for orchestration
* OpenAI GPT models for response generation
* FAISS or Chroma for vector search
* Streamlit for the web interface
* Flask for REST API services
* SQLite with SQLAlchemy for persistence
* Docker for containerization

Fully tested on Windows 11 with PowerShell 5.1.

---

## Project Structure

```
hr-chatbot/
├── README.md
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── src/
│   ├── app.py
│   ├── api.py
│   ├── core/
│   │   ├── ingestion.py
│   │   ├── embeddings_store.py
│   │   ├── retriever_chain.py
│   │   ├── prompts.py
│   │   ├── memory.py
│   │   └── logger.py
│   ├── db/
│   │   ├── models.py
│   │   └── init_db.py
│   ├── tests/
│   │   ├── test_ingestion.py
│   │   ├── test_retrieval.py
│   │   └── test_end_to_end.py
│   └── utils/
│       ├── config.py
│       └── helpers.py
├── data/
│   ├── raw_docs/
│   └── vector_store/
└── notebooks/
```

The architecture intentionally separates ingestion, retrieval, generation, logging, and database layers to ensure maintainability and scalability.

---

## Installation and Setup

### Step 1: Navigate to the Project Directory

```powershell
cd C:\Users\LENOVO\Documents\Projects\hr-chatbot
```

### Step 2: Create and Activate Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you encounter an execution policy error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Copy `.env.example` to `.env` and configure:

```
OPENAI_API_KEY=your_openai_api_key_here
EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-4o-mini
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
RETRIEVAL_K=6
VECTOR_STORE_TYPE=faiss
```

### Step 5: Ingest Documents

```powershell
python -m src.core.ingestion
```

This process:

* Downloads public HR documents
* Processes files in `data/raw_docs/`
* Creates embeddings
* Persists the vector index in `data/vector_store/`

### Step 6: Initialize Database

```powershell
python -m src.db.init_db
```

---

## Application Usage

### Streamlit Web Interface

```powershell
streamlit run src/app.py
```

Access at: [http://localhost:8501](http://localhost:8501)

Features include:

* Interactive chat with conversation history
* Inline source citations
* Feedback tracking
* Admin panel for document uploads
* Re-indexing controls
* Query log viewer

---

### Flask REST API

```powershell
python src/api.py
```

Available at: [http://localhost:5000](http://localhost:5000)

Endpoint: POST `/ask`

Request:

```json
{
  "user_id": "user123",
  "message": "What is the maternity leave policy?",
  "conversation_id": "conv456"
}
```

Response:

```json
{
  "response": "According to the IIMA HR Policy Manual 2023...",
  "sources": [
    {
      "title": "IIMA_HR_Policy_Manual_2023.pdf",
      "page": 15,
      "score": 0.89
    }
  ],
  "conversation_id": "conv456"
}
```

---

## Docker Deployment

```powershell
docker-compose up --build
```

Services:

* Streamlit UI: [http://localhost:8501](http://localhost:8501)
* Flask API: [http://localhost:5000](http://localhost:5000)

---

## Testing Framework

Run all tests:

```powershell
pytest src/tests/ -v
```

Specific test suites:

```powershell
pytest src/tests/test_ingestion.py -v
pytest src/tests/test_retrieval.py -v
pytest src/tests/test_end_to_end.py -v
```

---

## Evaluation Framework

```powershell
python -m src.utils.evaluate
```

Tracked metrics:

* Accuracy (target ≥ 90%)
* Latency (target < 3 seconds)
* Retrieval precision (target ≥ 85%)

Results stored in `data/eval_results.json`.

---

## Customization Guide

To adapt this chatbot for your organization:

1. Replace documents in `data/raw_docs/`
2. Modify tone and behavior in `src/core/prompts.py`
3. Adjust retrieval parameters in `.env`
4. Customize Streamlit theme via `.streamlit/config.toml`
5. Integrate authentication in `src/app.py` and `src/api.py`

The modular design ensures minimal code changes when onboarding new policy corpora.

---

## System Architecture

```
User Query
    ↓
Streamlit UI or REST API
    ↓
Retriever Chain (LangChain)
    ↓
Vector Store (FAISS/Chroma)
    ↓
Top-K Context Retrieval
    ↓
LLM Response Generation (Grounded)
    ↓
Response with Citations
    ↓
Database Logging
```

---

## Safety and Data Governance

* Responses strictly grounded in retrieved policy text
* Mandatory source citation for factual claims
* Hashed storage of email identifiers
* Explicit fallback when no relevant policy is found
* Zero hallucination instruction within prompt design

---

## Performance Benchmarks

* Accuracy: ≥ 90%
* Average latency: < 3 seconds
* Retrieval precision: ≥ 85%

---

## Production Deployment Options

### Local Development

```powershell
streamlit run src/app.py
```

### Docker (Detached Mode)

```powershell
docker-compose up -d
```

### Cloud Deployment

AWS ECS:

1. `docker build -t hr-chatbot .`
2. Push to ECR
3. Deploy via ECS task definition

Azure Container Apps:

```bash
az containerapp up --name hr-chatbot --resource-group rg-hr-chatbot
```

Google Cloud Run:

```bash
gcloud run deploy hr-chatbot --image gcr.io/project/hr-chatbot
```

---

## Monitoring and Observability

Recommended integrations:

* CloudWatch / Azure Monitor / Stackdriver
* UptimeRobot or Pingdom
* Sentry for error tracking
* Google Analytics or Mixpanel for usage analytics

---

## Roadmap

* Multi-language policy support
* Voice interface integration
* Advanced analytics dashboard
* Custom fine-tuned embeddings
* HRIS integrations
* Mobile application interface

---

## License

MIT License

---

## Closing Note

This project demonstrates how retrieval-augmented generation can be deployed responsibly within enterprise HR environments. By combining structured document retrieval with controlled language model generation, it delivers both usability and reliability.

Designed for adaptability, built for production, and structured for scale.

**Built with ❤️ for better HR support**
