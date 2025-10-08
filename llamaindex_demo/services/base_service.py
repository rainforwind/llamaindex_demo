"""
Base service class for all LlamaIndex services
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
import uuid


@dataclass
class ServiceResponse:
    """Standard response format for all services"""
    status: str  # success, error, pending
    data: Optional[Any] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseService(ABC):
    """Base class for all LlamaIndex services"""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.service_id = str(uuid.uuid4())
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> ServiceResponse:
        """Process input data and return a response"""
        pass
    
    def _generate_id(self) -> str:
        """Generate a unique ID"""
        return str(uuid.uuid4())
    
    def _create_success_response(self, data: Any = None, metadata: Dict[str, Any] = None) -> ServiceResponse:
        """Create a success response"""
        return ServiceResponse(
            status="success",
            data=data,
            metadata=metadata or {}
        )
    
    def _create_error_response(self, error_message: str, metadata: Dict[str, Any] = None) -> ServiceResponse:
        """Create an error response"""
        return ServiceResponse(
            status="error",
            error_message=error_message,
            metadata=metadata or {}
        )