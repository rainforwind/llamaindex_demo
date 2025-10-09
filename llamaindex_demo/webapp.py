"""
Web application for testing LlamaIndex services through a browser interface
"""

import os
import tempfile
from flask import Flask, request, render_template, jsonify, send_from_directory
from flask_cors import CORS

from .services.service_manager import ServiceManager
from .services.data_reader_service import DataReaderService
from .services.document_parser_service import DocumentParserService
from .services.info_extraction_service import InfoExtractionService
from .services.retrieval_service import RetrievalService


def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    CORS(app)
    
    # Create uploads directory if it doesn't exist
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'uploads')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize service manager
    service_manager = ServiceManager()
    
    # Keep track of the latest processed nodes for querying
    app.latest_nodes = []
    app.retrieval_service = service_manager.get_service("retrieval")
    
    @app.route('/')
    def index():
        """Render the main page"""
        return render_template('index.html')
    
    @app.route('/api')
    def api_docs():
        """API Documentation"""
        return jsonify({
            "message": "LlamaIndex Demo API",
            "documentation": "/docs/api.md",
            "endpoints": {
                "atomic_services": {
                    "reader": {
                        "method": "POST",
                        "path": "/api/reader",
                        "description": "Read data from various sources"
                    },
                    "parser": {
                        "method": "POST",
                        "path": "/api/parser",
                        "description": "Parse documents into nodes"
                    },
                    "extractor": {
                        "method": "POST",
                        "path": "/api/extractor",
                        "description": "Extract information from nodes"
                    },
                    "store": {
                        "method": "POST",
                        "path": "/api/store",
                        "description": "Store nodes in the retrieval system"
                    },
                    "retrieve": {
                        "method": "POST",
                        "path": "/api/retrieve",
                        "description": "Retrieve relevant nodes based on query"
                    }
                },
                "pipeline_services": {
                    "upload": {
                        "method": "POST",
                        "path": "/api/upload",
                        "description": "Upload and process a file"
                    },
                    "process_text": {
                        "method": "POST",
                        "path": "/api/process",
                        "description": "Process text input"
                    },
                    "process_web": {
                        "method": "POST",
                        "path": "/api/process_web",
                        "description": "Process web URL content"
                    },
                    "query": {
                        "method": "POST",
                        "path": "/api/query",
                        "description": "Query the knowledge base"
                    }
                }
            }
        })
    
    # Atomic service APIs
    @app.route('/api/reader', methods=['POST'])
    def api_reader():
        """
        Atomic API for Data Reading Service
        Request Body:
        {
            "source_type": "file" | "web" | "directory",
            "source_path": "/path/to/file",  # Required for file type
            "url": "https://example.com",    # Required for web type
            "directory_path": "/path/to/dir" # Required for directory type
        }
        """
        try:
            data = request.get_json()
            service = service_manager.get_service("data_reader")
            response = service.process(data)
            
            if response.status == "error":
                return jsonify({"error": response.error_message}), 400
            
            return jsonify(response.data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/api/parser', methods=['POST'])
    def api_parser():
        """
        Atomic API for Document Parsing Service
        Request Body:
        {
            "documents": [...],      # Array of serialized documents
            "chunk_size": 512,       # Optional
            "chunk_overlap": 50,     # Optional
            "parser_type": "sentence" # Optional
        }
        """
        try:
            data = request.get_json()
            service = service_manager.get_service("document_parser")
            response = service.process(data)
            
            if response.status == "error":
                return jsonify({"error": response.error_message}), 400
            
            return jsonify(response.data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/api/extractor', methods=['POST'])
    def api_extractor():
        """
        Atomic API for Information Extraction Service
        Request Body:
        {
            "nodes": [...],  # Array of serialized nodes
            "extraction_types": ["keywords", "entities", "summary"]  # Optional
        }
        """
        try:
            data = request.get_json()
            service = service_manager.get_service("info_extraction")
            response = service.process(data)
            
            if response.status == "error":
                return jsonify({"error": response.error_message}), 400
            
            return jsonify(response.data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/api/store', methods=['POST'])
    def api_store():
        """
        Atomic API for Storage Service
        Request Body:
        {
            "nodes": [...],  # Array of serialized nodes
            "embedding_service": "offline" | "alibaba",  # Optional
            "alibaba_api_key": "your-api-key"  # Required if embedding_service is "alibaba"
        }
        """
        try:
            data = request.get_json()
            # Store nodes in retrieval service for later queries
            response = app.retrieval_service.process(data)
            
            if response.status == "error":
                return jsonify({"error": response.error_message}), 400
            
            return jsonify({"message": "Nodes stored successfully"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/api/retrieve', methods=['POST'])
    def api_retrieve():
        """
        Atomic API for Retrieval Service
        Request Body:
        {
            "query": "Your search query",
            "top_k": 5,  # Optional
            "embedding_service": "offline" | "alibaba",  # Optional
            "alibaba_api_key": "your-api-key"  # Required if embedding_service is "alibaba"
        }
        """
        try:
            data = request.get_json()
            # Use retrieval service to search
            response = app.retrieval_service.process(data)
            
            if response.status == "error":
                return jsonify({"error": response.error_message}), 400
            
            return jsonify(response.data)
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/api/upload', methods=['POST'])
    def upload_file():
        """Handle file upload"""
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file:
            # Save file temporarily
            temp_dir = tempfile.mkdtemp()
            file_path = os.path.join(temp_dir, file.filename)
            file.save(file_path)
            
            try:
                # Get pipeline configuration from request
                pipeline_config = request.form.get('pipeline_config')
                if pipeline_config:
                    import json
                    pipeline_config = json.loads(pipeline_config)
                else:
                    # Default pipeline configuration
                    pipeline_config = {
                        "reader": True,
                        "parser": True,
                        "extractor": True
                    }
                
                # Process file through services
                result = _process_file(file_path, pipeline_config, app)
                
                # Store nodes for future queries (convert to serializable format)
                if 'nodes' in result:
                    app.latest_nodes = _serialize_nodes(result['nodes'])
                
                return jsonify(result)
            except Exception as e:
                return jsonify({'error': str(e)}), 500
            finally:
                # Clean up temporary file
                os.unlink(file_path)
                os.rmdir(temp_dir)
        
        return jsonify({'error': 'Invalid file'}), 400
    
    @app.route('/api/process', methods=['POST'])
    def process_text():
        """Process text input"""
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        try:
            # Get pipeline configuration
            pipeline_config = data.get('pipeline_config', {
                "reader": True,
                "parser": True,
                "extractor": True
            })
            
            # Process text through services
            result = _process_text(text, pipeline_config, app)
            
            # Store nodes for future queries (convert to serializable format)
            if 'nodes' in result:
                app.latest_nodes = _serialize_nodes(result['nodes'])
            
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/process_web', methods=['POST'])
    def process_web():
        """Process web URL input"""
        data = request.get_json()
        url = data.get('url', '')
        
        if not url:
            return jsonify({'error': 'No URL provided'}), 400
        
        try:
            # Get pipeline configuration
            pipeline_config = data.get('pipeline_config', {
                "reader": True,
                "parser": True,
                "extractor": True
            })
            
            # Process web URL through services
            result = _process_web(url, pipeline_config, app)
            
            # Store nodes for future queries (convert to serializable format)
            if 'nodes' in result:
                app.latest_nodes = _serialize_nodes(result['nodes'])
            
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    def _serialize_nodes(nodes):
        """Convert nodes to JSON serializable format"""
        serialized_nodes = []
        for node in nodes:
            try:
                serialized_node = {
                    'id_': getattr(node, 'node_id', None),
                    'text': getattr(node, 'text', ''),
                    'metadata': getattr(node, 'metadata', {}),
                }
                
                # Handle optional attributes safely
                if hasattr(node, 'embedding') and node.embedding is not None:
                    try:
                        serialized_node['embedding'] = node.embedding.tolist() if hasattr(node.embedding, 'tolist') else list(node.embedding)
                    except Exception:
                        serialized_node['embedding'] = None
                        
                if hasattr(node, 'excluded_embed_metadata_keys'):
                    try:
                        serialized_node['excluded_embed_metadata_keys'] = list(node.excluded_embed_metadata_keys)
                    except Exception:
                        serialized_node['excluded_embed_metadata_keys'] = []
                    
                if hasattr(node, 'excluded_llm_metadata_keys'):
                    try:
                        serialized_node['excluded_llm_metadata_keys'] = list(node.excluded_llm_metadata_keys)
                    except Exception:
                        serialized_node['excluded_llm_metadata_keys'] = []
                    
                if hasattr(node, 'relationships'):
                    try:
                        serialized_node['relationships'] = {str(k): str(v.node_id) for k, v in node.relationships.items()} if node.relationships else {}
                    except Exception:
                        serialized_node['relationships'] = {}
                
                serialized_nodes.append(serialized_node)
            except Exception as e:
                # If we can't serialize a node, create a minimal representation
                serialized_nodes.append({
                    'id_': str(getattr(node, 'node_id', 'unknown')),
                    'text': str(getattr(node, 'text', '')[:100] + '...') if len(getattr(node, 'text', '')) > 100 else str(getattr(node, 'text', '')),
                    'metadata': str(getattr(node, 'metadata', {})),
                    'error': f'Failed to serialize node: {str(e)}'
                })
                
        return serialized_nodes
    
    def _deserialize_nodes(serialized_nodes):
        """Convert serialized nodes back to node objects"""
        from llama_index.core.schema import TextNode
        nodes = []
        for serialized_node in serialized_nodes:
            try:
                # Make sure we have the required fields
                node_id = serialized_node.get('id_', None)
                text = serialized_node.get('text', '')
                metadata = serialized_node.get('metadata', {})
                
                # Generate a node ID if none exists
                if node_id is None:
                    import uuid
                    node_id = str(uuid.uuid4())
                
                node = TextNode(
                    id_=node_id,
                    text=text,
                    metadata=metadata
                )
                nodes.append(node)
            except Exception as e:
                # Log the error but continue with other nodes
                print(f"Error deserializing node: {e}")
                pass
        return nodes
    
    def _process_file(file_path, pipeline_config, app):
        """Process a file through configurable services"""
        # Initialize pipeline data to track intermediate results
        pipeline_data = {
            "steps": []
        }
        
        step_counter = 1
        
        # 1. Data Reading Service (optional)
        documents = None
        if pipeline_config.get("reader", True):
            step_data = {
                "step": step_counter,
                "name": "Data Reading",
                "input": {"source_type": "file", "source_path": file_path},
                "output": None,
                "error": None
            }
            
            data_reader = service_manager.get_service("data_reader")
            read_response = data_reader.process({
                "source_type": "file",
                "source_path": file_path
            })
            
            if read_response.status == "error":
                step_data["error"] = f"Error reading file: {read_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            documents = read_response.data["documents"]
            step_data["output"] = {
                "document_count": len(documents),
                "documents": [{"doc_id": i, "text": doc.text[:200] + "..." if len(doc.text) > 200 else doc.text, "metadata": doc.metadata} for i, doc in enumerate(documents)]
            }
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # If we didn't read documents, create a simple one from the file
        if documents is None:
            from llama_index.core.schema import Document
            documents = [Document(text=f"Content from {file_path}", metadata={"file_path": file_path})]
        
        nodes = None
        # 2. Document Parsing Service (optional)
        if pipeline_config.get("parser", True):
            step_data = {
                "step": step_counter,
                "name": "Document Parsing",
                "input": {
                    "document_count": len(documents), 
                    "chunk_size": 512, 
                    "chunk_overlap": 50,
                    "parser_type": pipeline_config.get("parser_type", "sentence")
                },
                "output": None,
                "error": None
            }
            
            parser = service_manager.get_service("document_parser")
            parse_response = parser.process({
                "documents": documents,
                "chunk_size": 512,
                "chunk_overlap": 50,
                "parser_type": pipeline_config.get("parser_type", "sentence")
            })
            
            if parse_response.status == "error":
                step_data["error"] = f"Error parsing documents: {parse_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            nodes = parse_response.data["nodes"]
            step_data["output"] = {
                "node_count": len(nodes),
                "nodes": [{"node_id": node.node_id, "text": node.text[:100] + "..." if len(node.text) > 100 else node.text} for node in nodes[:5]]  # Show first 5 nodes
            }
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # If we didn't parse nodes, create simple nodes from documents
        if nodes is None:
            from llama_index.core.schema import TextNode
            nodes = [TextNode(text=doc.text, metadata=doc.metadata) for doc in documents]
        
        extracted_info = None
        # 3. Information Extraction Service (optional)
        if pipeline_config.get("extractor", True):
            step_data = {
                "step": step_counter,
                "name": "Information Extraction",
                "input": {"node_count": len(nodes), "extraction_types": ["keywords", "entities", "summary"]},
                "output": None,
                "error": None
            }
            
            extractor = service_manager.get_service("info_extraction")
            extract_response = extractor.process({
                "nodes": nodes,
                "extraction_types": ["keywords", "entities", "summary"]
            })
            
            if extract_response.status == "error":
                step_data["error"] = f"Error extracting information: {extract_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            extracted_info = extract_response.data
            step_data["output"] = extracted_info
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # 4. Store nodes in retrieval service for later queries
        # Pass embedding service configuration
        embedding_config = {
            "embedding_service": pipeline_config.get("embedding_service", "offline"),
            "alibaba_api_key": pipeline_config.get("alibaba_api_key")
        }
        
        app.retrieval_service.process({
            "nodes": nodes,
            **embedding_config
        })
        
        # Return serialized nodes to avoid JSON serialization issues
        serialized_nodes = _serialize_nodes(nodes)
        
        result = {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes) if nodes else 0,
            "nodes": serialized_nodes,  # Include serialized nodes for query functionality
            "pipeline_data": pipeline_data  # Include pipeline data for UI
        }
        
        # Add extracted info if we performed extraction
        if extracted_info:
            result["extracted_info"] = extracted_info
            
        return result
    
    def _process_text(text, pipeline_config, app):
        """Process text through configurable services"""
        # Initialize pipeline data to track intermediate results
        pipeline_data = {
            "steps": []
        }
        
        step_counter = 1
        
        # Create document from text
        documents = [Document(text=text)]
        
        nodes = None
        # 1. Document Parsing Service (optional)
        if pipeline_config.get("parser", True):
            step_data = {
                "step": step_counter,
                "name": "Document Parsing",
                "input": {
                    "document_count": len(documents), 
                    "chunk_size": 512, 
                    "chunk_overlap": 50,
                    "parser_type": pipeline_config.get("parser_type", "sentence")
                },
                "output": None,
                "error": None
            }
            
            parser = service_manager.get_service("document_parser")
            parse_response = parser.process({
                "documents": documents,
                "chunk_size": 512,
                "chunk_overlap": 50,
                "parser_type": pipeline_config.get("parser_type", "sentence")
            })
            
            if parse_response.status == "error":
                step_data["error"] = f"Error parsing documents: {parse_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            nodes = parse_response.data["nodes"]
            step_data["output"] = {
                "node_count": len(nodes),
                "nodes": [{"node_id": node.node_id, "text": node.text[:100] + "..." if len(node.text) > 100 else node.text} for node in nodes[:5]]  # Show first 5 nodes
            }
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # If we didn't parse nodes, create simple nodes from documents
        if nodes is None:
            from llama_index.core.schema import TextNode
            nodes = [TextNode(text=doc.text, metadata=doc.metadata) for doc in documents]
        
        extracted_info = None
        # 2. Information Extraction Service (optional)
        if pipeline_config.get("extractor", True):
            step_data = {
                "step": step_counter,
                "name": "Information Extraction",
                "input": {"node_count": len(nodes), "extraction_types": ["keywords", "entities", "summary"]},
                "output": None,
                "error": None
            }
            
            extractor = service_manager.get_service("info_extraction")
            extract_response = extractor.process({
                "nodes": nodes,
                "extraction_types": ["keywords", "entities", "summary"]
            })
            
            if extract_response.status == "error":
                step_data["error"] = f"Error extracting information: {extract_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            extracted_info = extract_response.data
            step_data["output"] = extracted_info
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # 3. Store nodes in retrieval service for later queries
        # Pass embedding service configuration
        embedding_config = {
            "embedding_service": pipeline_config.get("embedding_service", "offline"),
            "alibaba_api_key": pipeline_config.get("alibaba_api_key")
        }
        
        app.retrieval_service.process({
            "nodes": nodes,
            **embedding_config
        })
        
        # Return serialized nodes to avoid JSON serialization issues
        serialized_nodes = _serialize_nodes(nodes)
        
        result = {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes) if nodes else 0,
            "nodes": serialized_nodes,  # Include serialized nodes for query functionality
            "pipeline_data": pipeline_data  # Include pipeline data for UI
        }
        
        # Add extracted info if we performed extraction
        if extracted_info:
            result["extracted_info"] = extracted_info
            
        return result
    
    def _process_web(url, pipeline_config, app):
        """Process web URL through configurable services"""
        # Initialize pipeline data to track intermediate results
        pipeline_data = {
            "steps": []
        }
        
        step_counter = 1
        
        # 1. Data Reading Service (optional)
        documents = None
        if pipeline_config.get("reader", True):
            step_data = {
                "step": step_counter,
                "name": "Data Reading",
                "input": {"source_type": "web", "url": url},
                "output": None,
                "error": None
            }
            
            data_reader = service_manager.get_service("data_reader")
            read_response = data_reader.process({
                "source_type": "web",
                "url": url
            })
            
            if read_response.status == "error":
                step_data["error"] = f"Error reading URL: {read_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            documents = read_response.data["documents"]
            step_data["output"] = {
                "document_count": len(documents),
                "documents": [{"doc_id": i, "text": doc.text[:200] + "..." if len(doc.text) > 200 else doc.text, "metadata": doc.metadata} for i, doc in enumerate(documents)]
            }
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # If we didn't read documents, create a simple one from the URL
        if documents is None:
            from llama_index.core.schema import Document
            documents = [Document(text=f"Content from {url}", metadata={"url": url})]
        
        nodes = None
        # 2. Document Parsing Service (optional)
        if pipeline_config.get("parser", True):
            step_data = {
                "step": step_counter,
                "name": "Document Parsing",
                "input": {
                    "document_count": len(documents), 
                    "chunk_size": 512, 
                    "chunk_overlap": 50,
                    "parser_type": pipeline_config.get("parser_type", "sentence")
                },
                "output": None,
                "error": None
            }
            
            parser = service_manager.get_service("document_parser")
            parse_response = parser.process({
                "documents": documents,
                "chunk_size": 512,
                "chunk_overlap": 50,
                "parser_type": pipeline_config.get("parser_type", "sentence")
            })
            
            if parse_response.status == "error":
                step_data["error"] = f"Error parsing documents: {parse_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            nodes = parse_response.data["nodes"]
            step_data["output"] = {
                "node_count": len(nodes),
                "nodes": [{"node_id": node.node_id, "text": node.text[:100] + "..." if len(node.text) > 100 else node.text} for node in nodes[:5]]  # Show first 5 nodes
            }
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # If we didn't parse nodes, create simple nodes from documents
        if nodes is None:
            from llama_index.core.schema import TextNode
            nodes = [TextNode(text=doc.text, metadata=doc.metadata) for doc in documents]
        
        extracted_info = None
        # 3. Information Extraction Service (optional)
        if pipeline_config.get("extractor", True):
            step_data = {
                "step": step_counter,
                "name": "Information Extraction",
                "input": {"node_count": len(nodes), "extraction_types": ["keywords", "entities", "summary"]},
                "output": None,
                "error": None
            }
            
            extractor = service_manager.get_service("info_extraction")
            extract_response = extractor.process({
                "nodes": nodes,
                "extraction_types": ["keywords", "entities", "summary"]
            })
            
            if extract_response.status == "error":
                step_data["error"] = f"Error extracting information: {extract_response.error_message}"
                pipeline_data["steps"].append(step_data)
                raise Exception(step_data["error"])
            
            extracted_info = extract_response.data
            step_data["output"] = extracted_info
            pipeline_data["steps"].append(step_data)
            step_counter += 1
        
        # 4. Store nodes in retrieval service for later queries
        # Pass embedding service configuration
        embedding_config = {
            "embedding_service": pipeline_config.get("embedding_service", "offline"),
            "alibaba_api_key": pipeline_config.get("alibaba_api_key")
        }
        
        app.retrieval_service.process({
            "nodes": nodes,
            **embedding_config
        })
        
        # Return serialized nodes to avoid JSON serialization issues
        serialized_nodes = _serialize_nodes(nodes)
        
        result = {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes) if nodes else 0,
            "nodes": serialized_nodes,  # Include serialized nodes for query functionality
            "pipeline_data": pipeline_data  # Include pipeline data for UI
        }
        
        # Add extracted info if we performed extraction
        if extracted_info:
            result["extracted_info"] = extracted_info
            
        return result
    
    @app.route('/api/query', methods=['POST'])
    def query_documents():
        """Query the processed documents"""
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        try:
            # Prepare embedding configuration
            embedding_config = {
                "embedding_service": data.get("embedding_service", "offline"),
                "alibaba_api_key": data.get("alibaba_api_key")
            }
            
            # Check if we have an index, if not, create one from latest nodes
            if not app.retrieval_service.has_index() and app.latest_nodes:
                # Convert serialized nodes back to node objects for indexing
                nodes = _deserialize_nodes(app.latest_nodes)
                if nodes:
                    # Create index with the nodes
                    index_response = app.retrieval_service.process({
                        "nodes": nodes,
                        **embedding_config
                    })
                    
                    # Check if index creation was successful
                    if index_response.status == "error":
                        return jsonify({'error': f"Failed to create index: {index_response.error_message}"}), 500
            
            # Use retrieval service to search
            retrieval_response = app.retrieval_service.process({
                "query": query,
                "top_k": 5,
                **embedding_config
            })
            
            if retrieval_response.status == "error":
                return jsonify({'error': retrieval_response.error_message}), 500
            
            results = retrieval_response.data["results"]
            return jsonify({
                "status": "success",
                "results": results
            })
        except Exception as e:
            return jsonify({'error': f"Unexpected error: {str(e)}"}), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)