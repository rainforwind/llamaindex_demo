"""
Tests for the service manager
"""

import pytest
from ..services.service_manager import ServiceManager


class TestServiceManager:
    """Tests for the ServiceManager class"""
    
    def test_manager_initialization(self):
        """Test service manager initialization"""
        manager = ServiceManager()
        assert manager.services is not None
        assert len(manager.services) > 0
        assert "data_reader" in manager.services
        assert "document_parser" in manager.services
        assert "info_extraction" in manager.services
        assert "retrieval" in manager.services
    
    def test_get_service(self):
        """Test getting a service by name"""
        manager = ServiceManager()
        service = manager.get_service("data_reader")
        assert service is not None
        assert service.service_name == "data_reader"
        
        # Test getting non-existent service
        service = manager.get_service("nonexistent")
        assert service is None
    
    def test_process_pipeline(self):
        """Test processing a pipeline"""
        manager = ServiceManager()
        
        # Simple pipeline with one step
        pipeline_config = {
            "steps": [
                {
                    "service": "data_reader",
                    "config": {
                        "source_type": "file",
                        "source_path": "/nonexistent/file.txt"
                    }
                }
            ],
            "data": {}
        }
        
        response = manager.process_pipeline(pipeline_config)
        # Should be an error because file doesn't exist
        assert response.status == "error"
        assert "does not exist" in response.error_message