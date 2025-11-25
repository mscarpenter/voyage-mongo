"""
Baseline RAG Implementation
Traditional RAG using voyage-3-large without context.
"""
import voyageai
from typing import List, Dict, Any
import os
from tqdm import tqdm
import time

from .vector_store import VectorStore


class BaselineRAG:
    """Baseline RAG implementation using voyage-3-large."""
    
    def __init__(self, api_key: str = None):
        """
        Initialize Baseline RAG.
        
        Args:
            api_key: Voyage AI API key
        """
        self.api_key = api_key or os.getenv('VOYAGE_API_KEY')
        if not self.api_key:
            raise ValueError("Voyage AI API key not provided")
        
        self.client = voyageai.Client(api_key=self.api_key)
        self.model = "voyage-3"  # Updated to voyage-3 (latest series 3)
        self.vector_store = VectorStore()
        self.collection_name = "baseline_vectors"
        
        # Create collection
        self.vector_store.create_collection(self.collection_name, vector_dimension=1024)
        
        # Metrics tracking
        self.total_tokens = 0
        self.total_api_calls = 0
        self.total_time = 0
    
    def embed_chunks(self, chunks: List[Any], batch_size: int = 1) -> List[List[float]]:
        """
        Generate embeddings for chunks.
        
        Args:
            chunks: List of Chunk objects
            batch_size: Batch size for API calls
        
        Returns:
            List of embedding vectors
        """
        all_embeddings = []
        
        print(f"\n🔄 Generating baseline embeddings for {len(chunks)} chunks...")
        
        # Process in batches
        for i in tqdm(range(0, len(chunks), batch_size), desc="Embedding batches"):
            batch = chunks[i:i + batch_size]
            texts = [chunk.text for chunk in batch]
            
            start_time = time.time()
            
            # Call Voyage AI API with robust retry logic
            max_retries = 5
            for attempt in range(max_retries):
                try:
                    result = self.client.embed(
                        texts=texts,
                        model=self.model,
                        input_type="document"
                    )
                    break
                except Exception as e:
                    error_msg = str(e)
                    print(f"\n⚠️  API Error (Attempt {attempt+1}/{max_retries}): {error_msg[:100]}...")
                    
                    # Check for rate limit or payment required
                    if "RateLimitError" in error_msg or "429" in error_msg or "payment method" in error_msg:
                        wait_time = 60  # Wait full minute to reset quota
                        print(f"⏳ Rate limit hit. Waiting {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        # If it's another error, wait briefly and retry anyway just in case
                        print(f"⚠️  Unexpected error. Retrying in 5s...")
                        time.sleep(5)
            else:
                raise Exception("Max retries exceeded. Please check your Voyage AI account status.")
            
            elapsed = time.time() - start_time
            self.total_time += elapsed
            self.total_api_calls += 1
            
            # Extract embeddings
            embeddings = result.embeddings
            all_embeddings.extend(embeddings)
            
            # Track tokens (estimate)
            self.total_tokens += sum(chunk.token_count for chunk in batch)
            
            # Mandatory delay for 3 RPM limit (20 seconds between batches)
            # Even if successful, we must wait to respect the rate limit window
            print("⏳ Waiting 20s to respect 3 RPM limit...")
            time.sleep(20)
        
        print(f"✅ Generated {len(all_embeddings)} embeddings")
        print(f"   Total API calls: {self.total_api_calls}")
        print(f"   Total time: {self.total_time:.2f}s")
        
        return all_embeddings
    
    def index_documents(self, chunks: List[Any]):
        """
        Index document chunks into vector store.
        
        Args:
            chunks: List of Chunk objects
        """
        print(f"\n📚 Indexing {len(chunks)} chunks (Baseline RAG)...")
        
        # Generate embeddings
        embeddings = self.embed_chunks(chunks)
        
        # Insert into vector store
        self.vector_store.insert_embeddings(
            collection_name=self.collection_name,
            chunks=chunks,
            embeddings=embeddings
        )
        
        # Print stats
        stats = self.vector_store.get_collection_stats(self.collection_name)
        print(f"✅ Indexed {stats['count']} chunks")
    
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
            'approach': 'baseline',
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
    
    # Test baseline RAG
    from src.data_pipeline import PDFLoader, Chunker
    
    # Load documents
    loader = PDFLoader()
    docs = loader.load_directory("data/pdfs")
    
    # Chunk documents
    chunker = Chunker(chunk_size=512, overlap=50)
    all_chunks = []
    for doc in docs:
        chunks = chunker.chunk_document(doc, strategy="fixed")
        all_chunks.extend(chunks)
    
    print(f"Total chunks: {len(all_chunks)}")
    
    # Initialize and index
    rag = BaselineRAG()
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
