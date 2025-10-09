"""
Document parser service for parsing various document formats
"""

from typing import Dict, Any, List
from llama_index.core.schema import Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.node_parser import HTMLNodeParser
from llama_index.core.node_parser import SimpleNodeParser
from .base_service import BaseService, ServiceResponse


class DocumentParserService(BaseService):
    """Service for parsing documents into nodes"""
    
    def __init__(self):
        super().__init__("document_parser")
    
    def process(self, input_data: Dict[str, Any]) -> ServiceResponse:
        """
        Parse documents into nodes
        
        Args:
            input_data: Dictionary containing documents and parsing configuration
                - documents: List of Document objects
                - parser_type: Type of parser to use (sentence, html, simple)
                - chunk_size: Size of chunks (default: 1024)
                - chunk_overlap: Overlap between chunks (default: 20)
                - separator: Separator for splitting (default: " ")
                
        Returns:
            ServiceResponse with parsed nodes or error
        """
        try:
            documents = input_data.get("documents")
            if not documents:
                return self._create_error_response("Documents are required")
            
            # Convert to Document objects if needed
            if isinstance(documents[0], dict):
                documents = [Document(**doc) for doc in documents]
            
            # Get parsing configuration
            parser_type = input_data.get("parser_type", "sentence")
            chunk_size = input_data.get("chunk_size", 1024)
            chunk_overlap = input_data.get("chunk_overlap", 20)
            separator = input_data.get("separator", " ")
            
            # Select appropriate parser based on type
            if parser_type == "html":
                # HTML parser is better for web content
                parser = HTMLNodeParser(
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap
                )
            elif parser_type == "simple":
                # Simple parser for basic text
                parser = SimpleNodeParser(
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap
                )
            else:
                # Default sentence splitter
                parser = SentenceSplitter(
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap,
                    separator=separator
                )
            
            nodes = parser.get_nodes_from_documents(documents)
            
            return self._create_success_response({
                "nodes": nodes,
                "count": len(nodes)
            })
            
        except Exception as e:
            return self._create_error_response(f"Error parsing documents: {str(e)}")