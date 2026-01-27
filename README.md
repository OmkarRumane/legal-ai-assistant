# AI Legal Assistant - Comprehensive Documentation

A sophisticated **AI-powered legal contract analysis and compliance assistant** that leverages advanced language models and vector embeddings to analyze legal documents for risks, obligations, and compliance issues.

## Table of Contents

1. [Project Overview](#project-overview)
2. [Key Features](#key-features)
3. [Technology Stack](#technology-stack)
4. [Project Architecture](#project-architecture)
5. [Directory Structure & File Documentation](#directory-structure--file-documentation)
6. [Installation & Setup](#installation--setup)
7. [API Endpoints](#api-endpoints)
8. [Usage Examples](#usage-examples)
9. [Development](#development)

---

## Project Overview

The **AI Legal Assistant** is a full-stack application designed to help legal professionals and organizations quickly analyze contracts and compliance documents. It provides three types of analysis:

- **Risk Analysis**: Identifies high-risk clauses, ambiguous language, liability exposure, and termination risks
- **Obligation Analysis**: Extracts party obligations, deadlines, penalties, and compliance requirements
- **Compliance Analysis**: Evaluates regulatory obligations, compliance risks, and identifies missing mandatory clauses

The system combines:
- FastAPI backend for RESTful API endpoints
- Streamlit frontend for interactive UI
- Groq LLM (Qwen 3-32B) for AI analysis
- FAISS vector database for document retrieval
- HuggingFace embeddings for semantic search

---

## Key Features

✅ **Multi-Format Document Support**: PDF, DOCX, XLSX file upload and processing  
✅ **Semantic Search**: Vector-based document retrieval using FAISS  
✅ **AI-Powered Analysis**: Three specialized agents for risk, obligations, and compliance  
✅ **Smart Document Chunking**: Legal-aware text splitting with overlap preservation  
✅ **Report Generation**: Executive summaries and detailed compliance reports  
✅ **RESTful API**: FastAPI with interactive Swagger documentation  
✅ **Web Interface**: Streamlit UI for easy document upload and analysis  
✅ **Metadata Tracking**: Automatic document metadata extraction and storage  

---

## Technology Stack

### Backend Framework
- **FastAPI**: Modern Python web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI applications
- **Pydantic**: Data validation and settings management

### AI & LLM
- **Groq API**: High-performance LLM inference (Qwen 3-32B model)
- **LangChain**: Framework for building LLM applications
- **LangChain Community**: Community integrations and tools
- **Sentence Transformers**: Pre-trained embedding models

### Document Processing
- **PyPDF**: PDF text extraction and page counting
- **python-docx**: DOCX document parsing
- **openpyxl**: Excel workbook processing
- **Unstructured**: Document preprocessing library

### Vector Database & Search
- **FAISS**: Facebook AI Similarity Search for vector similarity
- **LangChain Community Vectorstores**: Integration with FAISS

### Frontend
- **Streamlit**: Interactive web application framework
- **Requests**: HTTP client for API calls

### Utilities & Tools
- **python-dotenv**: Environment variable management
- **loguru**: Advanced logging with structured formatting
- **Rich**: Beautiful terminal output
- **python-multipart**: File upload support

### Development Tools
- **pytest**: Testing framework
- **mypy**: Static type checker for Python
- **black**: Code formatter
- **ruff**: Python linter

---

## Project Architecture

### High-Level Architecture Flow

```
User Interface (Streamlit)
    ↓
FastAPI Backend
    ├── Document Upload Service
    ├── Embedding Service (HuggingFace)
    ├── Analysis Service (3 Agents)
    └── Report Generation Service
    ↓
Vector Database (FAISS)
    ↓
External LLM (Groq - Qwen 3-32B)
```

### Core Components

1. **Frontend Layer**: Streamlit app for user interactions
2. **API Layer**: FastAPI routes and routers
3. **Service Layer**: Business logic (document, embedding, analysis, report services)
4. **AI Layer**: LLM agents and prompt templates
5. **Data Layer**: Vector store and metadata storage
6. **Utility Layer**: File handling, text processing, logging

---

## Directory Structure & File Documentation

### Root Level Files

#### [main.py](main.py)
- **Purpose**: Entry point for the project
- **Functionality**: Simple demo function
- **Dependencies**: None
- **Key Code**: `main()` function prints welcome message

#### [pyproject.toml](pyproject.toml)
- **Purpose**: Project configuration and dependency management
- **Contains**: 
  - Project metadata (name: "ai-legal-assistant", version: "0.1.0")
  - Core dependencies (FastAPI, LangChain, FAISS, Streamlit, etc.)
  - Development dependencies (pytest, mypy, black, ruff)
  - Python requirement: >=3.10

---

### Apps Directory: `/apps`

#### **API Application: `/apps/api`**

##### Main Entry Point: [main.py](apps/api/main.py)
- **Purpose**: FastAPI application factory and entry point
- **Key Components**:
  - `create_app()`: Creates and configures FastAPI instance
  - Startup/shutdown event handlers
  - Includes all API routers with `/api/v1` prefix
  - Runs on `0.0.0.0:8000` when executed directly
- **Dependencies**: 
  - FastAPI, Uvicorn
  - Config and logging modules
  - Router configuration
- **API Documentation**: Available at `/docs` (Swagger UI) and `/redoc` (ReDoc)

---

### Core Module: `/apps/api/core`

#### [config.py](apps/api/core/config.py)
- **Purpose**: Application configuration management
- **Key Features**:
  - Settings class using Pydantic V2
  - Configuration items:
    - `app_name`: "AI Legal Assistant"
    - `app_env`: Environment (development/production)
    - `log_level`: Logging level (INFO by default)
    - `api_v1_prefix`: "/api/v1"
    - `openai_api_key`: Optional OpenAI key
    - `groq_api_key`: Groq API key for LLM
  - Loads configuration from `.env` file using `SettingsConfigDict`
  - Extra environment variables are ignored
- **Dependencies**: pydantic-settings, python-dotenv

#### [logging.py](apps/api/core/logging.py)
- **Purpose**: Centralized logging configuration
- **Key Functions**:
  - `setup_logging(log_level)`: Initializes loguru logger
- **Features**:
  - Colored console output with timestamps
  - Shows level, module name, function name, and message
  - Uses loguru for advanced formatting
- **Dependencies**: loguru, logging

#### [security.py](apps/api/core/security.py)
- **Purpose**: Security utilities (placeholder for future authentication)
- **Status**: File exists but content to be implemented

---

### Models: `/apps/api/models`

#### [document.py](apps/api/models/document.py)
- **Purpose**: Pydantic model for document metadata
- **Fields**:
  - `document_id`: str - Unique identifier
  - `filename`: str - Original filename
  - `file_type`: str - File extension (pdf/docx/xlsx)
  - `uploaded_at`: datetime - Upload timestamp
  - `size_kb`: float - Document size in kilobytes
  - `page_count`: Optional[int] - Number of pages (for PDFs)
- **Usage**: Tracks uploaded document information
- **Dependencies**: Pydantic, datetime

#### [query.py](apps/api/models/query.py)
- **Purpose**: Query model for analysis requests
- **Status**: File exists but empty (reserved for future expansion)

#### [report.py](apps/api/models/report.py)
- **Purpose**: Pydantic model for generated legal reports
- **Fields**:
  - `report_id`: str - Unique report identifier (UUID)
  - `generated_at`: datetime - Report generation timestamp
  - `query`: str - Original analysis query
  - `risks`: Any - Risk analysis results
  - `obligations`: Any - Obligation extraction results
  - `compliance`: Any - Compliance analysis results
  - `executive_summary`: str - AI-generated summary
- **Usage**: Structured report output from analysis
- **Dependencies**: Pydantic, datetime, uuid

---

### AI Module: `/apps/api/ai`

#### Agents: `/apps/api/ai/agents`

##### [base_agent.py](apps/api/ai/agents/base_agent.py)
- **Purpose**: Base class for all legal analysis agents
- **Key Class**: `BaseLegalAgent`
- **Initialization**:
  - Initializes Groq LLM with Qwen 3-32B model
  - Sets temperature to 0 (deterministic output)
  - Enables reasoning format parsing
  - Creates VectorRetriever instance
- **Key Methods**:
  - `retrieve_context(query, k=5)`: Retrieves k relevant documents from vector store
  - Returns concatenated document chunks separated by newlines
- **Dependencies**: LangChain (Groq, OpenAI), VectorRetriever
- **LLM Configuration**:
  - Model: `qwen/qwen3-32b`
  - Temperature: 0
  - Max retries: 2
  - API Key from settings

##### [compliance_agent.py](apps/api/ai/agents/compliance_agent.py)
- **Purpose**: Analyzes compliance and regulatory requirements
- **Inherits From**: BaseLegalAgent
- **Key Method**: `analyze(query: str)`
  - Retrieves relevant context from vector store
  - Applies COMPLIANCE_PROMPT template
  - Returns LLM analysis result
- **Analysis Focus**:
  - Regulatory obligations
  - Compliance risks
  - Missing mandatory clauses
- **Dependencies**: BaseLegalAgent, compliance_prompts

##### [risk_agent.py](apps/api/ai/agents/risk_agent.py)
- **Purpose**: Identifies legal risks and liability exposure
- **Inherits From**: BaseLegalAgent
- **Key Method**: `analyze(query: str)`
  - Retrieves relevant context from vector store
  - Applies RISK_PROMPT template
  - Returns risk analysis in JSON format
- **Analysis Focus**:
  - High-risk clauses
  - Ambiguous language
  - Liability exposure
  - Termination risks
- **Dependencies**: BaseLegalAgent, risk_prompts

##### [obligation_agent.py](apps/api/ai/agents/obligation_agent.py)
- **Purpose**: Extracts contractual obligations and deadlines
- **Inherits From**: BaseLegalAgent
- **Key Method**: `analyze(query: str)`
  - Retrieves relevant context from vector store
  - Applies OBLIGATION_PROMPT template
  - Returns structured obligation data
- **Extraction Focus**:
  - Party obligations
  - Deadlines
  - Penalties for non-compliance
- **Dependencies**: BaseLegalAgent, obligation_prompts

---

#### Chunking: `/apps/api/ai/chunking`

##### [legal_chunker.py](apps/api/ai/chunking/legal_chunker.py)
- **Purpose**: Intelligently chunks legal documents for embeddings
- **Key Function**: `chunk_legal_text(text: str)`
- **Configuration**:
  - Chunk size: 1000 characters
  - Overlap: 200 characters (for context preservation)
  - Smart separators: Section, Clause, periods, newlines, spaces
- **Purpose of Overlap**: Maintains context at chunk boundaries
- **Dependencies**: LangChain text splitters

---

#### Embeddings: `/apps/api/ai/embeddings`

##### [embedding_factory.py](apps/api/ai/embeddings/embedding_factory.py)
- **Purpose**: Creates and manages embedding models
- **Key Function**: `get_embedding_model()`
- **Embedding Model**: HuggingFace's `sentence-transformers/all-MiniLM-L6-v2`
- **Features**:
  - Lightweight model (optimal for CPU usage)
  - 384-dimensional embeddings
  - Pre-trained for semantic search
  - Runs on CPU device
- **Rationale**: Groq doesn't provide embedding APIs, using open-source alternative
- **Dependencies**: LangChain HuggingFace, HuggingFace transformers

---

#### Loaders: `/apps/api/ai/loaders`

##### [pdf_loader.py](apps/api/ai/loaders/pdf_loader.py)
- **Purpose**: Extracts text from PDF files
- **Key Function**: `load_pdf_text(file_path: str) -> tuple[str, int]`
- **Returns**: (extracted_text, page_count)
- **Process**:
  - Uses PyPDF to read PDF file
  - Iterates through all pages
  - Extracts text from each page
  - Concatenates with newlines
  - Returns total page count
- **Dependencies**: PyPDF

##### [docx_loader.py](apps/api/ai/loaders/docx_loader.py)
- **Purpose**: Extracts text from DOCX files
- **Key Function**: `load_docx_text(file_path: str) -> str`
- **Returns**: Full document text
- **Process**:
  - Uses python-docx to load Word document
  - Extracts text from all paragraphs
  - Joins paragraphs with newlines
- **Dependencies**: python-docx

##### [excel_loader.py](apps/api/ai/loaders/excel_loader.py)
- **Purpose**: Extracts text from Excel files
- **Key Function**: `load_excel_text(file_path: str) -> str`
- **Returns**: Full spreadsheet text
- **Process**:
  - Uses openpyxl to load workbook
  - Iterates through all sheets and rows
  - Extracts cell values
  - Joins rows and sheets with newlines
  - Handles None/empty cells
- **Dependencies**: openpyxl

---

#### Prompts: `/apps/api/ai/prompts`

##### [compliance_prompts.py](apps/api/ai/prompts/compliance_prompts.py)
- **Purpose**: Template prompt for compliance analysis
- **Template**: `COMPLIANCE_PROMPT`
- **Agent Role**: Legal compliance expert
- **Analysis Instructions**:
  - Identify regulatory obligations
  - Find compliance risks
  - Detect missing mandatory clauses
- **Output Format**: JSON with fields: regulation, issue, severity, recommendation
- **Variable**: `{context}` - replaced with retrieved document chunks

##### [risk_prompts.py](apps/api/ai/prompts/risk_prompts.py)
- **Purpose**: Template prompt for risk analysis
- **Template**: `RISK_PROMPT`
- **Agent Role**: Senior legal risk analyst
- **Analysis Instructions**:
  - Identify high-risk clauses
  - Flag ambiguous language
  - Assess liability exposure
  - Detect termination risks
- **Output Format**: JSON with fields: clause_summary, risk_type, risk_level (Low/Medium/High), explanation
- **Variable**: `{context}` - replaced with retrieved document chunks

##### [obligation_prompts.py](apps/api/ai/prompts/obligation_prompts.py)
- **Purpose**: Template prompt for obligation extraction
- **Template**: `OBLIGATION_PROMPT`
- **Agent Role**: Contract obligations analyst
- **Extraction Instructions**:
  - Extract party obligations
  - Identify deadlines
  - Extract penalties for non-compliance
- **Output Format**: JSON with fields: obligated_party, obligation, deadline, penalty
- **Variable**: `{context}` - replaced with retrieved document chunks

---

#### Retrievers: `/apps/api/ai/retrievers`

##### [vector_retriever.py](apps/api/ai/retrievers/vector_retriever.py)
- **Purpose**: Retrieves relevant documents from vector store using semantic search
- **Key Class**: `VectorRetriever`
- **Key Method**: `retrieve(query: str, k: int = 5)`
- **Process**:
  - Converts query to embedding
  - Searches vector store for k similar documents
  - Returns documents with highest similarity scores
- **Use Case**: Context retrieval for LLM analysis
- **Dependencies**: VectorStore

---

### Database Module: `/apps/api/db`

#### [vector_store.py](apps/api/db/vector_store.py)
- **Purpose**: Manages FAISS vector database for document storage and retrieval
- **Key Class**: `VectorStore`
- **Storage Path**: `./data/vector_db`
- **Key Methods**:
  - `__init__()`: Loads existing FAISS index or initializes empty
  - `add_documents(documents: list[Document])`: Adds documents with embeddings
  - `similarity_search(query: str, k: int = 5)`: Returns k most similar documents
- **Persistence**: Automatically saves index after adding documents
- **Embedding Model**: HuggingFace embeddings via embedding_factory
- **Safety Feature**: Allows dangerous deserialization for loading existing indices
- **Dependencies**: FAISS, LangChain, embedding_factory

#### [metadata_store.py](apps/api/db/metadata_store.py)
- **Purpose**: Stores and retrieves document metadata
- **Status**: File exists (implementation details to be determined)

---

### Services Module: `/apps/api/services`

#### [document_service.py](apps/api/services/document_service.py)
- **Purpose**: Handles document upload and processing
- **Key Method**: `process_document(file: UploadFile)`
- **Process Flow**:
  1. Saves uploaded file to disk with UUID
  2. Detects file type from extension
  3. Routes to appropriate loader (PDF/DOCX/XLSX)
  4. Extracts text content
  5. Calculates file size in KB
  6. Creates DocumentMetadata object
  7. Returns metadata and text
- **Supported Formats**: PDF, DOCX, XLS, XLSX
- **Error Handling**: Raises ValueError for unsupported formats
- **Page Count**: Extracted only for PDFs
- **Dependencies**: file_utils, loaders, DocumentMetadata, EmbeddingService

#### [embedding_service.py](apps/api/services/embedding_service.py)
- **Purpose**: Manages document embedding and vector storage
- **Key Class**: `EmbeddingService`
- **Key Method**: `embed_document(document_id: str, text: str)`
- **Process**:
  1. Chunks text using legal_chunker
  2. Creates Document objects with metadata
  3. Stores documents in vector database
  4. Automatically saves vector store index
- **Integration**: Works with VectorStore for persistence
- **Dependencies**: VectorStore, legal_chunker, LangChain documents

#### [analysis_service.py](apps/api/services/analysis_service.py)
- **Purpose**: Orchestrates the three-agent analysis pipeline
- **Key Class**: `AnalysisService`
- **Initialization**: Creates instances of all three agents
  - RiskAgent
  - ObligationAgent
  - ComplianceAgent
- **Key Method**: `run_full_analysis(query: str)`
- **Returns**: Dictionary with three analysis results:
  ```python
  {
    "risks": str (LLM response),
    "obligations": str (LLM response),
    "compliance": str (LLM response)
  }
  ```
- **Dependencies**: All three agents

#### [report_service.py](apps/api/services/report_service.py)
- **Purpose**: Generates comprehensive legal analysis reports
- **Key Class**: `ReportService`
- **Initialization**: Creates AnalysisService and Groq LLM instances
- **Key Methods**:
  - `generate_executive_summary(analysis_result: dict)`: Creates concise summary
  - `generate_report(query: str)`: Full report generation
- **Report Generation Process**:
  1. Runs full analysis using AnalysisService
  2. Generates executive summary using LLM
  3. Creates LegalReport object with UUID and timestamp
  4. Returns structured report with all analysis components
- **LLM Configuration**: Same as BaseLegalAgent (Groq Qwen 3-32B)
- **Summary Focus**: Key risks, critical obligations, compliance gaps
- **Dependencies**: AnalysisService, LegalReport, Groq LLM

---

### Utilities Module: `/apps/api/utils`

#### [file_utils.py](apps/api/utils/file_utils.py)
- **Purpose**: File handling utilities for document uploads
- **Key Functions**:
  - `ensure_upload_dir()`: Creates upload directory if not exists
  - `save_uploaded_file(file: UploadFile)`: Saves uploaded file and generates ID
- **Upload Directory**: `data/uploads`
- **File Naming**: UUID-based with original extension
- **Returns**: (file_path, file_id) tuple
- **Dependencies**: os, uuid, FastAPI UploadFile

#### [text_utils.py](apps/api/utils/text_utils.py)
- **Purpose**: Text processing utilities
- **Status**: File exists but empty (reserved for future text operations)

---

### API Module: `/apps/api/api`

#### Router: [router.py](apps/api/api/v1/router.py)
- **Purpose**: Main API router that includes all sub-routers
- **Includes**:
  - Health check router
  - Documents router
  - Queries/Analysis router
  - Reports router
- **Prefix**: All routes use `/api/v1` prefix
- **Dependencies**: All route modules

---

#### Routes: `/apps/api/api/v1/routes`

##### [health.py](apps/api/api/v1/routes/health.py)
- **Purpose**: Health check endpoint
- **Endpoint**: GET `/api/v1/health`
- **Purpose**: Verifies API is running

##### [documents.py](apps/api/api/v1/routes/documents.py)
- **Purpose**: Document upload endpoints
- **Endpoint**: POST `/api/v1/documents/upload`
- **Request**: Multipart form data with file
- **Process**:
  1. Receives file upload
  2. Calls DocumentService.process_document()
  3. Returns success message with metadata
- **Error Handling**: Returns 400 status with error detail for unsupported formats
- **Response**:
  ```json
  {
    "message": "Document uploaded successfully",
    "metadata": {
      "document_id": "uuid",
      "filename": "...",
      "file_type": "pdf",
      "uploaded_at": "...",
      "size_kb": 123.45,
      "page_count": 10
    }
  }
  ```
- **Dependencies**: DocumentService, FastAPI

##### [queries.py](apps/api/api/v1/routes/queries.py)
- **Purpose**: Contract analysis endpoints
- **Endpoint**: POST `/api/v1/analysis/`
- **Request Model**: `AnalysisRequest` with `query: str` field
- **Process**:
  1. Creates AnalysisService instance
  2. Runs full_analysis with query
  3. Returns analysis results from all three agents
- **Response**:
  ```json
  {
    "risks": "...",
    "obligations": "...",
    "compliance": "..."
  }
  ```
- **Query Format**: Natural language questions about contracts
- **Dependencies**: AnalysisService, Pydantic, FastAPI

##### [reports.py](apps/api/api/v1/routes/reports.py)
- **Purpose**: Report generation endpoints
- **Endpoint**: POST `/api/v1/reports/generate`
- **Request Model**: `ReportRequest` with `query: str` field
- **Process**:
  1. Creates ReportService instance
  2. Generates comprehensive report
  3. Returns LegalReport object
- **Response Model**: `LegalReport` with:
  - report_id
  - generated_at
  - query
  - risks
  - obligations
  - compliance
  - executive_summary
- **Dependencies**: ReportService, LegalReport, Pydantic, FastAPI

---

### UI Module: `/apps/ui`

#### [app.py](apps/ui/app.py)
- **Purpose**: Main Streamlit application entry point
- **Page Configuration**:
  - Title: "AI Legal Assistant"
  - Layout: Wide
- **Header**: "⚖️ AI Legal Assistant"
- **Subtitle**: "Contract Risk, Obligations & Compliance Analysis"
- **Welcome Message**: Explains functionality
- **Navigation**: Uses Streamlit multi-page app structure
- **Dependencies**: Streamlit

#### Pages: `/apps/ui/pages`

##### [upload.py](apps/ui/pages/upload.py)
- **Purpose**: Document upload interface
- **API Connection**: Connects to `http://localhost:8000/api/v1`
- **Features**:
  - File uploader widget (PDF, DOCX, XLSX)
  - Upload button triggers API call
  - Loading spinner during upload
  - Success/error messaging
  - Displays file metadata on successful upload
- **API Endpoint**: POST `/documents/upload`
- **Error Display**: Shows API error responses
- **Dependencies**: Streamlit, requests

##### [analyze.py](apps/ui/pages/analyze.py)
- **Purpose**: Contract analysis interface
- **API Connection**: Connects to `http://localhost:8000/api/v1`
- **Features**:
  - Text input for legal questions
  - Run Analysis button
  - Loading spinner during analysis
  - Displays three analysis results in code blocks:
    - Risks (JSON)
    - Obligations (JSON)
    - Compliance (JSON)
- **API Endpoint**: POST `/analysis`
- **Input Validation**: Warns if query is empty
- **Error Display**: Shows API error responses
- **Code Formatting**: JSON output highlighted in code blocks
- **Dependencies**: Streamlit, requests

##### [reports.py](apps/ui/pages/reports.py)
- **Purpose**: Report generation and display
- **Status**: File exists (implementation to be completed)
- **Expected Features**: Generate and download compliance reports

#### Components: `/apps/ui/components`

##### [documents_viewer.py](apps/ui/components/documents_viewer.py)
- **Purpose**: Document viewing component
- **Status**: File exists (implementation to be completed)

##### [sidebar.py](apps/ui/components/sidebar.py)
- **Purpose**: Sidebar navigation component
- **Status**: File exists (implementation to be completed)

---

### Data Directories: `/data`

#### `uploads/`
- **Purpose**: Stores uploaded document files
- **Format**: UUID.extension
- **Lifecycle**: Persistent storage of user-uploaded files

#### `processed/`
- **Purpose**: Stores processed document data
- **Status**: Prepared for future use

#### `vector_db/`
- **Contents**: `index.faiss` - FAISS vector index file
- **Purpose**: Persistent vector embeddings for semantic search
- **Auto-Created**: On first document embedding

---

### Scripts: `/scripts`

#### [init_vector_store.py](scripts/init_vector_store.py)
- **Purpose**: Initialize or reset the vector store
- **Status**: Utility script for development/deployment

---

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip or uv package manager
- Groq API key (for LLM access)
- Optional: OpenAI API key (for future integrations)

### Step 1: Clone and Setup Environment

```bash
cd ai-legal-assistant

# Create and activate virtual environment
python -m venv .venv
source .venv/Scripts/activate  # On Windows

# Or use uv
uv venv
source .venv/bin/activate
```

### Step 2: Install Dependencies

```bash
# Using pip
pip install -e .

# Or using uv
uv sync
```

### Step 3: Configure Environment Variables

Create `.env` file in project root:

```env
GROQ_API_KEY=your_groq_api_key_here
OPENAI_API_KEY=your_openai_key_here  # Optional
APP_ENV=development
LOG_LEVEL=INFO
```

### Step 4: Initialize Vector Store

```bash
python scripts/init_vector_store.py
```

---

## API Endpoints

### Base URL
```
http://localhost:8000/api/v1
```

### Health Check
```
GET /health
Response: Health status
```

### Document Upload
```
POST /documents/upload
Content-Type: multipart/form-data
Body: file (PDF, DOCX, or XLSX)

Response:
{
  "message": "Document uploaded successfully",
  "metadata": {
    "document_id": "uuid",
    "filename": "contract.pdf",
    "file_type": "pdf",
    "uploaded_at": "2025-01-27T...",
    "size_kb": 245.67,
    "page_count": 15
  }
}
```

### Contract Analysis
```
POST /analysis/
Content-Type: application/json
Body: {
  "query": "Identify all risk clauses and termination penalties"
}

Response:
{
  "risks": "...",
  "obligations": "...",
  "compliance": "..."
}
```

### Generate Report
```
POST /reports/generate
Content-Type: application/json
Body: {
  "query": "Comprehensive legal analysis"
}

Response:
{
  "report_id": "uuid",
  "generated_at": "2025-01-27T...",
  "query": "...",
  "risks": "...",
  "obligations": "...",
  "compliance": "...",
  "executive_summary": "..."
}
```

---

## Usage Examples

### Running the Backend API

```bash
cd apps/api
python main.py
# API runs at http://localhost:8000
# Swagger UI at http://localhost:8000/docs
```

### Running the Streamlit Frontend

```bash
streamlit run apps/ui/app.py
# UI runs at http://localhost:8501
```

### Example Analysis Workflow

1. **Upload Document**
   - Navigate to Upload page
   - Select PDF/DOCX/XLSX contract file
   - Click "Upload Document"
   - Receive document metadata and ID

2. **Run Analysis**
   - Navigate to Analysis page
   - Enter query: "What are the main risks in this contract?"
   - Click "Run Analysis"
   - View risk, obligation, and compliance results

3. **Generate Report**
   - Use Report page (when implemented)
   - Get comprehensive analysis report
   - Download as needed

### API Call Example (Python)

```python
import requests

API_URL = "http://localhost:8000/api/v1"

# Upload document
with open("contract.pdf", "rb") as f:
    response = requests.post(
        f"{API_URL}/documents/upload",
        files={"file": f}
    )
print(response.json())

# Analyze contract
response = requests.post(
    f"{API_URL}/analysis/",
    json={"query": "Identify all liability clauses"}
)
print(response.json())

# Generate report
response = requests.post(
    f"{API_URL}/reports/generate",
    json={"query": "Full legal analysis"}
)
print(response.json())
```

---

## Development

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
# Format code
black apps/

# Lint
ruff check apps/

# Type checking
mypy apps/
```

### Project Dependencies Summary

| Category | Libraries |
|----------|-----------|
| **Web Framework** | FastAPI, Uvicorn, Pydantic |
| **LLM & AI** | Groq, LangChain, Sentence Transformers |
| **Document Processing** | PyPDF, python-docx, openpyxl, Unstructured |
| **Vector Database** | FAISS, LangChain Community |
| **Frontend** | Streamlit, Requests |
| **Utilities** | python-dotenv, loguru, Rich |
| **Development** | pytest, mypy, black, ruff |

---

## Project Statistics

- **Total Python Files**: 35+
- **Core Modules**: 8
- **API Endpoints**: 4+
- **AI Agents**: 3 (Risk, Obligation, Compliance)
- **Supported File Formats**: 3 (PDF, DOCX, XLSX)
- **Vector Database**: FAISS
- **Primary LLM**: Groq (Qwen 3-32B)
- **Embedding Model**: HuggingFace (all-MiniLM-L6-v2)

---

## Key Features Explained

### Document Processing Pipeline
1. User uploads document (PDF/DOCX/XLSX)
2. System extracts text based on file type
3. Document metadata is captured
4. Text is chunked intelligently for legal content
5. Embeddings generated and stored in FAISS

### Analysis Pipeline
1. User provides legal question via query
2. Similar documents retrieved from vector DB
3. Three specialized agents analyze context:
   - **Risk Agent**: Identifies legal risks
   - **Obligation Agent**: Extracts obligations
   - **Compliance Agent**: Checks compliance
4. LLM (Groq Qwen 3-32B) processes analysis
5. Results returned in JSON format

### Report Generation
1. Full analysis runs across all three agents
2. LLM generates executive summary
3. Comprehensive report created with UUID
4. Report includes timestamp and all analysis components

---

## Future Enhancements

- [ ] User authentication and document access control
- [ ] Database backend for metadata persistence
- [ ] Advanced filtering and custom analysis templates
- [ ] Batch document processing
- [ ] Report caching and history
- [ ] WebSocket support for real-time analysis
- [ ] Multi-language support
- [ ] Custom fine-tuned models
- [ ] Audit logging and compliance tracking

---

## License

This project is proprietary software. All rights reserved.

---

## Support

For issues, questions, or feature requests, please contact the development team.

**Project Version**: 0.1.0  
**Last Updated**: January 27, 2025  
**Python Requirement**: >=3.10
