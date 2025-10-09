"""
API Examples for each endpoint showing input/output formats
"""

import json
from unittest.mock import Mock, patch

def test_api_reader_input_output():
    """
    Test Data Reader Service API
    
    INPUT:
    POST /api/reader
    Content-Type: application/json
    {
        "source_type": "web",
        "url": "https://example.com"
    }
    
    OUTPUT:
    {
        "documents": [
            {
                "text": "Example website content...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "count": 1
    }
    """
    print("=== API Reader Endpoint Example ===")
    print("INPUT:")
    print("POST /api/reader")
    print("Content-Type: application/json")
    print(json.dumps({
        "source_type": "web",
        "url": "https://example.com"
    }, indent=2))
    
    print("\nOUTPUT:")
    response_data = {
        "documents": [
            {
                "text": "Example website content...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "count": 1
    }
    print(json.dumps(response_data, indent=2))
    print()


def test_api_parser_input_output():
    """
    Test Document Parser Service API
    
    INPUT:
    POST /api/parser
    Content-Type: application/json
    {
        "documents": [
            {
                "text": "Long document content that will be split into chunks...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "chunk_size": 512,
        "chunk_overlap": 50
    }
    
    OUTPUT:
    {
        "nodes": [
            {
                "id_": "node-1",
                "text": "First chunk of document content...",
                "metadata": {
                    "url": "https://example.com"
                }
            },
            {
                "id_": "node-2",
                "text": "Second chunk with some overlap...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "count": 2
    }
    """
    print("=== API Parser Endpoint Example ===")
    print("INPUT:")
    print("POST /api/parser")
    print("Content-Type: application/json")
    input_data = {
        "documents": [
            {
                "text": "Long document content that will be split into chunks...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "chunk_size": 512,
        "chunk_overlap": 50
    }
    print(json.dumps(input_data, indent=2))
    
    print("\nOUTPUT:")
    response_data = {
        "nodes": [
            {
                "id_": "node-1",
                "text": "First chunk of document content...",
                "metadata": {
                    "url": "https://example.com"
                }
            },
            {
                "id_": "node-2",
                "text": "Second chunk with some overlap...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "count": 2
    }
    print(json.dumps(response_data, indent=2))
    print()


def test_api_extractor_input_output():
    """
    Test Information Extraction Service API
    
    INPUT:
    POST /api/extractor
    Content-Type: application/json
    {
        "nodes": [
            {
                "id_": "node-1",
                "text": "Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "extraction_types": ["keywords", "entities", "summary"]
    }
    
    OUTPUT:
    {
        "keywords": ["machine", "learning", "data", "analysis", "artificial", "intelligence"],
        "entities": {
            "email": [],
            "url": ["https://example.com"]
        },
        "summary": "Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data."
    }
    """
    print("=== API Extractor Endpoint Example ===")
    print("INPUT:")
    print("POST /api/extractor")
    print("Content-Type: application/json")
    input_data = {
        "nodes": [
            {
                "id_": "node-1",
                "text": "Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "extraction_types": ["keywords", "entities", "summary"]
    }
    print(json.dumps(input_data, indent=2))
    
    print("\nOUTPUT:")
    response_data = {
        "keywords": ["machine", "learning", "data", "analysis", "artificial", "intelligence"],
        "entities": {
            "email": [],
            "url": ["https://example.com"]
        },
        "summary": "Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data."
    }
    print(json.dumps(response_data, indent=2))
    print()


def test_api_store_input_output():
    """
    Test Storage Service API
    
    INPUT:
    POST /api/store
    Content-Type: application/json
    {
        "nodes": [
            {
                "id_": "node-1",
                "text": "Example content to store...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "embedding_service": "offline"
    }
    
    OUTPUT:
    {
        "message": "Nodes stored successfully"
    }
    """
    print("=== API Store Endpoint Example ===")
    print("INPUT:")
    print("POST /api/store")
    print("Content-Type: application/json")
    input_data = {
        "nodes": [
            {
                "id_": "node-1",
                "text": "Example content to store...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "embedding_service": "offline"
    }
    print(json.dumps(input_data, indent=2))
    
    print("\nOUTPUT:")
    response_data = {
        "message": "Nodes stored successfully"
    }
    print(json.dumps(response_data, indent=2))
    print()


def test_api_retrieve_input_output():
    """
    Test Retrieval Service API
    
    INPUT:
    POST /api/retrieve
    Content-Type: application/json
    {
        "query": "What is machine learning?",
        "top_k": 2,
        "embedding_service": "offline"
    }
    
    OUTPUT:
    {
        "results": [
            {
                "node_id": "node-1",
                "score": 0.8765,
                "text": "Machine learning is a method of data analysis that automates analytical model building...",
                "metadata": {
                    "url": "https://example.com"
                }
            },
            {
                "node_id": "node-3",
                "score": 0.7654,
                "text": "In computer science, machine learning is a branch of artificial intelligence...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "count": 2
    }
    """
    print("=== API Retrieve Endpoint Example ===")
    print("INPUT:")
    print("POST /api/retrieve")
    print("Content-Type: application/json")
    input_data = {
        "query": "What is machine learning?",
        "top_k": 2,
        "embedding_service": "offline"
    }
    print(json.dumps(input_data, indent=2))
    
    print("\nOUTPUT:")
    response_data = {
        "results": [
            {
                "node_id": "node-1",
                "score": 0.8765,
                "text": "Machine learning is a method of data analysis that automates analytical model building...",
                "metadata": {
                    "url": "https://example.com"
                }
            },
            {
                "node_id": "node-3",
                "score": 0.7654,
                "text": "In computer science, machine learning is a branch of artificial intelligence...",
                "metadata": {
                    "url": "https://example.com"
                }
            }
        ],
        "count": 2
    }
    print(json.dumps(response_data, indent=2))
    print()


if __name__ == "__main__":
    test_api_reader_input_output()
    test_api_parser_input_output()
    test_api_extractor_input_output()
    test_api_store_input_output()
    test_api_retrieve_input_output()