"""
Tests for the base service class
"""

import pytest
from ..services.base_service import BaseService, ServiceResponse


class ConcreteBaseService(BaseService):
    """Concrete implementation of BaseService for testing"""
    
    def process(self, input_data):
        """Implementation of abstract method"""
        return ServiceResponse(status="success")


class TestBaseService:
    """Tests for the BaseService class"""
    
    def test_service_initialization(self):
        """Test service initialization"""
        service = ConcreteBaseService("test_service")
        assert service.service_name == "test_service"
        assert service.service_id is not None
    
    def test_create_success_response(self):
        """Test creating success response"""
        service = ConcreteBaseService("test_service")
        response = service._create_success_response(
            data={"key": "value"},
            metadata={"count": 1}
        )
        
        assert isinstance(response, ServiceResponse)
        assert response.status == "success"
        assert response.data == {"key": "value"}
        assert response.metadata == {"count": 1}
        assert response.error_message is None
    
    def test_create_error_response(self):
        """Test creating error response"""
        service = ConcreteBaseService("test_service")
        response = service._create_error_response(
            error_message="Test error",
            metadata={"code": 500}
        )
        
        assert isinstance(response, ServiceResponse)
        assert response.status == "error"
        assert response.error_message == "Test error"
        assert response.metadata == {"code": 500}
        assert response.data is None