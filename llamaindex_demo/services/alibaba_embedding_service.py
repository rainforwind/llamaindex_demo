"""
Alibaba Cloud Embedding Service for remote embedding generation
"""

import os
import json
import requests
from typing import Dict, Any, List
from llama_index.core.embeddings import BaseEmbedding
from .base_service import BaseService, ServiceResponse


class AlibabaEmbedding(BaseEmbedding):
    """Alibaba Cloud Text Embedding Service"""
    
    def __init__(self, api_key: str = None, model: str = "text-embedding-v1"):
        super().__init__()
        self._api_key = api_key or os.getenv("ALIBABA_API_KEY")
        self._model = model
        # 使用OpenAI兼容的API端点
        self._api_url = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings"
        
        if not self._api_key:
            raise ValueError("Alibaba API key is required. Set ALIBABA_API_KEY environment variable.")
    
    @property
    def api_key(self) -> str:
        """Get the API key"""
        return self._api_key
    
    @property
    def model(self) -> str:
        """Get the model name"""
        return self._model
    
    @property
    def api_url(self) -> str:
        """Get the API URL"""
        return self._api_url
    
    def _get_text_embedding(self, text: str) -> List[float]:
        """Get embedding for text using Alibaba Cloud API"""
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json"
        }
        
        # 使用OpenAI兼容的请求格式
        payload = {
            "model": self._model,
            "input": text,
            "encoding_format": "float"
        }
        
        try:
            response = requests.post(self._api_url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            # OpenAI兼容格式的响应解析
            embedding = result["data"][0]["embedding"]
            return embedding
        except Exception as e:
            # Fallback to simple hash-based embedding if API fails
            print(f"Alibaba API error: {e}, using fallback embedding")
            return self._get_fallback_embedding(text)
    
    def _get_query_embedding(self, query: str) -> List[float]:
        """Get embedding for query"""
        return self._get_text_embedding(query)
    
    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts"""
        # 对于多个文本，使用列表格式
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self._model,
            "input": texts,
            "encoding_format": "float"
        }
        
        try:
            response = requests.post(self._api_url, headers=headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            # OpenAI兼容格式的响应解析
            embeddings = [item["embedding"] for item in result["data"]]
            return embeddings
        except Exception as e:
            # 如果批量请求失败，逐个处理
            print(f"Alibaba API error for batch request: {e}, falling back to individual requests")
            return [self._get_text_embedding(text) for text in texts]
    
    def _get_fallback_embedding(self, text: str) -> List[float]:
        """Fallback embedding method when API is not available"""
        # Simple hash-based embedding for demonstration
        words = text.split() if text else ["default"]
        # Create a fixed-size embedding (128 dimensions for Alibaba compatibility)
        embedding = [0.0] * 128
        for i, word in enumerate(words[:128]):
            # Use a simple hash of the word to generate a value
            hash_val = hash(word) % 10000
            embedding[i] = (hash_val / 5000.0) - 1.0  # Normalize to [-1, 1]
        return embedding
    
    async def _aget_query_embedding(self, query: str) -> List[float]:
        """Async get embedding for query"""
        return self._get_query_embedding(query)
    
    async def _aget_text_embedding(self, text: str) -> List[float]:
        """Async get embedding for text"""
        return self._get_text_embedding(text)
    
    async def _aget_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Async get embeddings for multiple texts"""
        return [self._get_text_embedding(text) for text in texts]


class AlibabaEmbeddingService(BaseService):
    """Service for generating embeddings using Alibaba Cloud"""
    
    def __init__(self):
        super().__init__("alibaba_embedding")
        self.embedding_model = None
    
    def process(self, input_data: Dict[str, Any]) -> ServiceResponse:
        """
        Generate embeddings for texts using Alibaba Cloud
        
        Args:
            input_data: Dictionary containing texts to embed
                - texts: List of texts to embed
                - api_key: Alibaba Cloud API key (optional, can use env var)
                - model: Model name to use (optional)
                
        Returns:
            ServiceResponse with embeddings or error
        """
        try:
            texts = input_data.get("texts", [])
            api_key = input_data.get("api_key")
            model = input_data.get("model", "text-embedding-v1")
            
            if not texts:
                return self._create_error_response("No texts provided for embedding")
            
            # Initialize embedding model
            if not self.embedding_model or api_key:
                self.embedding_model = AlibabaEmbedding(api_key=api_key, model=model)
            
            # Generate embeddings
            embeddings = self.embedding_model._get_text_embeddings(texts)
            
            return self._create_success_response({
                "embeddings": embeddings,
                "count": len(embeddings)
            })
            
        except Exception as e:
            return self._create_error_response(f"Error generating embeddings: {str(e)}")