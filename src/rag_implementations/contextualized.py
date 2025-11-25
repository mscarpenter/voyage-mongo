"""
Contextualized RAG Implementation
RAG using voyage-context-3 with document-level context.
"""
import voyageai
from typing import List, Dict, Any
import os
from tqdm import tqdm
import time
from collections import defaultdict

from .vector_store import VectorStore


class ContextualizedRAG:
    """Contextualized RAG implementation using voyage-context-3."""
    
    def __init__(self, api_key: str = None):
        """
        Initialize Contextualized RAG.
        
        Args:
            api_key: Voyage AI API key
        """
        self.api_key = api_key or os.getenv('VOYAGE_API_KEY')
        if not self.api_key:
            raise ValueError("Voyage AI API key not provided")
        
        self.client = voyageai.Client(api_key=self.api_key)
        self.model = "voyage-3"  # Updated to voyage-3 (latest series 3)
        self.vector_store = VectorStore()
        self.collection_name = "contextualized_vectors"
        
        # Create collection
        self.vector_store.create_collection(self.collection_name, vector_dimension=1024)
        
        # Metrics tracking
        self.total_tokens = 0
        self.total_api_calls = 0
        self.total_time = 0
    
    def _group_chunks_by_document(self, chunks: List[Any]) -> Dict[str, List[Any]]:
        """Group chunks by document ID."""
        grouped = defaultdict(list)
        for chunk in chunks:
            grouped[chunk.doc_id].append(chunk)
        return dict(grouped)
    
    def _create_document_context(self, doc_id: str, chunks: List[Any]) -> str:
        """
        Create document-level context string.
        
        Args:
            doc_id: Document ID
            chunks: List of chunks from this document
        
        Returns:
            Context string
        """
        # Get metadata from first chunk
        first_chunk = chunks[0]
        metadata = first_chunk.metadata
        
        # Build context
        context_parts = [f"Document: {doc_id}"]
        
        # Add section info if available
        section = metadata.get('section_title', '')
        if section:
            context_parts.append(f"Section: {section}")
        
        # Add document summary (first chunk preview)
        summary = chunks[0].text[:200].replace('\n', ' ')
        context_parts.append(f"Overview: {summary}...")
        
        return " | ".join(context_parts)
    
    def embed_chunks(self, chunks: List[Any]) -> List[List[float]]:
        """
        Generate contextual embeddings for chunks.
        
        Args:
            chunks: List of Chunk objects
        
        Returns:
            List of embedding vectors
        """
        print(f"\n🔄 Generating contextualized embeddings for {len(chunks)} chunks...")
        
        # Group chunks by document
        grouped_chunks = self._group_chunks_by_document(chunks)
        
        all_embeddings = []
        chunk_order = []  # Track original order
        
        # Process each document separately
        for doc_id, doc_chunks in tqdm(grouped_chunks.items(), desc="Processing documents"):
            # Create document context
            context = self._create_document_context(doc_id, doc_chunks)
            # Prepare texts
            texts = [chunk.text for chunk in doc_chunks]
            
            # Process chunks in small batches (size 1) to respect TPM limit
            doc_embeddings = []
            
            for i in range(0, len(texts), 1):
                batch_texts = texts[i:i+1]
                
                start_time = time.time()
                
                # Call Voyage AI API with robust retry logic
                max_retries = 5
                for attempt in range(max_retries):
                    try:
                        # Note: voyage-3 expects a list of chunks
                        # We prepend context to each chunk for contextualized embedding
                        contextualized_texts = [f"{context}\n\n{text}" for text in batch_texts]
                        
                        result = self.client.embed(
                            texts=contextualized_texts,
                            model=self.model,
                            input_type="document"
                        )
                        break
                    except Exception as e:
                        error_msg = str(e)
                        print(f"\n⚠️  API Error (Attempt {attempt+1}/{max_retries}): {error_msg[:100]}...")
                        
                        if "RateLimitError" in error_msg or "429" in error_msg or "payment method" in error_msg:
                            wait_time = 60
                            print(f"⏳ Rate limit hit. Waiting {wait_time}s...")
                            time.sleep(wait_time)
                        else:
                            print(f"⚠️  Unexpected error. Retrying in 5s...")
                            time.sleep(5)
                else:
                    raise Exception("Max retries exceeded. Please check your Voyage AI account status.")
                
                # Extract embeddings
                doc_embeddings.extend(result.embeddings)
                
                # Mandatory delay for 3 RPM limit
                print("⏳ Waiting 20s to respect 3 RPM limit...")
                time.sleep(20)
            
            all_embeddings.extend(doc_embeddings)
            chunk_order.extend(doc_chunks)
            
            # Track tokens
            self.total_tokens += sum(chunk.token_count for chunk in doc_chunks)
        
        # Reorder embeddings to match original chunk order
        chunk_to_embedding = {chunk.chunk_id: emb for chunk, emb in zip(chunk_order, all_embeddings)}
        ordered_embeddings = [chunk_to_embedding[chunk.chunk_id] for chunk in chunks]
        
        print(f"✅ Generated {len(ordered_embeddings)} contextualized embeddings")
        print(f"   Documents processed: {len(grouped_chunks)}")
        print(f"   Total API calls: {self.total_api_calls}")
        print(f"   Total time: {self.total_time:.2f}s")
        
        return ordered_embeddings
    
    def index_documents(self, chunks: List[Any]):
        """
        Index document chunks into vector store with context.
        
        Args:
            chunks: List of Chunk objects
        """
        print(f"\n📚 Indexing {len(chunks)} chunks (Contextualized RAG)...")
        
        # Generate contextual embeddings
        embeddings = self.embed_chunks(chunks)
        
        # Insert into vector store
        self.vector_store.insert_embeddings(
            collection_name=self.collection_name,
            chunks=chunks,
            embeddings=embeddings
        )
        
        # Print stats
        stats = self.vector_store.get_collection_stats(self.collection_name)
        print(f"✅ Indexed {stats['count']} chunks with context")
    
    def query(self, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query the RAG system.
        
        Args:
            query_text: Query text
            top_k: Number of results to return
        
        Returns:
            List of matching chunks with scores
        """
        start_time = time.time()
        
        # Generate query embedding with retry logic
        max_retries = 5
        for attempt in range(max_retries):
            try:
                result = self.client.embed(
                    texts=[query_text],
                    model=self.model,
                    input_type="query"
                )
                break
            except Exception as e:
                error_msg = str(e)
                print(f"\n⚠️  Query API Error (Attempt {attempt+1}/{max_retries}): {error_msg[:100]}...")
                
                if "RateLimitError" in error_msg or "429" in error_msg or "payment method" in error_msg:
                    wait_time = 60
                    print(f"⏳ Rate limit hit. Waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print(f"⚠️  Unexpected error. Retrying in 5s...")
                    time.sleep(5)
        else:
            raise Exception("Max retries exceeded during query.")
        query_embedding = result.embeddings[0]
        
        # Search vector store
        results = self.vector_store.search(
            collection_name=self.collection_name,
            query_embedding=query_embedding,
            top_k=top_k
        )
        
        elapsed = time.time() - start_time
        
        # Add timing info
        for result in results:
            result['query_time'] = elapsed
        
        return results
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        return {
            'approach': 'contextualized',
            'model': self.model,
            'total_tokens': self.total_tokens,
            'total_api_calls': self.total_api_calls,
            'total_time': self.total_time,
            'avg_time_per_call': self.total_time / max(self.total_api_calls, 1)
        }
    
    def clear(self):
        """Clear the vector store."""
        self.vector_store.clear_collection(self.collection_name)
        self.total_tokens = 0
        self.total_api_calls = 0
        self.total_time = 0


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Test contextualized RAG
    from src.data_pipeline import PDFLoader, Chunker
    
    # Load documents
    loader = PDFLoader()
    docs = loader.load_directory("data/pdfs")
    
    # Chunk documents
    chunker = Chunker(chunk_size=512, overlap=50)
    all_chunks = []
    for doc in docs:
        chunks = chunker.chunk_document(doc, strategy="semantic")
        all_chunks.extend(chunks)
    
    print(f"Total chunks: {len(all_chunks)}")
    
    # Initialize and index
    rag = ContextualizedRAG()
    rag.index_documents(all_chunks[:10])  # Test with first 10 chunks
    
    # Test query
    results = rag.query("What is Spring Boot?", top_k=3)
    
    print("\n🔍 Query Results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Score: {result['score']:.4f}")
        print(f"   Chunk: {result['chunk_id']}")
        print(f"   Text: {result['text'][:100]}...")
    
    # Print metrics
    print(f"\n📊 Metrics: {rag.get_metrics()}")
