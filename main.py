"""
Main application demonstrating the LlamaIndex services
"""

import os
import tempfile
from llamaindex_demo.services.service_manager import ServiceManager
from llama_index.core.schema import Document


def create_sample_data():
    """Create sample data for demonstration"""
    # Create a temporary file with sample text
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("""
        Artificial Intelligence (AI) is a branch of computer science that aims to create software or machines that exhibit human-like intelligence. 
        This can include learning from experience, understanding natural language, solving problems, and recognizing patterns.
        
        Machine Learning is a subset of AI that focuses on the development of algorithms that can learn and make predictions or decisions based on data.
        Deep Learning is a subset of Machine Learning that uses neural networks with multiple layers to analyze various factors of data.
        
        Natural Language Processing (NLP) is a field of AI that focuses on the interaction between computers and humans through natural language.
        It involves the development of algorithms that allow computers to understand, interpret, and generate human language.
        
        Contact us at info@example.com or visit our website at https://example.com for more information.
        """)
        return f.name


def main():
    """Main function demonstrating the services"""
    print("LlamaIndex Services Demo")
    print("=" * 30)
    
    # Create service manager
    manager = ServiceManager()
    
    # Create sample data
    sample_file = create_sample_data()
    
    try:
        # 1. Data Reading Service
        print("\n1. Reading data from file...")
        data_reader = manager.get_service("data_reader")
        read_response = data_reader.process({
            "source_type": "file",
            "source_path": sample_file
        })
        
        if read_response.status == "error":
            print(f"Error reading data: {read_response.error_message}")
            return
        
        documents = read_response.data["documents"]
        print(f"Successfully read {len(documents)} document(s)")
        
        # 2. Document Parsing Service
        print("\n2. Parsing documents...")
        parser = manager.get_service("document_parser")
        parse_response = parser.process({
            "documents": documents,
            "chunk_size": 100,
            "chunk_overlap": 20
        })
        
        if parse_response.status == "error":
            print(f"Error parsing documents: {parse_response.error_message}")
            return
        
        nodes = parse_response.data["nodes"]
        print(f"Successfully parsed into {len(nodes)} node(s)")
        
        # 3. Information Extraction Service
        print("\n3. Extracting information...")
        extractor = manager.get_service("info_extraction")
        extract_response = extractor.process({
            "nodes": nodes,
            "extraction_types": ["keywords", "entities", "summary"]
        })
        
        if extract_response.status == "error":
            print(f"Error extracting information: {extract_response.error_message}")
            return
        
        extracted_info = extract_response.data
        print("Extracted keywords:", extracted_info.get("keywords", []))
        print("Extracted entities:", extracted_info.get("entities", {}))
        print("Generated summary:", extracted_info.get("summary", ""))
        
        # 4. Retrieval Service
        print("\n4. Performing retrieval...")
        retriever = manager.get_service("retrieval")
        retrieval_response = retriever.process({
            "query": "What is machine learning?",
            "nodes": nodes,
            "top_k": 2
        })
        
        if retrieval_response.status == "error":
            print(f"Error during retrieval: {retrieval_response.error_message}")
            return
        
        results = retrieval_response.data["results"]
        print(f"Retrieved {len(results)} result(s):")
        for i, result in enumerate(results, 1):
            print(f"  {i}. Score: {result['score']:.4f}")
            print(f"     Text: {result['text'][:100]}...")
        
        print("\nDemo completed successfully!")
        
    finally:
        # Clean up
        os.unlink(sample_file)


if __name__ == "__main__":
    main()