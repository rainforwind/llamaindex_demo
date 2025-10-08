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

## Installation

```bash
# Clone the repository
git clone https://github.com/rainforwind/llamaindex_demo.git
cd llamaindex_demo

# Install dependencies using uv
uv sync
```

## Usage

Run the demo application:

```bash
uv run python main.py
```

Run tests:

```bash
uv run pytest llamaindex_demo/tests/ -v
```

## Key Features

- **No External API Dependencies**: All models run locally
- **Modular Design**: Each component is a separate service
- **Pipeline Support**: Services can be chained together
- **Extensible**: Easy to add new services or modify existing ones
- **Test Coverage**: Comprehensive test suite for all services

## Project Structure

```
llamaindex_demo/
├── main.py                 # Demo application
├── llamaindex_demo/        # Main package
│   ├── services/           # Service implementations
│   ├── tests/              # Unit tests
│   └── utils/              # Utility functions
├── docs/                   # Documentation
└── pyproject.toml          # Project configuration
```