#!/usr/bin/env python3
"""
Test script to check PDF support in the current setup
"""

import tempfile
import os
from pathlib import Path

try:
    from llama_index.core import SimpleDirectoryReader
    from llama_index.core.schema import Document
    print("✓ LlamaIndex core components imported successfully")
except ImportError as e:
    print(f"✗ Failed to import LlamaIndex core components: {e}")
    exit(1)

def create_sample_pdf():
    """Create a sample PDF file for testing"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create a temporary PDF file
        temp_dir = tempfile.mkdtemp()
        pdf_path = os.path.join(temp_dir, "sample.pdf")
        
        # Create a simple PDF with ReportLab
        c = canvas.Canvas(pdf_path, pagesize=letter)
        c.setFont("Helvetica", 12)
        
        # Add some text content
        c.drawString(100, 750, "This is a sample PDF document")
        c.drawString(100, 730, "Created for testing PDF support in LlamaIndex")
        c.drawString(100, 710, "")
        c.drawString(100, 690, "Section 1: Introduction")
        c.drawString(100, 670, "PDF processing is an important feature for document analysis.")
        c.drawString(100, 650, "")
        c.drawString(100, 630, "Section 2: Content")
        c.drawString(100, 610, "This document contains sample text to test PDF parsing.")
        c.drawString(100, 590, "We can test extraction of text, keywords, and other elements.")
        c.drawString(100, 570, "")
        c.drawString(100, 550, "Section 3: Conclusion")
        c.drawString(100, 530, "This concludes our sample PDF document.")
        
        c.save()
        
        return pdf_path
    except ImportError:
        print("ReportLab not available, creating a simple text-based PDF alternative")
        # If ReportLab is not available, let's just return None
        # and suggest manual testing with a real PDF
        return None

def test_pdf_reading(pdf_path):
    """Test reading PDF file with LlamaIndex"""
    try:
        # Try to read the PDF file
        reader = SimpleDirectoryReader(input_files=[pdf_path])
        documents = reader.load_data()
        
        print(f"✓ Successfully read PDF file: {pdf_path}")
        print(f"✓ Number of documents extracted: {len(documents)}")
        
        if documents:
            print("✓ Sample content from first document:")
            print(f"  First 200 characters: {documents[0].text[:200]}...")
            
            # Check if the content seems reasonable
            if len(documents[0].text.strip()) > 0:
                print("✓ PDF content extraction appears to be working correctly")
                return True
            else:
                print("✗ PDF content extraction returned empty text")
                return False
        else:
            print("✗ No documents were extracted from the PDF")
            return False
            
    except Exception as e:
        print(f"✗ Error reading PDF file: {e}")
        return False

def main():
    print("Testing PDF support in LlamaIndex setup...")
    print("=" * 50)
    
    # Test PDF reading
    pdf_path = create_sample_pdf()
    
    if pdf_path:
        print(f"Created sample PDF: {pdf_path}")
        success = test_pdf_reading(pdf_path)
        
        # Clean up
        try:
            os.unlink(pdf_path)
            os.rmdir(os.path.dirname(pdf_path))
        except:
            pass
            
        if success:
            print("\n✓ PDF support is working correctly!")
        else:
            print("\n✗ PDF support has issues!")
    else:
        print("Could not create sample PDF automatically.")
        print("To test PDF support manually:")
        print("1. Prepare a PDF file")
        print("2. Use the web interface at http://localhost:5000")
        print("3. Try uploading your PDF file using the 'Choose File' button")
        print("4. Check if the content is properly extracted and processed")

if __name__ == "__main__":
    main()