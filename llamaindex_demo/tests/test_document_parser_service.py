"""
Tests for the document parser service
"""

import pytest
from llama_index.core.schema import Document
from ..services.document_parser_service import DocumentParserService


class TestDocumentParserService:
    """Tests for the DocumentParserService class"""
    
    def test_service_initialization(self):
        """Test service initialization"""
        service = DocumentParserService()
        assert service.service_name == "document_parser"
    
    def test_parse_documents(self):
        """Test parsing documents"""
        # Create test documents
        documents = [
            Document(text="This is the first document. It has multiple sentences. This is the third sentence."),
            Document(text="This is the second document. It also has multiple sentences. This is another sentence.")
        ]
        
        service = DocumentParserService()
        response = service.process({
            "documents": documents,
            "chunk_size": 50,
            "chunk_overlap": 10
        })
        
        assert response.status == "success"
        assert response.data is not None
        assert "nodes" in response.data
        assert response.data["count"] > 0
        # Should have more nodes than documents due to chunking
        assert response.data["count"] >= len(documents)
    
    def test_parse_empty_documents(self):
        """Test parsing empty documents list"""
        service = DocumentParserService()
        response = service.process({
            "documents": []
        })
        
        assert response.status == "error"
        assert "required" in response.error_message