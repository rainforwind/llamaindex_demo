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
            serialized_nodes.append({
                'id_': node.node_id,
                'text': node.text,
                'metadata': node.metadata,
                'embedding': node.embedding.tolist() if node.embedding is not None else None,
                'excluded_embed_metadata_keys': node.excluded_embed_metadata_keys,
                'excluded_llm_metadata_keys': node.excluded_llm_metadata_keys,
                'relationships': {k.name: v.node_id for k, v in node.relationships.items()} if node.relationships else {},
            })
        return serialized_nodes
    
    def _process_file(file_path):
        """Process a file through all services"""
        # 1. Data Reading Service
        data_reader = service_manager.get_service("data_reader")
        read_response = data_reader.process({
            "source_type": "file",
            "source_path": file_path
        })
        
        if read_response.status == "error":
            raise Exception(f"Error reading file: {read_response.error_message}")
        
        documents = read_response.data["documents"]
        
        # 2. Document Parsing Service
        parser = service_manager.get_service("document_parser")
        parse_response = parser.process({
            "documents": documents,
            "chunk_size": 512,
            "chunk_overlap": 50
        })
        
        if parse_response.status == "error":
            raise Exception(f"Error parsing documents: {parse_response.error_message}")
        
        nodes = parse_response.data["nodes"]
        
        # 3. Information Extraction Service
        extractor = service_manager.get_service("info_extraction")
        extract_response = extractor.process({
            "nodes": nodes,
            "extraction_types": ["keywords", "entities", "summary"]
        })
        
        if extract_response.status == "error":
            raise Exception(f"Error extracting information: {extract_response.error_message}")
        
        extracted_info = extract_response.data
        
        # 4. Store nodes in retrieval service for later queries
        retrieval_service = service_manager.get_service("retrieval")
        retrieval_service._create_index(nodes=nodes)
        
        return {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes),
            "nodes": nodes,  # Include nodes for query functionality
            "extracted_info": extracted_info
        }
    
    def _process_text(text):
        """Process text through all services"""
        from llama_index.core.schema import Document
        
        # Create document from text
        documents = [Document(text=text)]
        
        # 1. Document Parsing Service
        parser = service_manager.get_service("document_parser")
        parse_response = parser.process({
            "documents": documents,
            "chunk_size": 512,
            "chunk_overlap": 50
        })
        
        if parse_response.status == "error":
            raise Exception(f"Error parsing documents: {parse_response.error_message}")
        
        nodes = parse_response.data["nodes"]
        
        # 2. Information Extraction Service
        extractor = service_manager.get_service("info_extraction")
        extract_response = extractor.process({
            "nodes": nodes,
            "extraction_types": ["keywords", "entities", "summary"]
        })
        
        if extract_response.status == "error":
            raise Exception(f"Error extracting information: {extract_response.error_message}")
        
        extracted_info = extract_response.data
        
        # 3. Store nodes in retrieval service for later queries
        retrieval_service = service_manager.get_service("retrieval")
        retrieval_service._create_index(nodes=nodes)
        
        return {
            "status": "success",
            "document_count": len(documents),
            "node_count": len(nodes),
            "nodes": nodes,  # Include nodes for query functionality
            "extracted_info": extracted_info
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
    app.run(debug=True, host='0.0.0.0', port=5001)