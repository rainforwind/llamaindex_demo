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
# If you're in a region that requires proxy to access HuggingFace:
export https_proxy=http://127.0.0.1:7897 http_proxy=http://127.0.0.1:7897 all_proxy=socks5://127.0.0.1:7897
uv run python run_webapp.py
```

Then open your browser and navigate to http://localhost:5000

The web interface provides three main functions:
1. **File Upload**: Upload a document file (txt, pdf, etc.) for processing
2. **Text Processing**: Enter text directly for processing
3. **Document Query**: Search through previously processed documents

### Running Tests

```bash
uv run pytest llamaindex_demo/tests/ -v
```

## Key Features

- **No External API Dependencies**: All models run locally
- **Modular Design**: Each component is a separate service
- **Pipeline Support**: Services can be chained together
- **Web Interface**: Browser-based UI for easy testing
- **Extensible**: Easy to add new services or modify existing ones
- **Test Coverage**: Comprehensive test suite for all services

## Project Structure

```
llamaindex_demo/
├── main.py                 # Command-line demo application
├── run_webapp.py           # Web application runner
├── llamaindex_demo/        # Main package
│   ├── services/           # Service implementations
│   ├── tests/              # Unit tests
│   ├── templates/          # Web UI templates
│   └── utils/              # Utility functions
├── docs/                   # Documentation
└── pyproject.toml          # Project configuration
```