# ComplianceQAPipeline

An end-to-end multimodal AI system for automated video compliance auditing, built with **LangGraph, FastAPI, Azure OpenAI, Azure Video Indexer, and Retrieval-Augmented Generation (RAG)**.

The pipeline transforms unstructured video content into structured compliance reports by extracting audio transcripts and on-screen text, retrieving relevant regulatory guidelines, and performing LLM-powered compliance analysis.

## Features

- **Multimodal Ingestion:** Automated YouTube video downloading and audio-video processing using yt-dlp and FFmpeg.
- **Content Extraction:** Speech transcription, optical character recognition (OCR), and metadata extraction through Azure Video Indexer.
- **AI Workflow Orchestration:** Stateful, multi-stage processing using LangGraph.
- **Regulatory Knowledge Base:** PDF ingestion, document chunking, vector embeddings, and similarity search.
- **Retrieval-Augmented Generation:** Context-aware compliance analysis using retrieved regulatory guidelines.
- **Structured Audit Reports:** Categorized violations, severity classifications, PASS/FAIL status, and audit summaries.
- **REST API:** FastAPI endpoints with Pydantic request and response models.
- **Observability:** LangSmith tracing and Azure Monitor OpenTelemetry integration.

## System Architecture

```mermaid
flowchart TD
    A[YouTube Video URL] --> B[FastAPI / CLI]
    B --> C[LangGraph StateGraph]

    subgraph Ingestion
        C --> D[Indexer Node]
        D --> E[yt-dlp + FFmpeg]
        E --> F[Azure Video Indexer]
        F --> G[Transcript + OCR + Metadata]
    end

    subgraph Knowledge Base
        H[Regulatory PDFs] --> I[PyPDFLoader]
        I --> J[Recursive Text Splitting]
        J --> K[Azure OpenAI Embeddings]
        K --> L[Azure AI Search]
    end

    subgraph Compliance Analysis
        G --> M[Auditor Node]
        M --> N[Similarity Search]
        L --> N
        N --> O[Retrieved Regulatory Context]
        O --> P[Azure OpenAI LLM]
        G --> P
        P --> Q[Structured Compliance Report]
    end

    C -.-> R[LangSmith]
    B -.-> S[Azure Application Insights]
```

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Backend API | FastAPI, Uvicorn |
| AI Orchestration | LangGraph |
| LLM Framework | LangChain |
| LLM | Azure OpenAI |
| Embedding Model | text-embedding-3-small |
| Vector Database | Azure AI Search |
| Video Intelligence | Azure Video Indexer |
| Video Processing | yt-dlp, FFmpeg, Deno |
| Document Processing | PyPDF, RecursiveCharacterTextSplitter |
| Authentication | Azure Identity |
| Data Validation | Pydantic |
| LLM Observability | LangSmith |
| Application Telemetry | Azure Monitor, OpenTelemetry |
| Package Management | uv |

## Project Structure

```text
ComplianceQAPipeline/
├── backend/
│   ├── data/
│   │   ├── youtube-ad-specs.pdf
│   │   └── 1001a-influencer-guide-508_1.pdf
│   ├── scripts/
│   │   └── index_documents.py
│   ├── src/
│   │   ├── api/
│   │   │   ├── server.py
│   │   │   └── telemetry.py
│   │   ├── graph/
│   │   │   ├── nodes.py
│   │   │   ├── state.py
│   │   │   └── workflow.py
│   │   └── services/
│   │       └── video_indexer.py
│   └── tests/
├── src/
│   └── complianceqapipeline/
├── main.py
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
└── README.md
```

## Workflow

### 1. Regulatory Knowledge Base

The document indexing pipeline processes PDF documents containing advertising specifications and influencer guidelines.

- Loads documents using `PyPDFLoader`.
- Splits documents into 1,000-character chunks with a 200-character overlap.
- Preserves source filenames in document metadata.
- Generates vector embeddings using Azure OpenAI.
- Uploads document embeddings to Azure AI Search.

Additional regulatory documents can be added to `backend/data/`.

### 2. Multimodal Video Ingestion

The indexer node:

- Accepts a YouTube video URL.
- Downloads and merges video and audio streams.
- Authenticates with Azure using InteractiveBrowserCredential.
- Exchanges an Azure Resource Manager token for a Video Indexer account token.
- Uploads the video to Azure Video Indexer.
- Polls the indexing service at 30-second intervals.
- Extracts transcripts, on-screen text, and video metadata.
- Removes the temporary local video after successful upload.

### 3. Retrieval-Augmented Compliance Analysis

The auditor node combines the extracted transcript and OCR content into a retrieval query.

Azure AI Search retrieves the three most relevant document chunks from the regulatory knowledge base.

The retrieved context, transcript, OCR text, and video metadata are passed to Azure OpenAI for compliance analysis.

The model generates a JSON response containing:

- Compliance violation categories
- Severity classifications
- Violation descriptions
- Overall compliance status
- Final audit summary

### 4. Stateful Workflow Orchestration

LangGraph coordinates the processing stages through a typed shared state.

