"""
Chunking Module
Implements various text chunking strategies for RAG.
"""
import tiktoken
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class Chunk:
    """Represents a text chunk with metadata."""
    chunk_id: str
    doc_id: str
    text: str
    metadata: Dict[str, Any]
    token_count: int = 0
    
    def __repr__(self):
        return f"Chunk(id={self.chunk_id}, tokens={self.token_count}, text_preview={self.text[:50]}...)"


class Chunker:
    """Handles text chunking with various strategies."""
    
    def __init__(self, chunk_size: int = 512, overlap: int = 50, encoding_name: str = "cl100k_base"):
        """
        Initialize chunker.
        
        Args:
            chunk_size: Target chunk size in tokens
            overlap: Number of overlapping tokens between chunks
            encoding_name: Tokenizer encoding name (for tiktoken)
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.encoding = tiktoken.get_encoding(encoding_name)
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.encoding.encode(text))
    
    def chunk_document(self, doc, strategy: str = "fixed") -> List[Chunk]:
        """
        Chunk a document using the specified strategy.
        
        Args:
            doc: PDFDocument object
            strategy: Chunking strategy ('fixed', 'semantic', 'contextual')
        
        Returns:
            List of Chunk objects
        """
        if strategy == "fixed":
            return self._chunk_fixed_size(doc)
        elif strategy == "semantic":
            return self._chunk_semantic(doc)
        elif strategy == "contextual":
            return self._chunk_contextual(doc)
        else:
            raise ValueError(f"Unknown chunking strategy: {strategy}")
    
    def _chunk_fixed_size(self, doc) -> List[Chunk]:
        """
        Chunk document into fixed-size chunks with overlap.
        
        Args:
            doc: PDFDocument object
        
        Returns:
            List of Chunk objects
        """
        chunks = []
        full_text = doc.get_full_text()
        
        # Tokenize the full text
        tokens = self.encoding.encode(full_text)
        
        chunk_idx = 0
        start_idx = 0
        
        while start_idx < len(tokens):
            # Get chunk tokens
            end_idx = min(start_idx + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start_idx:end_idx]
            
            # Decode back to text
            chunk_text = self.encoding.decode(chunk_tokens)
            
            # Create chunk
            chunk = Chunk(
                chunk_id=f"{doc.doc_id}_chunk_{chunk_idx}",
                doc_id=doc.doc_id,
                text=chunk_text,
                metadata={
                    'strategy': 'fixed',
                    'chunk_index': chunk_idx,
                    'start_token': start_idx,
                    'end_token': end_idx
                },
                token_count=len(chunk_tokens)
            )
            
            chunks.append(chunk)
            
            # Move to next chunk with overlap
            start_idx += (self.chunk_size - self.overlap)
            chunk_idx += 1
        
        return chunks
    
    def _chunk_semantic(self, doc) -> List[Chunk]:
        """
        Chunk document by semantic boundaries (paragraphs/sections).
        
        Args:
            doc: PDFDocument object
        
        Returns:
            List of Chunk objects
        """
        chunks = []
        chunk_idx = 0
        
        for page in doc.pages:
            # Split by double newlines (paragraphs)
            paragraphs = page['text'].split('\n\n')
            
            current_chunk_text = ""
            current_tokens = 0
            
            for para in paragraphs:
                para = para.strip()
                if not para:
                    continue
                
                para_tokens = self.count_tokens(para)
                
                # If adding this paragraph exceeds chunk size, save current chunk
                if current_tokens + para_tokens > self.chunk_size and current_chunk_text:
                    chunk = Chunk(
                        chunk_id=f"{doc.doc_id}_chunk_{chunk_idx}",
                        doc_id=doc.doc_id,
                        text=current_chunk_text.strip(),
                        metadata={
                            'strategy': 'semantic',
                            'chunk_index': chunk_idx,
                            'page_num': page['page_num'],
                            'section_title': page['metadata'].get('section_title', '')
                        },
                        token_count=current_tokens
                    )
                    chunks.append(chunk)
                    chunk_idx += 1
                    
                    # Start new chunk with overlap (last paragraph)
                    current_chunk_text = para + "\n\n"
                    current_tokens = para_tokens
                else:
                    current_chunk_text += para + "\n\n"
                    current_tokens += para_tokens
            
            # Add remaining text as chunk
            if current_chunk_text.strip():
                chunk = Chunk(
                    chunk_id=f"{doc.doc_id}_chunk_{chunk_idx}",
                    doc_id=doc.doc_id,
                    text=current_chunk_text.strip(),
                    metadata={
                        'strategy': 'semantic',
                        'chunk_index': chunk_idx,
                        'page_num': page['page_num'],
                        'section_title': page['metadata'].get('section_title', '')
                    },
                    token_count=current_tokens
                )
                chunks.append(chunk)
                chunk_idx += 1
        
        return chunks
    
    def _chunk_contextual(self, doc) -> List[Chunk]:
        """
        Chunk document with added context prefix (section/chapter info).
        
        Args:
            doc: PDFDocument object
        
        Returns:
            List of Chunk objects
        """
        # Use semantic chunking as base
        base_chunks = self._chunk_semantic(doc)
        
        # Add context prefix to each chunk
        contextual_chunks = []
        for chunk in base_chunks:
            section_title = chunk.metadata.get('section_title', '')
            page_num = chunk.metadata.get('page_num', '')
            
            # Create context prefix
            context_prefix = ""
            if section_title:
                context_prefix += f"[Section: {section_title}] "
            if page_num:
                context_prefix += f"[Page: {page_num}] "
            
            # Add context to chunk text
            contextual_text = context_prefix + chunk.text
            
            contextual_chunk = Chunk(
                chunk_id=chunk.chunk_id,
                doc_id=chunk.doc_id,
                text=contextual_text,
                metadata={
                    **chunk.metadata,
                    'strategy': 'contextual',
                    'has_context_prefix': True
                },
                token_count=self.count_tokens(contextual_text)
            )
            
            contextual_chunks.append(contextual_chunk)
        
        return contextual_chunks


if __name__ == "__main__":
    # Test the chunker
    from pdf_loader import PDFLoader
    
    loader = PDFLoader()
    docs = loader.load_directory("data/pdfs")
    
    chunker = Chunker(chunk_size=512, overlap=50)
    
    for doc in docs:
        print(f"\n{'='*60}")
        print(f"Document: {doc.doc_id}")
        print(f"{'='*60}")
        
        for strategy in ['fixed', 'semantic', 'contextual']:
            chunks = chunker.chunk_document(doc, strategy=strategy)
            print(f"\n{strategy.upper()} strategy: {len(chunks)} chunks")
            print(f"First chunk: {chunks[0]}")
            print(f"Preview: {chunks[0].text[:150]}...")
