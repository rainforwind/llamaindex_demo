"""
Retrieval service for searching documents and nodes
"""

import os
import asyncio
from typing import Dict, Any, List
import numpy as np
from llama_index.core import VectorStoreIndex, Document
from llama_index.core.schema import BaseNode
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.embeddings import BaseEmbedding
from .base_service import BaseService, ServiceResponse


class SimpleOfflineEmbedding(BaseEmbedding):
    """A simple offline embedding class for demonstration purposes"""
    
    def _get_text_embedding(self, text: str) -> List[float]:
        """Get embedding for text - using a simple hash-based approach"""
        # Simple hash-based embedding for demonstration
        # In a real application, you might load a pre-trained local model
        words = text.split() if text else ["default"]
        # Create a fixed-size embedding (384 dimensions)
        embedding = [0.0] * 384
        for i, word in enumerate(words[:384]):
            # Use a simple hash of the word to generate a value
            hash_val = hash(word) % 10000
            embedding[i] = (hash_val / 5000.0) - 1.0  # Normalize to [-1, 1]
        return embedding
    
    def _get_query_embedding(self, query: str) -> List[float]:
        """Get embedding for query"""
        return self._get_text_embedding(query)
    
    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts"""
        return [self._get_text_embedding(text) for text in texts]
    
    async def _aget_query_embedding(self, query: str) -> List[float]:
        """Async get embedding for query"""
        return self._get_query_embedding(query)
    
    async def _aget_text_embedding(self, text: str) -> List[float]:
        """Async get embedding for text"""
        return self._get_text_embedding(text)
    
    async def _aget_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Async get embeddings for multiple texts"""
        return await asyncio.gather(
            *[self._aget_text_embedding(text) for text in texts]
        )


class RetrievalService(BaseService):
    """Service for retrieving relevant documents/nodes"""
    
    def __init__(self):
        super().__init__("retrieval")
        self.index = None
        # Use simple offline embedding to avoid any network requests
        self.embed_model = SimpleOfflineEmbedding()
    
    def process(self, input_data: Dict[str, Any]) -> ServiceResponse:
        """
        Retrieve relevant nodes based on query
        
        Args:
            input_data: Dictionary containing query and retrieval configuration
                - query: Search query string
                - nodes: List of nodes to index (if creating new index)
                - documents: List of documents to index (if creating new index)
                - top_k: Number of results to return (default: 5)
                - index_id: ID of existing index to use (optional)
                
        Returns:
            ServiceResponse with retrieved nodes or error
        """
        try:
            query = input_data.get("query")
            if not query:
                return self._create_error_response("Query is required")
            
            # Create index if nodes/documents provided
            nodes = input_data.get("nodes")
            documents = input_data.get("documents")
            
            if nodes or documents:
                self._create_index(nodes, documents)
            elif self.index is None:
                return self._create_error_response("No index available. Provide nodes or documents to create index.")
            
            # Perform retrieval
            top_k = input_data.get("top_k", 5)
            results = self._retrieve(query, top_k)
            
            return self._create_success_response({
                "results": results,
                "count": len(results)
            })
            
        except Exception as e:
            return self._create_error_response(f"Error during retrieval: {str(e)}")
    
    def _create_index(self, nodes: List[BaseNode] = None, documents: List[Document] = None):
        """Create vector index from nodes or documents"""
        if nodes:
            self.index = VectorStoreIndex(nodes=nodes, embed_model=self.embed_model)
        elif documents:
            self.index = VectorStoreIndex.from_documents(documents, embed_model=self.embed_model)
        else:
            raise ValueError("Either nodes or documents must be provided")
    
    def _retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """Retrieve relevant nodes"""
        if not self.index:
            raise ValueError("No index available")
        
        retriever = VectorIndexRetriever(
            index=self.index,
            similarity_top_k=top_k,
        )
        
        nodes = retriever.retrieve(query)
        
        # Convert to serializable format
        results = []
        for node in nodes:
            results.append({
                "node_id": node.node_id,
                "score": node.score,
                "text": node.text,
                "metadata": node.metadata
            })
        
        return results
    
    def has_index(self) -> bool:
        """Check if an index has been created"""
        return self.index is not None