```mermaid
flowchart LR
    A[START] --> B[Indexer Node]
    B --> C[Auditor Node]
    C --> D[END]
```

The shared state maintains video identifiers, extracted content, metadata, compliance findings, final reports, and execution errors.

## Getting Started

### Prerequisites

- Python 3.13 or later
- uv package manager
- FFmpeg
- Deno
- Azure subscription
- Azure OpenAI resource
- Azure Video Indexer account
- Azure AI Search resource

LangSmith and Azure Application Insights are optional observability services.

### Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/YOUR_USERNAME/ComplianceQAPipeline.git
cd ComplianceQAPipeline
uv sync
```

Install system dependencies on macOS:

```bash
brew install ffmpeg deno
```

### Environment Variables

Create a `.env` file in the project root:

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=
AZURE_OPENAI_API_KEY=
AZURE_OPENAI_API_VERSION=2024-10-21
AZURE_OPENAI_CHAT_DEPLOYMENT=
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-small

# Azure AI Search
AZURE_SEARCH_ENDPOINT=
AZURE_SEARCH_API_KEY=
AZURE_SEARCH_INDEX_NAME=compliance-rules

# Azure Video Indexer
AZURE_VI_ACCOUNT_ID=
AZURE_VI_LOCATION=
AZURE_VI_NAME=
AZURE_SUBSCRIPTION_ID=
AZURE_RESOURCE_GROUP=
AZURE_TENANT_ID=

# LangSmith
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://aws.api.smith.langchain.com
LANGSMITH_API_KEY=
LANGSMITH_PROJECT=video-compliance-local

# Azure Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING=
```

Adjust deployment names, API versions, and regional endpoints to match your Azure and LangSmith resources.

The Video Indexer integration uses interactive browser authentication and requires access to the configured Azure account.

Never commit credentials to version control.

### Index Regulatory Documents

Populate the regulatory knowledge base before running compliance audits:

```bash
uv run python backend/scripts/index_documents.py
```

This generates embeddings and uploads the document chunks to Azure AI Search.

### Run the CLI

```bash
uv run python main.py
```

The CLI executes the complete compliance workflow against the sample YouTube video configured in `main.py` and prints the audit report to the terminal.

### Start the API Server

```bash
uv run uvicorn backend.src.api.server:app --reload
```

Interactive API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Reference

### POST /audit

Executes the video compliance workflow for a supplied YouTube URL.

**Request**

```json
{
  "video_url": "https://www.youtube.com/watch?v=dT7S75eYhcQ"
}
```

**Example request using cURL**

```bash
curl -X POST "http://127.0.0.1:8000/audit" \
  -H "Content-Type: application/json" \
  -d '{"video_url":"https://www.youtube.com/watch?v=dT7S75eYhcQ"}'
```

**Illustrative response**

```json
{
  "session_id": "example-session-uuid",
  "video_id": "vid_example",
  "status": "FAIL",
  "final_report": "Potential compliance issues require further review.",
  "compliance_results": [
    {
      "category": "Claim Validation",
      "severity": "CRITICAL",
      "description": "An advertising claim may require additional substantiation."
    }
  ]
}
```

Each audit generates a unique session identifier and video identifier.

### GET /health

Returns the API service health status.

```bash
curl http://127.0.0.1:8000/health
```

**Response**

```json
{
  "status": "healthy",
  "service": "Video Compliance AI"
}
```

## Observability

### LangSmith

Provides LLM and workflow observability, supporting:

- LangGraph execution tracing
- Individual node inspection
- LLM input and output inspection
- Token usage and latency monitoring
- Workflow debugging

### Azure Application Insights

The FastAPI server initializes Azure Monitor through OpenTelemetry when an Application Insights connection string is configured.

The telemetry integration is intended to support application performance monitoring, request tracing, and operational diagnostics.

## Engineering Highlights

- End-to-end multimodal AI orchestration
- Retrieval-augmented LLM reasoning
- Typed workflow state management
- Vector-based regulatory document retrieval
- Cloud-native AI service integration
- REST API development and schema validation
- Structured LLM response parsing
- AI observability and application telemetry
- Modular service-oriented architecture

## Current Limitations

- Video ingestion currently supports YouTube URLs.
- Video analysis uses extracted transcripts and OCR rather than direct visual-frame reasoning.
- Video processing runs synchronously within the audit request.
- Azure Video Indexer authentication requires interactive browser login.
- Regulatory findings depend on the completeness and relevance of the indexed documents.
- AI-generated findings require independent human verification.

## Roadmap

- [ ] Asynchronous background audit processing
- [ ] Concurrent video processing
- [ ] Timestamp-level compliance findings
- [ ] Regulatory source citations in audit responses
- [ ] Retrieval quality evaluation
- [ ] Structured LLM output validation
- [ ] Human-in-the-loop compliance review
- [ ] Automated unit and integration testing
- [ ] Persistent audit history
- [ ] Interactive frontend dashboard
- [ ] Docker containerization
- [ ] CI/CD and cloud deployment

## Disclaimer

This project is intended for automated compliance screening and decision support. Generated reports identify potential compliance concerns and do not constitute definitive regulatory judgments or legal advice.
