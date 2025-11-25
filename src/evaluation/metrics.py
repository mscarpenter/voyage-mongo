"""
Metrics Module
Calculates evaluation metrics for RAG systems.
"""
from typing import List, Dict, Any
import numpy as np


class MetricsCalculator:
    """Calculates RAG evaluation metrics."""
    
    def __init__(self):
        self.results = {}
    
    def calculate_recall_at_k(
        self,
        search_results: List[List[Dict[str, Any]]],
        golden_chunks: List[str],
        k_values: List[int] = [1, 3, 5, 10]
    ) -> Dict[int, float]:
        """
        Calculate Recall@k for multiple k values.
        
        Args:
            search_results: List of search results for each query
            golden_chunks: List of golden chunk IDs for each query
            k_values: List of k values to calculate recall for
        
        Returns:
            Dictionary mapping k to recall@k
        """
        if len(search_results) != len(golden_chunks):
            raise ValueError("Number of search results must match number of golden chunks")
        
        recall_at_k = {}
        
        for k in k_values:
            hits = 0
            total = len(golden_chunks)
            
            for results, golden_chunk in zip(search_results, golden_chunks):
                if not golden_chunk:
                    total -= 1  # Skip queries without golden chunks
                    continue
                
                # Get top-k chunk IDs
                top_k_chunks = [r['chunk_id'] for r in results[:k]]
                
                # Check if golden chunk is in top-k
                if golden_chunk in top_k_chunks:
                    hits += 1
            
            recall = hits / total if total > 0 else 0.0
            recall_at_k[k] = recall
        
        return recall_at_k
    
    def calculate_mrr(
        self,
        search_results: List[List[Dict[str, Any]]],
        golden_chunks: List[str]
    ) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR).
        
        Args:
            search_results: List of search results for each query
            golden_chunks: List of golden chunk IDs for each query
        
        Returns:
            MRR score
        """
        if len(search_results) != len(golden_chunks):
            raise ValueError("Number of search results must match number of golden chunks")
        
        reciprocal_ranks = []
        
        for results, golden_chunk in zip(search_results, golden_chunks):
            if not golden_chunk:
                continue  # Skip queries without golden chunks
            
            # Find rank of golden chunk
            chunk_ids = [r['chunk_id'] for r in results]
            
            if golden_chunk in chunk_ids:
                rank = chunk_ids.index(golden_chunk) + 1  # 1-indexed
                reciprocal_ranks.append(1.0 / rank)
            else:
                reciprocal_ranks.append(0.0)
        
        mrr = np.mean(reciprocal_ranks) if reciprocal_ranks else 0.0
        return float(mrr)
    
    def calculate_precision_at_k(
        self,
        search_results: List[List[Dict[str, Any]]],
        golden_chunks: List[str],
        k: int = 5
    ) -> float:
        """
        Calculate Precision@k.
        
        Args:
            search_results: List of search results for each query
            golden_chunks: List of golden chunk IDs for each query
            k: Number of top results to consider
        
        Returns:
            Precision@k score
        """
        if len(search_results) != len(golden_chunks):
            raise ValueError("Number of search results must match number of golden chunks")
        
        precisions = []
        
        for results, golden_chunk in zip(search_results, golden_chunks):
            if not golden_chunk:
                continue
            
            # Get top-k chunk IDs
            top_k_chunks = [r['chunk_id'] for r in results[:k]]
            
            # Calculate precision (1/k if found, 0 otherwise)
            if golden_chunk in top_k_chunks:
                precisions.append(1.0 / k)
            else:
                precisions.append(0.0)
        
        precision = np.mean(precisions) if precisions else 0.0
        return float(precision)
    
    def calculate_ndcg_at_k(
        self,
        search_results: List[List[Dict[str, Any]]],
        golden_chunks: List[str],
        k: int = 5
    ) -> float:
        """
        Calculate Normalized Discounted Cumulative Gain (NDCG@k).
        
        Args:
            search_results: List of search results for each query
            golden_chunks: List of golden chunk IDs for each query
            k: Number of top results to consider
        
        Returns:
            NDCG@k score
        """
        if len(search_results) != len(golden_chunks):
            raise ValueError("Number of search results must match number of golden chunks")
        
        ndcgs = []
        
        for results, golden_chunk in zip(search_results, golden_chunks):
            if not golden_chunk:
                continue
            
            # Get top-k chunk IDs
            top_k_chunks = [r['chunk_id'] for r in results[:k]]
            
            # Calculate DCG
            dcg = 0.0
            if golden_chunk in top_k_chunks:
                rank = top_k_chunks.index(golden_chunk) + 1
                dcg = 1.0 / np.log2(rank + 1)
            
            # Calculate IDCG (ideal DCG - golden chunk at position 1)
            idcg = 1.0 / np.log2(2)
            
            # Calculate NDCG
            ndcg = dcg / idcg if idcg > 0 else 0.0
            ndcgs.append(ndcg)
        
        ndcg_score = np.mean(ndcgs) if ndcgs else 0.0
        return float(ndcg_score)
    
    def get_rank_of_golden_chunk(
        self,
        search_results: List[Dict[str, Any]],
        golden_chunk: str
    ) -> int:
        """
        Get the rank of the golden chunk in search results.
        
        Args:
            search_results: Search results for a query
            golden_chunk: Golden chunk ID
        
        Returns:
            Rank (1-indexed) or -1 if not found
        """
        chunk_ids = [r['chunk_id'] for r in search_results]
        
        if golden_chunk in chunk_ids:
            return chunk_ids.index(golden_chunk) + 1
        else:
            return -1
    
    def evaluate_approach(
        self,
        approach_name: str,
        search_results: List[List[Dict[str, Any]]],
        golden_chunks: List[str],
        query_times: List[float] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive evaluation of a RAG approach.
        
        Args:
            approach_name: Name of the approach
            search_results: List of search results for each query
            golden_chunks: List of golden chunk IDs for each query
            query_times: Optional list of query times
        
        Returns:
            Dictionary with all metrics
        """
        # Calculate metrics
        recall_at_k = self.calculate_recall_at_k(search_results, golden_chunks)
        mrr = self.calculate_mrr(search_results, golden_chunks)
        precision_at_5 = self.calculate_precision_at_k(search_results, golden_chunks, k=5)
        ndcg_at_5 = self.calculate_ndcg_at_k(search_results, golden_chunks, k=5)
        
        # Get ranks for each query
        ranks = []
        for results, golden_chunk in zip(search_results, golden_chunks):
            if golden_chunk:
                rank = self.get_rank_of_golden_chunk(results, golden_chunk)
                ranks.append(rank)
        
        # Calculate average query time
        avg_query_time = np.mean(query_times) if query_times else 0.0
        
        metrics = {
            'approach': approach_name,
            'recall@1': recall_at_k.get(1, 0.0),
            'recall@3': recall_at_k.get(3, 0.0),
            'recall@5': recall_at_k.get(5, 0.0),
            'recall@10': recall_at_k.get(10, 0.0),
            'mrr': mrr,
            'precision@5': precision_at_5,
            'ndcg@5': ndcg_at_5,
            'avg_query_time': float(avg_query_time),
            'golden_chunk_ranks': ranks,
            'queries_evaluated': len([g for g in golden_chunks if g])
        }
        
        self.results[approach_name] = metrics
        
        return metrics
    
    def compare_approaches(self) -> Dict[str, Any]:
        """
        Compare all evaluated approaches.
        
        Returns:
            Comparison dictionary
        """
        if not self.results:
            return {}
        
        comparison = {
            'approaches': list(self.results.keys()),
            'metrics': {}
        }
        
        # Compare each metric
        metric_names = ['recall@1', 'recall@3', 'recall@5', 'recall@10', 'mrr', 'precision@5', 'ndcg@5']
        
        for metric in metric_names:
            comparison['metrics'][metric] = {
                approach: self.results[approach][metric]
                for approach in self.results.keys()
            }
            
            # Find best approach for this metric
            best_approach = max(self.results.keys(), key=lambda a: self.results[a][metric])
            comparison['metrics'][metric]['best'] = best_approach
        
        return comparison
    
    def print_summary(self, approach_name: str = None):
        """Print a summary of metrics."""
        if approach_name:
            if approach_name not in self.results:
                print(f"No results for approach: {approach_name}")
                return
            results_to_print = {approach_name: self.results[approach_name]}
        else:
            results_to_print = self.results
        
        print("\n" + "="*60)
        print("EVALUATION METRICS SUMMARY")
        print("="*60)
        
        for approach, metrics in results_to_print.items():
            print(f"\n📊 {approach.upper()}")
            print(f"   Queries evaluated: {metrics['queries_evaluated']}")
            print(f"   Recall@1:  {metrics['recall@1']:.3f}")
            print(f"   Recall@3:  {metrics['recall@3']:.3f}")
            print(f"   Recall@5:  {metrics['recall@5']:.3f}")
            print(f"   Recall@10: {metrics['recall@10']:.3f}")
            print(f"   MRR:       {metrics['mrr']:.3f}")
            print(f"   NDCG@5:    {metrics['ndcg@5']:.3f}")
            print(f"   Avg query time: {metrics['avg_query_time']:.3f}s")


if __name__ == "__main__":
    # Test metrics calculator
    calc = MetricsCalculator()
    
    # Mock data
    search_results = [
        [{'chunk_id': 'chunk_1'}, {'chunk_id': 'chunk_2'}, {'chunk_id': 'chunk_3'}],
        [{'chunk_id': 'chunk_4'}, {'chunk_id': 'chunk_5'}, {'chunk_id': 'chunk_6'}],
    ]
    golden_chunks = ['chunk_2', 'chunk_4']
    
    metrics = calc.evaluate_approach('test', search_results, golden_chunks)
    calc.print_summary('test')
