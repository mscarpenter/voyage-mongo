"""
Hybrid RAG Implementation
Combines baseline and contextualized approaches with re-ranking.
"""
import voyageai
from typing import List, Dict, Any
import os
from tqdm import tqdm
import time

from .vector_store import VectorStore
from .baseline import BaselineRAG
from .contextualized import ContextualizedRAG


class HybridRAG:
    """Hybrid RAG with two-stage retrieval and re-ranking."""
    
    def __init__(self, api_key: str = None):
        """
        Initialize Hybrid RAG.
        
        Args:
            api_key: Voyage AI API key
        """
        self.api_key = api_key or os.getenv('VOYAGE_API_KEY')
        if not self.api_key:
            raise ValueError("Voyage AI API key not provided")
        
        # Initialize both approaches
        self.baseline = BaselineRAG(api_key=self.api_key)
        self.contextualized = ContextualizedRAG(api_key=self.api_key)
        
        # Metrics tracking
        self.total_queries = 0
        self.total_query_time = 0
    
    def index_documents(self, chunks: List[Any]):
        """
        Index documents using both approaches.
        
        Args:
            chunks: List of Chunk objects
        """
        print(f"\n📚 Indexing {len(chunks)} chunks (Hybrid RAG)...")
        print("   This will create embeddings for both baseline and contextualized approaches.")
        
        # Index with baseline
        print("\n1️⃣  Baseline indexing:")
        self.baseline.index_documents(chunks)
        
        # Index with contextualized
        print("\n2️⃣  Contextualized indexing:")
        self.contextualized.index_documents(chunks)
        
        print("\n✅ Hybrid indexing complete!")
    
    def query(self, query_text: str, top_k: int = 5, initial_k: int = 20) -> List[Dict[str, Any]]:
        """
        Query using hybrid approach:
        1. Fast baseline retrieval (top-20)
        2. Contextualized re-ranking (top-k)
        
        Args:
            query_text: Query text
            top_k: Final number of results to return
            initial_k: Number of candidates from baseline retrieval
        
        Returns:
            List of matching chunks with scores
        """
        start_time = time.time()
        
        # Stage 1: Fast baseline retrieval
        print(f"\n🔍 Stage 1: Baseline retrieval (top-{initial_k})...")
        baseline_results = self.baseline.query(query_text, top_k=initial_k)
        
        # Extract chunk IDs from baseline results
        candidate_chunk_ids = [r['chunk_id'] for r in baseline_results]
        
        # Stage 2: Re-rank using contextualized embeddings
        print(f"🔍 Stage 2: Contextualized re-ranking (top-{top_k})...")
        
        # Get contextualized results for all chunks
        contextualized_results = self.contextualized.query(query_text, top_k=len(candidate_chunk_ids) * 2)
        
        # Filter to only include baseline candidates
        reranked_results = []
        for result in contextualized_results:
            if result['chunk_id'] in candidate_chunk_ids:
                result['hybrid_stage'] = 'reranked'
                result['baseline_rank'] = candidate_chunk_ids.index(result['chunk_id']) + 1
                reranked_results.append(result)
            
            if len(reranked_results) >= top_k:
                break
        
        # If we don't have enough reranked results, fill with baseline
        if len(reranked_results) < top_k:
            for result in baseline_results:
                if result['chunk_id'] not in [r['chunk_id'] for r in reranked_results]:
                    result['hybrid_stage'] = 'baseline_fallback'
                    reranked_results.append(result)
                
                if len(reranked_results) >= top_k:
                    break
        
        elapsed = time.time() - start_time
        self.total_queries += 1
        self.total_query_time += elapsed
        
        # Add timing info
        for result in reranked_results:
            result['query_time'] = elapsed
        
        print(f"✅ Hybrid query complete in {elapsed:.2f}s")
        
        return reranked_results[:top_k]
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        baseline_metrics = self.baseline.get_metrics()
        contextualized_metrics = self.contextualized.get_metrics()
        
        return {
            'approach': 'hybrid',
            'total_queries': self.total_queries,
            'avg_query_time': self.total_query_time / max(self.total_queries, 1),
            'baseline': baseline_metrics,
            'contextualized': contextualized_metrics,
            'combined_tokens': baseline_metrics['total_tokens'] + contextualized_metrics['total_tokens'],
            'combined_api_calls': baseline_metrics['total_api_calls'] + contextualized_metrics['total_api_calls']
        }
    
    def clear(self):
        """Clear both vector stores."""
        self.baseline.clear()
        self.contextualized.clear()
        self.total_queries = 0
        self.total_query_time = 0


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    # Test hybrid RAG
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
    rag = HybridRAG()
    rag.index_documents(all_chunks[:10])  # Test with first 10 chunks
    
    # Test query
    results = rag.query("What is Spring Boot?", top_k=3, initial_k=5)
    
    print("\n🔍 Query Results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Score: {result['score']:.4f}")
        print(f"   Chunk: {result['chunk_id']}")
        print(f"   Stage: {result.get('hybrid_stage', 'N/A')}")
        if 'baseline_rank' in result:
            print(f"   Baseline rank: {result['baseline_rank']}")
        print(f"   Text: {result['text'][:100]}...")
    
    # Print metrics
    print(f"\n📊 Metrics:")
    import json
    print(json.dumps(rag.get_metrics(), indent=2))
