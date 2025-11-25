#!/usr/bin/env python3
"""
RAG Arena - Main Execution Script
Benchmarks three RAG approaches: Baseline, Contextualized, and Hybrid.
"""
import argparse
import json
import sys
from pathlib import Path
from dotenv import load_dotenv
from tqdm import tqdm

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_pipeline import PDFLoader, Chunker, QueryLoader
from rag_implementations import BaselineRAG, ContextualizedRAG, HybridRAG
from evaluation import MetricsCalculator, CostTracker
from visualization import ChartGenerator, HeatmapGenerator


def main():
    parser = argparse.ArgumentParser(description='RAG Arena - Benchmark RAG approaches')
    parser.add_argument('--pdfs', type=str, default='data/pdfs',
                       help='Directory containing PDF documents')
    parser.add_argument('--queries', type=str, default='data/queries.json',
                       help='Path to queries JSON file')
    parser.add_argument('--output', type=str, default='results',
                       help='Output directory for results')
    parser.add_argument('--chunk-size', type=int, default=512,
                       help='Chunk size in tokens')
    parser.add_argument('--chunk-overlap', type=int, default=50,
                       help='Chunk overlap in tokens')
    parser.add_argument('--top-k', type=int, default=10,
                       help='Number of results to retrieve')
    parser.add_argument('--skip-indexing', action='store_true',
                       help='Skip indexing (use existing vectors)')
    parser.add_argument('--approaches', type=str, default='all',
                       help='Comma-separated list of approaches (baseline,contextualized,hybrid) or "all"')
    parser.add_argument('--max-chunks', type=int, default=None,
                       help='Limit number of chunks (for testing with rate limits)')
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n" + "="*60)
    print("🏟️  RAG ARENA - Benchmark Starting")
    print("="*60)
    
    # Determine which approaches to run
    if args.approaches == 'all':
        approaches_to_run = ['baseline', 'contextualized', 'hybrid']
    else:
        approaches_to_run = [a.strip() for a in args.approaches.split(',')]
    
    print(f"\n📋 Configuration:")
    print(f"   PDFs: {args.pdfs}")
    print(f"   Queries: {args.queries}")
    print(f"   Output: {args.output}")
    print(f"   Chunk size: {args.chunk_size} tokens")
    print(f"   Chunk overlap: {args.chunk_overlap} tokens")
    print(f"   Top-k: {args.top_k}")
    print(f"   Approaches: {', '.join(approaches_to_run)}")
    
    # Step 1: Load documents
    print("\n" + "="*60)
    print("📚 Step 1: Loading Documents")
    print("="*60)
    
    loader = PDFLoader()
    try:
        docs = loader.load_directory(args.pdfs)
        print(f"✅ Loaded {len(docs)} documents")
        for doc in docs:
            print(f"   - {doc.doc_id}: {len(doc.pages)} pages")
    except Exception as e:
        print(f"❌ Error loading documents: {e}")
        return 1
    
    # Step 2: Chunk documents
    print("\n" + "="*60)
    print("✂️  Step 2: Chunking Documents")
    print("="*60)
    
    chunker = Chunker(chunk_size=args.chunk_size, overlap=args.chunk_overlap)
    all_chunks = []
    
    for doc in docs:
        chunks = chunker.chunk_document(doc, strategy="semantic")
        all_chunks.extend(chunks)
        print(f"   {doc.doc_id}: {len(chunks)} chunks")
    
    print(f"✅ Total chunks: {len(all_chunks)}")
    
    # Limit chunks if specified (for testing with rate limits)
    if args.max_chunks and len(all_chunks) > args.max_chunks:
        print(f"\n⚠️  Limiting to {args.max_chunks} chunks (rate limit testing)")
        all_chunks = all_chunks[:args.max_chunks]
    
    # Step 3: Load queries
    print("\n" + "="*60)
    print("❓ Step 3: Loading Queries")
    print("="*60)
    
    query_loader = QueryLoader()
    try:
        queries = query_loader.load_queries(args.queries)
        print(f"✅ Loaded {len(queries)} queries")
        print(f"\n{query_loader.summary()}")
    except Exception as e:
        print(f"❌ Error loading queries: {e}")
        return 1
    
    # Initialize tracking
    metrics_calc = MetricsCalculator()
    cost_tracker = CostTracker()
    all_results = {}
    
    # Step 4: Run each approach
    print("\n" + "="*60)
    print("🚀 Step 4: Running RAG Approaches")
    print("="*60)
    
    # Baseline
    if 'baseline' in approaches_to_run:
        print("\n" + "-"*60)
        print("1️⃣  BASELINE RAG (voyage-3-large)")
        print("-"*60)
        
        try:
            baseline = BaselineRAG()
            
            if not args.skip_indexing:
                baseline.index_documents(all_chunks)
            
            # Query
            print(f"\n🔍 Querying {len(queries)} queries...")
            baseline_results = []
            query_times = []
            
            for query in tqdm(queries, desc="Baseline queries"):
                results = baseline.query(query.text, top_k=args.top_k)
                baseline_results.append(results)
                if results:
                    query_times.append(results[0].get('query_time', 0))
            
            all_results['baseline'] = baseline_results
            
            # Track costs
            baseline_metrics = baseline.get_metrics()
            cost_tracker.track_usage(
                'baseline',
                baseline_metrics['model'],
                baseline_metrics['total_tokens'],
                baseline_metrics['total_api_calls']
            )
            
            # Evaluate
            golden_chunks = [q.golden_chunk_id for q in queries]
            metrics = metrics_calc.evaluate_approach(
                'baseline',
                baseline_results,
                golden_chunks,
                query_times
            )
            
            print(f"\n📊 Baseline Results:")
            print(f"   Recall@5: {metrics['recall@5']:.3f}")
            print(f"   MRR: {metrics['mrr']:.3f}")
            
        except Exception as e:
            print(f"❌ Baseline failed: {e}")
            import traceback
            traceback.print_exc()
    
    # Contextualized
    if 'contextualized' in approaches_to_run:
        print("\n" + "-"*60)
        print("2️⃣  CONTEXTUALIZED RAG (voyage-context-3)")
        print("-"*60)
        
        try:
            contextualized = ContextualizedRAG()
            
            if not args.skip_indexing:
                contextualized.index_documents(all_chunks)
            
            # Query
            print(f"\n🔍 Querying {len(queries)} queries...")
            contextualized_results = []
            query_times = []
            
            for query in tqdm(queries, desc="Contextualized queries"):
                results = contextualized.query(query.text, top_k=args.top_k)
                contextualized_results.append(results)
                if results:
                    query_times.append(results[0].get('query_time', 0))
            
            all_results['contextualized'] = contextualized_results
            
            # Track costs
            ctx_metrics = contextualized.get_metrics()
            cost_tracker.track_usage(
                'contextualized',
                ctx_metrics['model'],
                ctx_metrics['total_tokens'],
                ctx_metrics['total_api_calls']
            )
            
            # Evaluate
            golden_chunks = [q.golden_chunk_id for q in queries]
            metrics = metrics_calc.evaluate_approach(
                'contextualized',
                contextualized_results,
                golden_chunks,
                query_times
            )
            
            print(f"\n📊 Contextualized Results:")
            print(f"   Recall@5: {metrics['recall@5']:.3f}")
            print(f"   MRR: {metrics['mrr']:.3f}")
            
        except Exception as e:
            print(f"❌ Contextualized failed: {e}")
            import traceback
            traceback.print_exc()
    
    # Hybrid
    if 'hybrid' in approaches_to_run:
        print("\n" + "-"*60)
        print("3️⃣  HYBRID RAG (baseline + contextualized)")
        print("-"*60)
        
        try:
            hybrid = HybridRAG()
            
            if not args.skip_indexing:
                hybrid.index_documents(all_chunks)
            
            # Query
            print(f"\n🔍 Querying {len(queries)} queries...")
            hybrid_results = []
            query_times = []
            
            for query in tqdm(queries, desc="Hybrid queries"):
                results = hybrid.query(query.text, top_k=args.top_k, initial_k=20)
                hybrid_results.append(results)
                if results:
                    query_times.append(results[0].get('query_time', 0))
            
            all_results['hybrid'] = hybrid_results
            
            # Track costs
            hybrid_metrics = hybrid.get_metrics()
            cost_tracker.track_usage(
                'hybrid',
                'hybrid',
                hybrid_metrics['combined_tokens'],
                hybrid_metrics['combined_api_calls']
            )
            
            # Evaluate
            golden_chunks = [q.golden_chunk_id for q in queries]
            metrics = metrics_calc.evaluate_approach(
                'hybrid',
                hybrid_results,
                golden_chunks,
                query_times
            )
            
            print(f"\n📊 Hybrid Results:")
            print(f"   Recall@5: {metrics['recall@5']:.3f}")
            print(f"   MRR: {metrics['mrr']:.3f}")
            
        except Exception as e:
            print(f"❌ Hybrid failed: {e}")
            import traceback
            traceback.print_exc()
    
    # Step 5: Generate visualizations
    print("\n" + "="*60)
    print("📊 Step 5: Generating Visualizations")
    print("="*60)
    
    chart_gen = ChartGenerator(output_dir=str(output_dir / 'plots'))
    heatmap_gen = HeatmapGenerator(output_dir=str(output_dir / 'plots'))
    
    # Get costs
    costs = {
        approach: cost_tracker.get_usage(approach).get('total_cost', 0.0)
        for approach in metrics_calc.results.keys()
    }
    
    # Generate charts
    chart_gen.generate_all_charts(metrics_calc.results, costs)
    
    # Generate heatmaps
    query_ranks = {}
    for approach, results in all_results.items():
        ranks = []
        golden_chunks = [q.golden_chunk_id for q in queries]
        for result_list, golden in zip(results, golden_chunks):
            if golden:
                rank = metrics_calc.get_rank_of_golden_chunk(result_list, golden)
                ranks.append(rank if rank > 0 else 99)  # 99 for not found
            else:
                ranks.append(0)  # 0 for no golden chunk
        query_ranks[approach] = ranks
    
    if query_ranks:
        query_labels = [q.query_id for q in queries]
        heatmap_gen.plot_query_performance_heatmap(query_ranks, query_labels)
        
        difficulties = [q.difficulty for q in queries]
        heatmap_gen.plot_difficulty_heatmap(query_ranks, difficulties)
    
    # Step 6: Save results
    print("\n" + "="*60)
    print("💾 Step 6: Saving Results")
    print("="*60)
    
    # Save metrics
    metrics_file = output_dir / 'metrics.json'
    with open(metrics_file, 'w') as f:
        json.dump(metrics_calc.results, f, indent=2)
    print(f"✅ Saved metrics: {metrics_file}")
    
    # Save costs
    costs_file = output_dir / 'costs.json'
    cost_tracker.save_to_file(str(costs_file))
    print(f"✅ Saved costs: {costs_file}")
    
    # Save comparison
    comparison = metrics_calc.compare_approaches()
    comparison_file = output_dir / 'comparison.json'
    with open(comparison_file, 'w') as f:
        json.dump(comparison, f, indent=2)
    print(f"✅ Saved comparison: {comparison_file}")
    
    # Step 7: Print summary
    print("\n" + "="*60)
    print("📈 FINAL SUMMARY")
    print("="*60)
    
    metrics_calc.print_summary()
    cost_tracker.print_summary()
    
    print("\n" + "="*60)
    print("✅ RAG Arena Complete!")
    print("="*60)
    print(f"\n📁 Results saved to: {output_dir}")
    print(f"📊 Charts saved to: {output_dir / 'plots'}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
