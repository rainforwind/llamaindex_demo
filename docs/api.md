# LlamaIndex Demo API Documentation

This document describes the HTTP API endpoints for the LlamaIndex Demo application. These APIs allow external systems to interact with the knowledge base for importing, storing, and retrieving information.

## Base URL

All API endpoints are relative to the base URL of the application. For example, if the application is running on `http://localhost:5000`, then the endpoints would be accessed at `http://localhost:5000/api/endpoint`.

## Authentication

No authentication is required for these APIs. In a production environment, you should add appropriate authentication and authorization mechanisms.

## Error Handling

All APIs follow standard HTTP status codes:
- 200: Success
- 400: Bad Request (missing or invalid parameters)
- 500: Internal Server Error

Error responses follow this format:
```json
{
  "error": "Error message describing what went wrong"
}
```

## Atomic Service APIs

These APIs provide access to individual LlamaIndex components, allowing fine-grained control over the processing pipeline.

### 1. Data Reader Service

Read data from various sources (files, web URLs, directories).

**Endpoint:** `POST /api/reader`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "source_type": "file",  // Required. Enum: "file", "web", or "directory"
  "source_path": "/path/to/file",  // Required if source_type is "file". Path to the file to read.
  "url": "https://example.com",    // Required if source_type is "web". URL to read content from.
  "directory_path": "/path/to/dir" // Required if source_type is "directory". Path to the directory to read.
}
```

**Response:**
```json
{
  "documents": [          // Array of serialized documents
    {
      "text": "string",   // Document content text
      "metadata": {       // Document metadata
        "file_path": "string",  // Path to the file (if file source)
        "url": "string",        // URL source (if web source)
        "directory_path": "string" // Directory path (if directory source)
      }
    }
  ],
  "count": 1              // Number of documents read (integer)
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/reader \
  -H 'Content-Type: application/json' \
  -d '{
    "source_type": "web",
    "url": "https://example.com"
  }'
```

### 2. Document Parser Service

Parse documents into nodes with configurable chunking.

**Endpoint:** `POST /api/parser`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "documents": [          // Required. Array of serialized documents
    {
      "text": "string",   // Document content text
      "metadata": {       // Document metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "chunk_size": 512,      // Optional. Integer. Default: 512. Size of each text chunk.
  "chunk_overlap": 50,    // Optional. Integer. Default: 50. Overlap between chunks.
  "parser_type": "sentence" // Optional. Enum: "sentence" or other supported types. Default: "sentence"
}
```

**Response:**
```json
{
  "nodes": [              // Array of serialized nodes
    {
      "id_": "string",    // Unique node identifier
      "text": "string",   // Node content text
      "metadata": {       // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "count": 5              // Number of nodes created (integer)
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/parser \
  -H 'Content-Type: application/json' \
  -d '{
    "documents": [{
      "text": "Document content here",
      "metadata": {
        "url": "https://example.com"
      }
    }],
    "chunk_size": 512,
    "chunk_overlap": 50
  }'
```

### 3. Information Extraction Service

Extract structured information (keywords, entities, summaries) from nodes.

