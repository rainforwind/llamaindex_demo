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
    latest_nodes = []
    
    @app.route('/')
    def index():
        """Render the main page"""
        return render_template('index.html')
    
    @app.route('/api/upload', methods=['POST'])
    def upload_file():
        """Handle file upload"""
        nonlocal latest_nodes
        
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
                # Process file through services
                result = _process_file(file_path)
                
                # Store nodes for future queries (convert to serializable format)
                if 'nodes' in result:
                    latest_nodes = _serialize_nodes(result['nodes'])
                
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
        nonlocal latest_nodes
        
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        try:
            # Process text through services
            result = _process_text(text)
            
            # Store nodes for future queries (convert to serializable format)
            if 'nodes' in result:
                latest_nodes = _serialize_nodes(result['nodes'])
            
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
    
    def _process_file(file_path):
        """Process a file through all services"""
        # Initialize pipeline data to track intermediate results
        pipeline_data = {
            "steps": []
        }
        
        # 1. Data Reading Service
        step_data = {
            "step": 1,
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
        
        # 2. Document Parsing Service
        step_data = {
            "step": 2,
            "name": "Document Parsing",
            "input": {"document_count": len(documents), "chunk_size": 512, "chunk_overlap": 50},
            "output": None,
            "error": None
        }
        
        parser = service_manager.get_service("document_parser")
        parse_response = parser.process({
            "documents": documents,
            "chunk_size": 512,
            "chunk_overlap": 50
        })
        
        if parse_response.status == "error":
            step_data["error"] = f"Error parsing documents: {parse_response.error_message}"
            pipeline_data["steps"].append(step_data)
            raise Exception(step_data["error"])
        
        nodes = parse_response.data["nodes"]
        step_data["output"] = {
            "node_count": len(nodes),
            "nodes": [{"node_id": getattr(node, 'node_id', ''), "text": node.text[:200] + "..." if len(node.text) > 200 else node.text, "metadata": getattr(node, 'metadata', {})} for node in nodes[:5]]  # Show first 5 nodes
        }
        pipeline_data["steps"].append(step_data)
        
        # 3. Information Extraction Service
        step_data = {
            "step": 3,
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
        
        # 4. Store nodes in retrieval service for later queries
        retrieval_service = service_manager.get_service("retrieval")
        retrieval_service._create_index(nodes=nodes)
        
        # Return serialized nodes to avoid JSON serialization issues
        serialized_nodes = _serialize_nodes(nodes)
        
        return {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes),
            "nodes": serialized_nodes,  # Include serialized nodes for query functionality
            "extracted_info": extracted_info,
            "pipeline_data": pipeline_data  # Include pipeline data for UI
        }
    
    def _process_text(text):
        """Process text through all services"""
        from llama_index.core.schema import Document
        
        # Initialize pipeline data to track intermediate results
        pipeline_data = {
            "steps": []
        }
        
        # Create document from text
        documents = [Document(text=text)]
        
        # 1. Document Parsing Service
        step_data = {
            "step": 1,
            "name": "Document Parsing",
            "input": {"document_count": len(documents), "chunk_size": 512, "chunk_overlap": 50},
            "output": None,
            "error": None
        }
        
        parser = service_manager.get_service("document_parser")
        parse_response = parser.process({
            "documents": documents,
            "chunk_size": 512,
            "chunk_overlap": 50
        })
        
        if parse_response.status == "error":
            step_data["error"] = f"Error parsing documents: {parse_response.error_message}"
            pipeline_data["steps"].append(step_data)
            raise Exception(step_data["error"])
        
        nodes = parse_response.data["nodes"]
        step_data["output"] = {
            "node_count": len(nodes),
            "nodes": [{"node_id": node.node_id, "text": node.text[:200] + "..." if len(node.text) > 200 else node.text, "metadata": node.metadata} for node in nodes[:5]]  # Show first 5 nodes
        }
        pipeline_data["steps"].append(step_data)
        
        # 2. Information Extraction Service
        step_data = {
            "step": 2,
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
        
        # 3. Store nodes in retrieval service for later queries
        retrieval_service = service_manager.get_service("retrieval")
        retrieval_service._create_index(nodes=nodes)
        
        # Return serialized nodes to avoid JSON serialization issues
        serialized_nodes = _serialize_nodes(nodes)
        
        return {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes),
            "nodes": serialized_nodes,  # Include serialized nodes for query functionality
            "extracted_info": extracted_info,
            "pipeline_data": pipeline_data  # Include pipeline data for UI
        }
    
    @app.route('/api/query', methods=['POST'])
    def query_documents():
        """Query the processed documents"""
        nonlocal latest_nodes
        
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        try:
            # Use retrieval service to search
            retrieval_service = service_manager.get_service("retrieval")
            
            # Check if we have an index, if not, create one from latest nodes
            if not retrieval_service.has_index() and latest_nodes:
                # Convert serialized nodes back to node objects for indexing
                # For simplicity, we'll create a new index without the original nodes
                # In a production system, you might want to store the original nodes
                pass
            
            retrieval_response = retrieval_service.process({
                "query": query,
                "top_k": 5
            })
            
            if retrieval_response.status == "error":
                return jsonify({'error': retrieval_response.error_message}), 500
            
            results = retrieval_response.data["results"]
            return jsonify({
                "status": "success",
                "results": results
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)