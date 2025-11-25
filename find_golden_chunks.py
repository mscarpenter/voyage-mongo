#!/usr/bin/env python3
"""
Helper script to find golden chunks for queries.
This helps identify which chunk contains the correct answer for each query.
"""
import argparse
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_pipeline import PDFLoader, Chunker, QueryLoader
from rag_implementations import BaselineRAG


def find_golden_chunks(query_text: str, top_k: int = 10, max_chunks: int = None):
    """
    Find top-k chunks for a query to help identify the golden chunk.
    
    Args:
        query_text: Query text
        top_k: Number of results to show
        max_chunks: Limit number of chunks to process
    """
    print("\n" + "="*60)
    print("🔍 Finding Golden Chunks")
    print("="*60)
    print(f"\nQuery: {query_text}")
    
    # Load documents
    print("\n📚 Loading documents...")
    loader = PDFLoader()
    docs = loader.load_directory("data/pdfs")
    print(f"✅ Loaded {len(docs)} documents")
    
    # Chunk documents
    print("\n✂️  Chunking documents...")
    chunker = Chunker(chunk_size=512, overlap=50)
    all_chunks = []
    for doc in docs:
        chunks = chunker.chunk_document(doc, strategy="semantic")
        all_chunks.extend(chunks)
    print(f"✅ Total chunks: {len(all_chunks)}")
    
    if max_chunks and len(all_chunks) > max_chunks:
        print(f"⚠️  Limiting to {max_chunks} chunks")
        all_chunks = all_chunks[:max_chunks]
    
    # Index with baseline (fast)
    print("\n🔄 Indexing with baseline RAG...")
    rag = BaselineRAG()
    rag.index_documents(all_chunks)
    
    # Query
    print(f"\n🔍 Searching for top-{top_k} chunks...")
    results = rag.query(query_text, top_k=top_k)
    
    # Display results
    print("\n" + "="*60)
    print(f"TOP {top_k} RESULTS")
    print("="*60)
    
    for i, result in enumerate(results, 1):
        print(f"\n{'='*60}")
        print(f"Rank {i} - Score: {result['score']:.4f}")
        print(f"{'='*60}")
        print(f"Chunk ID: {result['chunk_id']}")
        print(f"Document: {result['doc_id']}")
        
        # Show metadata
        metadata = result.get('metadata', {})
        if 'page_num' in metadata:
            print(f"Page: {metadata['page_num']}")
        if 'section_title' in metadata:
            print(f"Section: {metadata['section_title']}")
        
        # Show text
        text = result['text']
        print(f"\nText Preview:")
        print("-" * 60)
        print(text[:500])
        if len(text) > 500:
            print("...")
        print("-" * 60)
        
        # Ask user if this is the golden chunk
        response = input(f"\n❓ Is this the correct answer? (y/n/q to quit): ").strip().lower()
        
        if response == 'y':
            print(f"\n✅ Golden chunk identified: {result['chunk_id']}")
            return result['chunk_id']
        elif response == 'q':
            print("\n👋 Exiting...")
            return None
    
    print("\n⚠️  No golden chunk identified. Try refining your query or increasing top-k.")
    return None


def interactive_mode(max_chunks: int = None):
    """Interactive mode to find golden chunks for all queries."""
    print("\n" + "="*60)
    print("🎯 Interactive Golden Chunk Finder")
    print("="*60)
    
    # Load queries
    query_loader = QueryLoader()
    queries = query_loader.load_queries("data/queries.json")
    
    print(f"\n📋 Loaded {len(queries)} queries")
    
    golden_chunks = {}
    
    for i, query in enumerate(queries, 1):
        print(f"\n{'='*60}")
        print(f"Query {i}/{len(queries)}: {query.query_id}")
        print(f"{'='*60}")
        print(f"Text: {query.text}")
        print(f"Hint: {query.search_hint}")
        print(f"Difficulty: {query.difficulty}")
        
        if query.golden_chunk_id:
            print(f"✅ Already has golden chunk: {query.golden_chunk_id}")
            response = input("\nSkip this query? (y/n): ").strip().lower()
            if response == 'y':
                golden_chunks[query.query_id] = query.golden_chunk_id
                continue
        
        # Find golden chunk
        golden_chunk = find_golden_chunks(query.text, top_k=10, max_chunks=max_chunks)
        
        if golden_chunk:
            golden_chunks[query.query_id] = golden_chunk
            query_loader.set_golden_chunk(query.query_id, golden_chunk)
        
        # Ask if user wants to continue
        if i < len(queries):
            response = input(f"\nContinue to next query? (y/n): ").strip().lower()
            if response != 'y':
                break
    
    # Save golden chunks
    if golden_chunks:
        query_loader.save_golden_chunks("data/golden_chunks.json")
        print(f"\n✅ Saved {len(golden_chunks)} golden chunks to data/golden_chunks.json")
    
    return golden_chunks


def main():
    parser = argparse.ArgumentParser(description='Find golden chunks for queries')
    parser.add_argument('--query', type=str, help='Single query to search')
    parser.add_argument('--top-k', type=int, default=10, help='Number of results to show')
    parser.add_argument('--interactive', action='store_true', 
                       help='Interactive mode to process all queries')
    parser.add_argument('--max-chunks', type=int, default=None,
                       help='Limit number of chunks (for testing with rate limits)')
    
    args = parser.parse_args()
    
    load_dotenv()
    
    if args.interactive:
        interactive_mode(max_chunks=args.max_chunks)
    elif args.query:
        golden_chunk = find_golden_chunks(args.query, args.top_k, max_chunks=args.max_chunks)
        if golden_chunk:
            print(f"\n✅ Golden chunk: {golden_chunk}")
            print(f"\nAdd this to data/golden_chunks.json:")
            print(f'  "query_id": "{golden_chunk}"')
    else:
        parser.print_help()
        print("\nExamples:")
        print('  python find_golden_chunks.py --query "What is Spring Boot?"')
        print('  python find_golden_chunks.py --interactive')


if __name__ == "__main__":
    main()
