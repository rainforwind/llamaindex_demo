"""
Service manager for coordinating all LlamaIndex services
"""

from typing import Dict, Any
from .base_service import BaseService, ServiceResponse
from .data_reader_service import DataReaderService
from .document_parser_service import DocumentParserService
from .info_extraction_service import InfoExtractionService
from .retrieval_service import RetrievalService
from .alibaba_embedding_service import AlibabaEmbeddingService


class ServiceManager:
    """Manager for coordinating all LlamaIndex services"""
    
    def __init__(self):
        self.services = {
            "data_reader": DataReaderService(),
            "document_parser": DocumentParserService(),
            "info_extraction": InfoExtractionService(),
            "retrieval": RetrievalService(),
            "alibaba_embedding": AlibabaEmbeddingService()
        }
    
    def get_service(self, service_name: str) -> BaseService:
        """Get a service by name"""
        return self.services.get(service_name)
    
    def process_pipeline(self, pipeline_config: Dict[str, Any]) -> ServiceResponse:
        """
        Process a pipeline of services
        
        Args:
            pipeline_config: Dictionary containing pipeline steps
                - steps: List of steps to execute
                - data: Initial data to process
                
        Returns:
            Final ServiceResponse
        """
        try:
            steps = pipeline_config.get("steps", [])
            data = pipeline_config.get("data", {})
            
            current_data = data
            
            for step in steps:
                service_name = step.get("service")
                service_config = step.get("config", {})
                
                # Merge current data with step config
                service_input = {**current_data, **service_config}
                
                # Get and execute service
                service = self.get_service(service_name)
                if not service:
                    return ServiceResponse(
                        status="error",
                        error_message=f"Service not found: {service_name}"
                    )
                
                response = service.process(service_input)
                
                # Stop pipeline if error
                if response.status == "error":
                    return response
                
                # Update current data with service results
                current_data = response.data or {}
            
            return ServiceResponse(
                status="success",
                data=current_data
            )
            
        except Exception as e:
            return ServiceResponse(
                status="error",
                error_message=f"Error processing pipeline: {str(e)}"
            )