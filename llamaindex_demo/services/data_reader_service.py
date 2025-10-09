"""
Data source reader service for reading from various data sources
"""

import os
import requests
from typing import Dict, Any, List
from pathlib import Path
from llama_index.core import SimpleDirectoryReader
from llama_index.core.schema import Document
from .base_service import BaseService, ServiceResponse


class DataReaderService(BaseService):
    """Service for reading data from various sources"""
    
    def __init__(self):
        super().__init__("data_reader")
        self.supported_sources = ["file", "directory", "web"]
    
    def process(self, input_data: Dict[str, Any]) -> ServiceResponse:
        """
        Read data from various sources
        
        Args:
            input_data: Dictionary containing source information
                - source_type: Type of source (file, directory, web)
                - source_path: Path to the source (for file/directory)
                - url: URL to read from (for web)
                - recursive: Whether to read recursively (for directories)
                
        Returns:
            ServiceResponse with documents or error
        """
        try:
            source_type = input_data.get("source_type", "file")
            
            if source_type == "file":
                source_path = input_data.get("source_path")
                if not source_path:
                    return self._create_error_response("Source path is required for file source")
                
                if not os.path.exists(source_path):
                    return self._create_error_response(f"Source path does not exist: {source_path}")
                
                return self._read_file(source_path)
            elif source_type == "directory":
                source_path = input_data.get("source_path")
                if not source_path:
                    return self._create_error_response("Source path is required for directory source")
                
                if not os.path.exists(source_path):
                    return self._create_error_response(f"Source path does not exist: {source_path}")
                
                recursive = input_data.get("recursive", False)
                return self._read_directory(source_path, recursive)
            elif source_type == "web":
                url = input_data.get("url")
                if not url:
                    return self._create_error_response("URL is required for web source")
                
                return self._read_web(url)
            else:
                return self._create_error_response(f"Unsupported source type: {source_type}")
                
        except Exception as e:
            return self._create_error_response(f"Error reading data: {str(e)}")
    
    def _read_file(self, file_path: str) -> ServiceResponse:
        """Read a single file"""
        try:
            reader = SimpleDirectoryReader(input_files=[file_path])
            documents = reader.load_data()
            
            return self._create_success_response({
                "documents": documents,
                "count": len(documents)
            })
        except Exception as e:
            return self._create_error_response(f"Error reading file {file_path}: {str(e)}")
    
    def _read_directory(self, dir_path: str, recursive: bool = False) -> ServiceResponse:
        """Read all files from a directory"""
        try:
            reader = SimpleDirectoryReader(
                input_dir=dir_path,
                recursive=recursive
            )
            documents = reader.load_data()
            
            return self._create_success_response({
                "documents": documents,
                "count": len(documents)
            })
        except Exception as e:
            return self._create_error_response(f"Error reading directory {dir_path}: {str(e)}")
    
    def _read_web(self, url: str) -> ServiceResponse:
        """Read content from a web URL"""
        try:
            response = requests.get(url)
            response.raise_for_status()
            
            # Create a document from the web content
            document = Document(
                text=response.text,
                metadata={"url": url}
            )
            
            return self._create_success_response({
                "documents": [document],
                "count": 1
            })
        except Exception as e:
            return self._create_error_response(f"Error reading from URL {url}: {str(e)}")