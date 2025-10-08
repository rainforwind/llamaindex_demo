"""
Information extraction service for extracting structured information from text
"""

import re
from typing import Dict, Any, List
from llama_index.core.schema import BaseNode
from .base_service import BaseService, ServiceResponse


class InfoExtractionService(BaseService):
    """Service for extracting structured information from text"""
    
    def __init__(self):
        super().__init__("info_extraction")
        # Simple regex patterns for entity extraction
        self.patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b\d{3}-\d{3}-\d{4}\b',
            "url": r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
        }
    
    def process(self, input_data: Dict[str, Any]) -> ServiceResponse:
        """
        Extract information from nodes
        
        Args:
            input_data: Dictionary containing nodes and extraction configuration
                - nodes: List of nodes to extract information from
                - extraction_types: List of extraction types (keywords, entities, etc.)
                
        Returns:
            ServiceResponse with extracted information or error
        """
        try:
            nodes = input_data.get("nodes")
            if not nodes:
                return self._create_error_response("Nodes are required")
            
            extraction_types = input_data.get("extraction_types", ["keywords"])
            
            results = {}
            
            if "keywords" in extraction_types:
                results["keywords"] = self._extract_keywords(nodes)
            
            if "entities" in extraction_types:
                results["entities"] = self._extract_entities(nodes)
            
            if "summary" in extraction_types:
                results["summary"] = self._extract_summary(nodes)
            
            return self._create_success_response(results)
            
        except Exception as e:
            return self._create_error_response(f"Error extracting information: {str(e)}")
    
    def _extract_keywords(self, nodes: List[BaseNode]) -> List[str]:
        """Extract keywords from nodes"""
        # Simple keyword extraction based on word frequency
        all_text = " ".join([node.text for node in nodes])
        words = re.findall(r'\b\w+\b', all_text.lower())
        
        # Filter out common stop words and count frequency
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        word_freq = {}
        for word in words:
            if len(word) > 3 and word not in stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top 10 keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:10]]
    
    def _extract_entities(self, nodes: List[BaseNode]) -> Dict[str, List[str]]:
        """Extract entities using regex patterns"""
        all_text = " ".join([node.text for node in nodes])
        entities = {}
        
        for entity_type, pattern in self.patterns.items():
            matches = re.findall(pattern, all_text)
            entities[entity_type] = list(set(matches))  # Remove duplicates
        
        return entities
    
    def _extract_summary(self, nodes: List[BaseNode]) -> str:
        """Extract a simple summary (first few sentences)"""
        if not nodes:
            return ""
        
        # Simple summary - first 2 sentences from first node
        text = nodes[0].text
        sentences = re.split(r'[.!?]+', text)
        summary = '. '.join(sentences[:2]).strip()
        if not summary.endswith('.'):
            summary += '.'
        
        return summary