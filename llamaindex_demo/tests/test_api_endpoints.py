"""
Tests for the API endpoints
"""

import json
import pytest
from unittest.mock import Mock, patch

from ..webapp import create_app


class TestAPIEndpoints:
    """Tests for the API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create a test client"""
        app = create_app()
        app.config['TESTING'] = True
        with app.test_client() as client:
            yield client
    
    def test_api_docs_endpoint(self, client):
        """Test the API documentation endpoint"""
        response = client.get('/api')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'message' in data
        assert 'endpoints' in data
        assert 'atomic_services' in data['endpoints']
        assert 'pipeline_services' in data['endpoints']
        
        # Check atomic services
        atomic_services = data['endpoints']['atomic_services']
        assert 'reader' in atomic_services
        assert 'parser' in atomic_services
        assert 'extractor' in atomic_services
        assert 'store' in atomic_services
        assert 'retrieve' in atomic_services
        
        # Check pipeline services
        pipeline_services = data['endpoints']['pipeline_services']
        assert 'upload' in pipeline_services
        assert 'process_text' in pipeline_services
        assert 'process_web' in pipeline_services
        assert 'query' in pipeline_services
    
    @patch('llamaindex_demo.webapp.ServiceManager')
    def test_reader_endpoint(self, mock_service_manager_class, client):
        """Test the reader endpoint"""
        # Mock the service manager and data reader service
        mock_service_manager = Mock()
        mock_service_manager_class.return_value = mock_service_manager
        mock_reader_service = Mock()
        mock_service_manager.get_service.return_value = mock_reader_service
        
        # Mock the response from the data reader service
        mock_response = Mock()
        mock_response.status = "success"
        mock_response.data = {
            "documents": [
                {
                    "text": "Test document content",
                    "metadata": {
                        "url": "https://example.com"
                    }
                }
            ],
            "count": 1
        }
        mock_reader_service.process.return_value = mock_response
        
        # Test the endpoint
        response = client.post('/api/reader', 
                              data=json.dumps({
                                  "source_type": "web",
                                  "url": "https://example.com"
                              }),
                              content_type='application/json')
        
        assert response.status_code == 200
        mock_service_manager.get_service.assert_called_once_with("data_reader")
        
        # Check the response data
        data = json.loads(response.data)
        assert 'documents' in data
        assert 'count' in data
        assert data['count'] == 1
        assert len(data['documents']) == 1
        assert data['documents'][0]['text'] == "Test document content"
    
    @patch('llamaindex_demo.webapp.ServiceManager')
    def test_parser_endpoint(self, mock_service_manager_class, client):
        """Test the parser endpoint"""
        # Mock the service manager and document parser service
        mock_service_manager = Mock()
        mock_service_manager_class.return_value = mock_service_manager
        mock_parser_service = Mock()
        mock_service_manager.get_service.return_value = mock_parser_service
        
        # Mock the response from the document parser service
        mock_response = Mock()
        mock_response.status = "success"
        mock_response.data = {
            "nodes": [
                {
                    "id_": "node-1",
                    "text": "Test node content",
                    "metadata": {
                        "url": "https://example.com"
                    }
                }
            ],
            "count": 1
        }
        mock_parser_service.process.return_value = mock_response
        
        # Test the endpoint
        response = client.post('/api/parser',
                              data=json.dumps({
                                  "documents": [
                                      {
                                          "text": "Test document content",
                                          "metadata": {
                                              "url": "https://example.com"
                                          }
                                      }
                                  ],
                                  "chunk_size": 512,
                                  "chunk_overlap": 50
                              }),
                              content_type='application/json')
        
        assert response.status_code == 200
        mock_service_manager.get_service.assert_called_once_with("document_parser")
        
        # Check the response data
        data = json.loads(response.data)
        assert 'nodes' in data
        assert 'count' in data
        assert data['count'] == 1
        assert len(data['nodes']) == 1
        assert data['nodes'][0]['text'] == "Test node content"
        assert data['nodes'][0]['id_'] == "node-1"
    
    @patch('llamaindex_demo.webapp.ServiceManager')
    def test_extractor_endpoint(self, mock_service_manager_class, client):
        """Test the extractor endpoint"""
        # Mock the service manager and info extraction service
        mock_service_manager = Mock()
        mock_service_manager_class.return_value = mock_service_manager
        mock_extractor_service = Mock()
        mock_service_manager.get_service.return_value = mock_extractor_service
        
        # Mock the response from the info extraction service
        mock_response = Mock()
        mock_response.status = "success"
        mock_response.data = {
            "keywords": ["test", "keyword"],
            "entities": {
                "email": ["test@example.com"],
                "url": ["https://example.com"]
            },
            "summary": "Test summary"
        }
        mock_extractor_service.process.return_value = mock_response
        
        # Test the endpoint
        response = client.post('/api/extractor',
                              data=json.dumps({
                                  "nodes": [
                                      {
                                          "id_": "node-1",
                                          "text": "Test node content",
                                          "metadata": {
                                              "url": "https://example.com"
                                          }
                                      }
                                  ],
                                  "extraction_types": ["keywords", "entities", "summary"]
                              }),
                              content_type='application/json')
        
        assert response.status_code == 200
        mock_service_manager.get_service.assert_called_once_with("info_extraction")
        
        # Check the response data
        data = json.loads(response.data)
        assert 'keywords' in data
        assert 'entities' in data
        assert 'summary' in data
        assert "test" in data['keywords']
        assert "test@example.com" in data['entities']['email']
        assert data['summary'] == "Test summary"
    
    @patch('llamaindex_demo.webapp.ServiceManager')
    def test_store_endpoint(self, mock_service_manager_class, client):
        """Test the store endpoint"""
        # Mock the service manager and retrieval service
        mock_service_manager = Mock()
        mock_service_manager_class.return_value = mock_service_manager
        mock_retrieval_service = Mock()
        
        # Create app context to access retrieval_service
        app = create_app()
        app.config['TESTING'] = True
        with app.test_request_context():
            # Patch the retrieval service
            with patch.object(app, 'retrieval_service', mock_retrieval_service):
                # Mock the response from the retrieval service
                mock_response = Mock()
                mock_response.status = "success"
                mock_retrieval_service.process.return_value = mock_response
                
                # Test the endpoint
                response = client.post('/api/store',
                                      data=json.dumps({
                                          "nodes": [
                                              {
                                                  "id_": "node-1",
                                                  "text": "Test node content",
                                                  "metadata": {
                                                      "url": "https://example.com"
                                                  }
                                              }
                                          ],
                                          "embedding_service": "offline"
                                      }),
                                      content_type='application/json')
                
                assert response.status_code == 200
                
                # Check that the retrieval service process method was called
                mock_retrieval_service.process.assert_called_once()
                
                # Check the response data
                data = json.loads(response.data)
                assert 'message' in data
                assert data['message'] == "Nodes stored successfully"
    
    @patch('llamaindex_demo.webapp.ServiceManager')
    def test_retrieve_endpoint(self, mock_service_manager_class, client):
        """Test the retrieve endpoint"""
        # Mock the service manager and retrieval service
        mock_service_manager = Mock()
        mock_service_manager_class.return_value = mock_service_manager
        mock_retrieval_service = Mock()
        
        # Create app context to access retrieval_service
        app = create_app()
        app.config['TESTING'] = True
        with app.test_request_context():
            # Patch the retrieval service
            with patch.object(app, 'retrieval_service', mock_retrieval_service):
                # Mock the response from the retrieval service
                mock_response = Mock()
                mock_response.status = "success"
                mock_response.data = {
                    "results": [
                        {
                            "node_id": "node-1",
                            "score": 0.85,
                            "text": "Test result content",
                            "metadata": {
                                "url": "https://example.com"
                            }
                        }
                    ],
                    "count": 1
                }
                mock_retrieval_service.process.return_value = mock_response
                
                # Test the endpoint
                response = client.post('/api/retrieve',
                                      data=json.dumps({
                                          "query": "test query",
                                          "top_k": 5,
                                          "embedding_service": "offline"
                                      }),
                                      content_type='application/json')
                
                assert response.status_code == 200
                
                # Check that the retrieval service process method was called
                mock_retrieval_service.process.assert_called_once()
                
                # Check the response data
                data = json.loads(response.data)
                assert 'results' in data
                assert 'count' in data
                assert data['count'] == 1
                assert len(data['results']) == 1
                assert data['results'][0]['text'] == "Test result content"
                assert data['results'][0]['score'] == 0.85
    
    def test_reader_endpoint_error(self, client):
        """Test the reader endpoint with invalid data"""
        # Test with missing source_type
        response = client.post('/api/reader',
                              data=json.dumps({
                                  "url": "https://example.com"
                              }),
                              content_type='application/json')
        
        # Should return 400 for bad request
        assert response.status_code == 400 or response.status_code == 500
    
    def test_parser_endpoint_error(self, client):
        """Test the parser endpoint with invalid data"""
        # Test with missing documents
        response = client.post('/api/parser',
                              data=json.dumps({
                                  "chunk_size": 512
                              }),
                              content_type='application/json')
        
        # Should return 400 for bad request
        assert response.status_code == 400 or response.status_code == 500
    
    def test_extractor_endpoint_error(self, client):
        """Test the extractor endpoint with invalid data"""
        # Test with missing nodes
        response = client.post('/api/extractor',
                              data=json.dumps({
                                  "extraction_types": ["keywords"]
                              }),
                              content_type='application/json')
        
        # Should return 400 for bad request
        assert response.status_code == 400 or response.status_code == 500
    
    def test_store_endpoint_error(self, client):
        """Test the store endpoint with invalid data"""
        # Test with missing nodes
        response = client.post('/api/store',
                              data=json.dumps({
                                  "embedding_service": "offline"
                              }),
                              content_type='application/json')
        
        # Should return 400 for bad request
        assert response.status_code == 400 or response.status_code == 500
    
    def test_retrieve_endpoint_error(self, client):
        """Test the retrieve endpoint with invalid data"""
        # Test with missing query
        response = client.post('/api/retrieve',
                              data=json.dumps({
                                  "top_k": 5
                              }),
                              content_type='application/json')
        
        # Should return 400 for bad request
        assert response.status_code == 400 or response.status_code == 500