"""
Retrieval service for searching documents and nodes
"""

import os
from typing import Dict, Any, List
from llama_index.core import VectorStoreIndex, Document
from llama_index.core.schema import BaseNode
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.embeddings.fastembed import FastEmbedEmbedding
from .base_service import BaseService, ServiceResponse


class RetrievalService(BaseService):
    """Service for retrieving relevant documents/nodes"""
    
    def __init__(self):
        super().__init__("retrieval")
        self.index = None
        # Use local embedding model to avoid API dependencies
        # Create cache directory for models
        cache_dir = os.path.join(os.path.expanduser("~"), ".cache", "llamaindex_demo", "models")
        os.makedirs(cache_dir, exist_ok=True)
        
        # Try to initialize FastEmbed with cache directory
        # If it fails, fall back to a simpler model or method
        try:
            self.embed_model = FastEmbedEmbedding(
                model_name="BAAI/bge-small-en-v1.5",
                cache_dir=cache_dir
            )
        except Exception as e:
            print(f"Warning: Could not load BAAI/bge-small-en-v1.5 model: {e}")
            print("Falling back to default model")
            try:
                self.embed_model = FastEmbedEmbedding()
            except Exception as e2:
                print(f"Warning: Could not load default FastEmbed model: {e2}")
                # If FastEmbed completely fails, we might need to handle this differently
                # For now, we'll raise the exception to make the issue visible
                raise e
    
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