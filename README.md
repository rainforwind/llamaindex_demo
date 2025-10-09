# llamaindex_demo

This is a demo project showcasing how to use LlamaIndex components as independent services without relying on third-party API services.

## Overview

This project demonstrates how to implement a service-oriented architecture using LlamaIndex components. All services use local models and do not depend on external APIs like OpenAI, making the system self-contained and deployable in environments without internet access.

## Services Implemented

1. **Data Reader Service** - Reads data from various sources (files, directories)
2. **Document Parser Service** - Parses documents into nodes with configurable chunking
3. **Information Extraction Service** - Extracts keywords, entities, and summaries from text
4. **Retrieval Service** - Performs semantic search using local embedding models
5. **Service Manager** - Coordinates the execution of services in pipelines

## Architecture

The system follows a modular architecture where each LlamaIndex component is wrapped in a service class. Services can be used independently or orchestrated through the ServiceManager to create processing pipelines.

## Dependencies

- Python 3.9+
- LlamaIndex
- FastEmbed for local embeddings
- Sentence Transformers
- Flask for web interface
- ReportLab for PDF generation (testing)
- PyPDF for PDF parsing

## Installation

```bash
# Clone the repository
git clone https://github.com/rainforwind/llamaindex_demo.git
cd llamaindex_demo

# Install dependencies using uv
uv sync
```

## Usage

### Command Line Demo

Run the command-line demo application:

```bash
uv run python main.py
```

### Web Interface

Run the web application with browser-based UI:

```bash
uv run python run_webapp.py
```

Then open your browser and navigate to http://localhost:5000

The web interface provides three main functions:
1. **File Upload**: Upload a document file (txt, pdf, etc.) for processing
2. **Text Processing**: Enter text directly for processing
3. **Document Query**: Search through previously processed documents

### HTTP API

The application also provides HTTP API endpoints for integration with other systems. See [API Documentation](docs/api.md) for details.

Endpoints:
- `POST /api/reader` - Read data from sources
- `POST /api/parser` - Parse documents into nodes
- `POST /api/extractor` - Extract information from nodes
- `POST /api/store` - Store nodes in the retrieval system
- `POST /api/retrieve` - Retrieve nodes based on a query
- `POST /api/upload` - Upload and process files
- `POST /api/process` - Process text content
- `POST /api/process_web` - Process web URLs
- `POST /api/query` - Query the knowledge base

### API Examples

To see example input/output formats for each API endpoint:

```bash
uv run python llamaindex_demo/tests/test_api_examples.py
```

### PDF Support

This project has full PDF support through the `llama-index-readers-file` and `pypdf` packages. You can:
- Upload PDF files through the web interface
- Process PDF files with the data reader service
- Extract text and metadata from PDF documents
- Perform semantic search on PDF content

### Model Caching

To avoid re-downloading models on each startup:
- Models are cached in `~/.cache/llamaindex_demo/models`
- The first run will download models, subsequent runs will use the cached versions
- You can manually manage this directory to control model caching
- Once models are cached, the application can run without internet connectivity

### Running Tests

```bash
# Run unit tests
uv run pytest llamaindex_demo/tests/ -v

# Run specific test file
uv run pytest llamaindex_demo/tests/test_api_endpoints.py -v

# View API input/output examples
uv run python llamaindex_demo/tests/test_api_examples.py

# Test PDF support specifically
uv run python test_pdf_support.py
```

## Key Features

- **No External API Dependencies**: All models run locally
- **Modular Design**: Each component is a separate service
- **Pipeline Support**: Services can be chained together
- **Web Interface**: Browser-based UI for easy testing
- **HTTP API**: RESTful API for system integration
- **API Examples**: Clear examples of API input/output formats
- **PDF Support**: Full support for PDF document processing
- **Model Caching**: Models are cached to avoid re-downloading
- **Offline Operation**: Once models are cached, no internet connectivity is required
- **Extensible**: Easy to add new services or modify existing ones
- **Test Coverage**: Comprehensive test suite for all services

## Project Structure

```
llamaindex_demo/
├── main.py                 # Command-line demo application
├── run_webapp.py           # Web application runner
├── test_pdf_support.py     # PDF support testing script
├── llamaindex_demo/        # Main package
│   ├── services/           # Service implementations
│   ├── tests/              # Unit tests
│   ├── templates/          # Web UI templates
│   └── utils/              # Utility functions
├── docs/                   # Documentation
└── pyproject.toml          # Project configuration
```