**Endpoint:** `POST /api/extractor`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "nodes": [              // Required. Array of serialized nodes
    {
      "id_": "string",    // Unique node identifier
      "text": "string",   // Node content text
      "metadata": {       // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "extraction_types": [   // Optional. Array of strings. Default: ["keywords", "entities", "summary"]
    "keywords",           // Include keyword extraction
    "entities",           // Include entity extraction
    "summary"             // Include summary generation
  ]
}
```

**Response:**
```json
{
  "keywords": [           // Array of strings. Extracted keywords
    "string"
  ],
  "entities": {           // Extracted entities
    "email": [            // Array of strings. Extracted email addresses
      "string"
    ],
    "url": [              // Array of strings. Extracted URLs
      "string"
    ]
  },
  "summary": "string"     // Generated summary text
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/extractor \
  -H 'Content-Type: application/json' \
  -d '{
    "nodes": [{
      "id_": "node-1",
      "text": "Node content here",
      "metadata": {}
    }],
    "extraction_types": ["keywords", "entities", "summary"]
  }'
```

### 4. Storage Service

Store nodes in the retrieval system for later querying.

**Endpoint:** `POST /api/store`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "nodes": [              // Required. Array of serialized nodes
    {
      "id_": "string",    // Unique node identifier
      "text": "string",   // Node content text
      "metadata": {       // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "embedding_service": "offline",  // Optional. Enum: "offline" or "alibaba". Default: "offline"
  "alibaba_api_key": "your-api-key"  // Required if embedding_service is "alibaba"
}
```

**Response:**
```json
{
  "message": "string"     // Success message
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/store \
  -H 'Content-Type: application/json' \
  -d '{
    "nodes": [{
      "id_": "node-1",
      "text": "Node content here",
      "metadata": {}
    }],
    "embedding_service": "offline"
  }'
```

### 5. Retrieval Service

Retrieve relevant nodes based on a query.

**Endpoint:** `POST /api/retrieve`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "query": "Your search query",  // Required. String. Search query text
  "top_k": 5,                    // Optional. Integer. Default: 5. Number of results to return
  "embedding_service": "offline",  // Optional. Enum: "offline" or "alibaba". Default: "offline"
  "alibaba_api_key": "your-api-key"  // Required if embedding_service is "alibaba"
}
```

**Response:**
```json
{
  "results": [            // Array of result objects
    {
      "node_id": "string",  // Node identifier
      "score": 0.8765,      // Float. Similarity score (0.0 to 1.0)
      "text": "string",     // Node content text
      "metadata": {         // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "count": 1              // Integer. Number of results returned
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/retrieve \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "What is machine learning?",
    "top_k": 5,
    "embedding_service": "offline"
  }'
```

## Pipeline Service APIs

These APIs provide end-to-end processing pipelines that combine multiple atomic services.

### 1. Upload and Process File

Upload a file and process it through the pipeline to extract knowledge and store it in the knowledge base.

**Endpoint:** `POST /api/upload`

**Content-Type:** `multipart/form-data`

**Parameters:**
- `file` (required): The file to be processed
- `pipeline_config` (optional): JSON string containing pipeline configuration

**Pipeline Configuration Options:**
```json
{
  "reader": true,         // Boolean. Default: true. Enable/disable data reading
  "parser": true,         // Boolean. Default: true. Enable/disable document parsing
  "extractor": true,      // Boolean. Default: true. Enable/disable information extraction
  "embedding_service": "offline", // Enum: "offline" or "alibaba". Default: "offline"
  "alibaba_api_key": "your-api-key" // Required if embedding_service is "alibaba"
}
```

**Response:**
```json
{
  "status": "success",    // String. Processing status
  "document_count": 1,    // Integer. Number of documents processed
  "node_count": 5,        // Integer. Number of nodes created
  "nodes": [              // Array of serialized nodes
    {
      "id_": "string",    // Unique node identifier
      "text": "string",   // Node content text
      "metadata": {       // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "pipeline_data": {      // Pipeline processing information
    "steps": [            // Array of pipeline steps
      {
        "step": 1,        // Integer. Step number
        "name": "string", // String. Step name
        "input": {},      // Object. Input data for the step
        "output": {},     // Object. Output data from the step
        "error": "string" // String. Error message if step failed
      }
    ]
  }
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/upload \
  -F 'file=@/path/to/document.pdf' \
  -F 'pipeline_config={"reader":true,"parser":true,"extractor":true,"embedding_service":"offline"}'
```

### 2. Process Text

Process raw text input through the pipeline to extract knowledge and store it in the knowledge base.

**Endpoint:** `POST /api/process`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "text": "Text content to process",  // Required. String. Text to process
  "pipeline_config": {                // Optional. Pipeline configuration
    "reader": true,         // Boolean. Default: true. Enable/disable data reading
    "parser": true,         // Boolean. Default: true. Enable/disable document parsing
    "extractor": true,      // Boolean. Default: true. Enable/disable information extraction
    "embedding_service": "offline", // Enum: "offline" or "alibaba". Default: "offline"
    "alibaba_api_key": "your-api-key" // Required if embedding_service is "alibaba"
  }
}
```

**Response:**
```json
{
  "status": "success",    // String. Processing status
  "document_count": 1,    // Integer. Number of documents processed
  "node_count": 5,        // Integer. Number of nodes created
  "nodes": [              // Array of serialized nodes
    {
      "id_": "string",    // Unique node identifier
      "text": "string",   // Node content text
      "metadata": {       // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "pipeline_data": {      // Pipeline processing information
    "steps": [            // Array of pipeline steps
      {
        "step": 1,        // Integer. Step number
        "name": "string", // String. Step name
        "input": {},      // Object. Input data for the step
        "output": {},     // Object. Output data from the step
        "error": "string" // String. Error message if step failed
      }
    ]
  }
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/process \
  -H 'Content-Type: application/json' \
  -d '{
    "text": "This is the text content to process",
    "pipeline_config": {
      "reader": true,
      "parser": true,
      "extractor": true,
      "embedding_service": "offline"
    }
  }'
```

### 3. Process Web URL

Process content from a web URL through the pipeline to extract knowledge and store it in the knowledge base.

**Endpoint:** `POST /api/process_web`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "url": "https://example.com",  // Required. String. URL to process
  "pipeline_config": {           // Optional. Pipeline configuration
    "reader": true,         // Boolean. Default: true. Enable/disable data reading
    "parser": true,         // Boolean. Default: true. Enable/disable document parsing
    "extractor": true,      // Boolean. Default: true. Enable/disable information extraction
    "embedding_service": "offline", // Enum: "offline" or "alibaba". Default: "offline"
    "alibaba_api_key": "your-api-key" // Required if embedding_service is "alibaba"
  }
}
```

**Response:**
```json
{
  "status": "success",    // String. Processing status
  "document_count": 1,    // Integer. Number of documents processed
  "node_count": 5,        // Integer. Number of nodes created
  "nodes": [              // Array of serialized nodes
    {
      "id_": "string",    // Unique node identifier
      "text": "string",   // Node content text
      "metadata": {       // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ],
  "pipeline_data": {      // Pipeline processing information
    "steps": [            // Array of pipeline steps
      {
        "step": 1,        // Integer. Step number
        "name": "string", // String. Step name
        "input": {},      // Object. Input data for the step
        "output": {},     // Object. Output data from the step
        "error": "string" // String. Error message if step failed
      }
    ]
  }
}
```

## Knowledge Retrieval APIs

### 1. Query Documents

Search the knowledge base for relevant information based on a query.

**Endpoint:** `POST /api/query`

**Content-Type:** `application/json`

**Request Body:**
```json
{
  "query": "Your search query",  // Required. String. Search query text
  "embedding_service": "offline", // Optional. Enum: "offline" or "alibaba". Default: "offline"
  "alibaba_api_key": "your-api-key" // Required if embedding_service is "alibaba"
}
```

**Response:**
```json
{
  "status": "success",    // String. Query status
  "results": [            // Array of result objects
    {
      "node_id": "string",  // Node identifier
      "score": 0.8765,      // Float. Similarity score (0.0 to 1.0)
      "text": "string",     // Node content text
      "metadata": {         // Node metadata
        "file_path": "string",  // Optional. Path to the file (if file source)
        "url": "string",        // Optional. URL source (if web source)
        "directory_path": "string" // Optional. Directory path (if directory source)
      }
    }
  ]
}
```

**Example Request:**
```bash
curl -X POST \
  http://localhost:5000/api/query \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "What is machine learning?",
    "embedding_service": "offline"
  }'
```

## Data Models

### Document

Documents are the basic units of content read from sources.

```json
{
  "text": "string",   // Document content text
  "metadata": {       // Document metadata
    "file_path": "string",  // Optional. Path to the file (if file source)
    "url": "string",        // Optional. URL source (if web source)
    "directory_path": "string" // Optional. Directory path (if directory source)
  }
}
```

### Node

Nodes are the basic units of information in the knowledge base.

```json
{
  "id_": "string",    // Unique node identifier
  "text": "string",   // Node content text
  "metadata": {       // Node metadata
    "file_path": "string",  // Optional. Path to the file (if file source)
    "url": "string",        // Optional. URL source (if web source)
    "directory_path": "string" // Optional. Directory path (if directory source)
  }
}
```

### Pipeline Data

Information about the processing pipeline steps.

```json
{
  "steps": [            // Array of pipeline steps
    {
      "step": 1,        // Integer. Step number
      "name": "string", // String. Step name (e.g., "Data Reading")
      "input": {        // Object. Input data for the step
        "source_type": "string",  // String. Source type (e.g., "file", "web")
        "source_path": "string"   // String. Path to source (if applicable)
      },
      "output": {       // Object. Output data from the step
        "document_count": 1,  // Integer. Number of documents processed (if applicable)
        "node_count": 5       // Integer. Number of nodes created (if applicable)
      },
      "error": "string" // String. Error message if step failed
    }
  ]
}
```

## Examples

### Complete Workflow Example Using Atomic APIs

1. **Read a document:**
```bash
curl -X POST \
  http://localhost:5000/api/reader \
  -H 'Content-Type: application/json' \
  -d '{
    "source_type": "web",
    "url": "https://example.com"
  }'
```

2. **Parse the document:**
```bash
curl -X POST \
  http://localhost:5000/api/parser \
  -H 'Content-Type: application/json' \
  -d '{
    "documents": [{
      "text": "Document content here",
      "metadata": {
        "url": "https://example.com"
      }
    }],
    "chunk_size": 512,
    "chunk_overlap": 50
  }'
```

3. **Extract information:**
```bash
curl -X POST \
  http://localhost:5000/api/extractor \
  -H 'Content-Type: application/json' \
  -d '{
    "nodes": [{
      "id_": "node-1",
      "text": "Node content here",
      "metadata": {
        "url": "https://example.com"
      }
    }],
    "extraction_types": ["keywords", "entities", "summary"]
  }'
```

4. **Store the nodes:**
```bash
curl -X POST \
  http://localhost:5000/api/store \
  -H 'Content-Type: application/json' \
  -d '{
    "nodes": [{
      "id_": "node-1",
      "text": "Node content here",
      "metadata": {
        "url": "https://example.com"
      }
    }],
    "embedding_service": "offline"
  }'
```

5. **Retrieve information:**
```bash
curl -X POST \
  http://localhost:5000/api/retrieve \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "What are the key findings?",
    "embedding_service": "offline"
  }'
```

## Notes

1. All processed content is stored in memory and will be lost when the application restarts.
2. For production use, consider implementing persistent storage.
3. The embedding service can be switched between offline mode and Alibaba Cloud service.
4. When using Alibaba Cloud embedding service, an API key is required.