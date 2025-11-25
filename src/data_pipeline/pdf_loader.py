"""
PDF Loader Module
Extracts text from PDF documents while preserving structure and metadata.
"""
import fitz  # PyMuPDF
from typing import List, Dict, Any
from pathlib import Path
import re


class PDFDocument:
    """Represents a loaded PDF document with metadata."""
    
    def __init__(self, doc_id: str, filepath: str):
        self.doc_id = doc_id
        self.filepath = filepath
        self.pages: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}
    
    def add_page(self, page_num: int, text: str, metadata: Dict[str, Any] = None):
        """Add a page to the document."""
        self.pages.append({
            'page_num': page_num,
            'text': text,
            'metadata': metadata or {}
        })
    
    def get_full_text(self) -> str:
        """Get the full text of the document."""
        return '\n\n'.join(page['text'] for page in self.pages)
    
    def __repr__(self):
        return f"PDFDocument(doc_id={self.doc_id}, pages={len(self.pages)})"


class PDFLoader:
    """Loads and processes PDF documents."""
    
    def __init__(self):
        self.documents: List[PDFDocument] = []
    
    def load_pdf(self, filepath: str, doc_id: str = None) -> PDFDocument:
        """
        Load a PDF file and extract text with metadata.
        
        Args:
            filepath: Path to the PDF file
            doc_id: Optional document ID (defaults to filename)
        
        Returns:
            PDFDocument object
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {filepath}")
        
        if doc_id is None:
            doc_id = path.stem
        
        doc = PDFDocument(doc_id=doc_id, filepath=str(path))
        
        # Open PDF with PyMuPDF
        pdf_doc = fitz.open(filepath)
        
        # Extract metadata
        doc.metadata = {
            'title': pdf_doc.metadata.get('title', ''),
            'author': pdf_doc.metadata.get('author', ''),
            'subject': pdf_doc.metadata.get('subject', ''),
            'page_count': len(pdf_doc)
        }
        
        # Extract text from each page
        for page_num in range(len(pdf_doc)):
            page = pdf_doc[page_num]
            text = page.get_text()
            
            # Detect section headers (simple heuristic based on font size)
            section_title = self._extract_section_title(page)
            
            page_metadata = {
                'section_title': section_title,
                'page_num': page_num + 1
            }
            
            doc.add_page(page_num + 1, text, page_metadata)
        
        pdf_doc.close()
        self.documents.append(doc)
        
        return doc
    
    def _extract_section_title(self, page) -> str:
        """
        Extract section title from page using font size heuristics.
        
        Args:
            page: PyMuPDF page object
        
        Returns:
            Section title or empty string
        """
        blocks = page.get_text("dict")["blocks"]
        
        # Look for large text at the top of the page
        for block in blocks[:3]:  # Check first 3 blocks
            if "lines" in block:
                for line in block["lines"]:
                    for span in line["spans"]:
                        # If font size > 14, likely a header
                        if span["size"] > 14:
                            text = span["text"].strip()
                            # Clean up common header patterns
                            text = re.sub(r'^\d+\.?\s*', '', text)  # Remove leading numbers
                            if len(text) > 5 and len(text) < 100:
                                return text
        
        return ""
    
    def load_directory(self, directory: str) -> List[PDFDocument]:
        """
        Load all PDF files from a directory.
        
        Args:
            directory: Path to directory containing PDFs
        
        Returns:
            List of PDFDocument objects
        """
        dir_path = Path(directory)
        if not dir_path.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        pdf_files = list(dir_path.glob("*.pdf"))
        
        if not pdf_files:
            raise ValueError(f"No PDF files found in {directory}")
        
        documents = []
        for pdf_file in pdf_files:
            doc = self.load_pdf(str(pdf_file))
            documents.append(doc)
        
        return documents
    
    def get_document_summary(self, doc: PDFDocument) -> str:
        """
        Generate a summary of the document for contextual embedding.
        
        Args:
            doc: PDFDocument object
        
        Returns:
            Summary string
        """
        title = doc.metadata.get('title', doc.doc_id)
        page_count = doc.metadata.get('page_count', len(doc.pages))
        
        # Extract first few sentences from first page
        first_page_text = doc.pages[0]['text'] if doc.pages else ""
        first_sentences = '. '.join(first_page_text.split('.')[:3]) + '.'
        
        summary = f"Document: {title}\n"
        summary += f"Pages: {page_count}\n"
        summary += f"Overview: {first_sentences[:200]}..."
        
        return summary


if __name__ == "__main__":
    # Test the loader
    loader = PDFLoader()
    docs = loader.load_directory("data/pdfs")
    
    for doc in docs:
        print(f"\n{doc}")
        print(f"Metadata: {doc.metadata}")
        print(f"Summary: {loader.get_document_summary(doc)[:200]}...")
        print(f"First page preview: {doc.pages[0]['text'][:200]}...")
