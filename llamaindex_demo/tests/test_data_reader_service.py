"""
Tests for the data reader service
"""

import os
import tempfile
import pytest
from ..services.data_reader_service import DataReaderService


class TestDataReaderService:
    """Tests for the DataReaderService class"""
    
    def test_service_initialization(self):
        """Test service initialization"""
        service = DataReaderService()
        assert service.service_name == "data_reader"
        assert "file" in service.supported_sources
        assert "directory" in service.supported_sources
    
    def test_read_nonexistent_file(self):
        """Test reading a nonexistent file"""
        service = DataReaderService()
        response = service.process({
            "source_type": "file",
            "source_path": "/nonexistent/file.txt"
        })
        
        assert response.status == "error"
        assert "does not exist" in response.error_message
    
    def test_read_file(self):
        """Test reading a file"""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("This is a test file.\nWith multiple lines.")
            temp_path = f.name
        
        try:
            service = DataReaderService()
            response = service.process({
                "source_type": "file",
                "source_path": temp_path
            })
            
            assert response.status == "success"
            assert response.data is not None
            assert "documents" in response.data
            assert response.data["count"] > 0
        finally:
            # Clean up
            os.unlink(temp_path)
    
    def test_read_directory(self):
        """Test reading a directory"""
        # Create a temporary directory with files
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create test files
            with open(os.path.join(temp_dir, "file1.txt"), "w") as f:
                f.write("Content of file 1")
            
            with open(os.path.join(temp_dir, "file2.txt"), "w") as f:
                f.write("Content of file 2")
            
            service = DataReaderService()
            response = service.process({
                "source_type": "directory",
                "source_path": temp_dir
            })
            
            assert response.status == "success"
            assert response.data is not None
            assert "documents" in response.data
            assert response.data["count"] == 2