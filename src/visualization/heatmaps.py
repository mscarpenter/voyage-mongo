"""
Heatmaps Module
Generates heatmaps for query-level performance analysis.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, Any, List
from pathlib import Path

sns.set_style("white")


class HeatmapGenerator:
    """Generates heatmaps for RAG evaluation."""
    
    def __init__(self, output_dir: str = "results/plots"):
        """
        Initialize heatmap generator.
        
        Args:
            output_dir: Directory to save heatmaps
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def plot_query_performance_heatmap(
        self,
        query_results: Dict[str, List[int]],
        query_labels: List[str] = None,
        filename: str = "query_performance_heatmap.png"
    ):
        """
        Plot heatmap showing rank of golden chunk for each query and approach.
        
        Args:
            query_results: Dict mapping approach -> list of ranks
            query_labels: Optional labels for queries
            filename: Output filename
        """
        approaches = list(query_results.keys())
        num_queries = len(query_results[approaches[0]])
        
        # Create matrix
        matrix = np.array([query_results[approach] for approach in approaches])
        
        # Create labels
        if query_labels is None:
            query_labels = [f'Q{i+1}' for i in range(num_queries)]
        
        # Create figure
        fig, ax = plt.subplots(figsize=(max(12, num_queries * 0.8), len(approaches) * 1.5))
        
        # Custom colormap: green (rank 1) -> yellow (rank 2-5) -> red (rank >5 or not found)
        def rank_to_color(rank):
            if rank == 1:
                return 0.0  # Green
            elif rank <= 5:
                return 0.5  # Yellow
            else:
                return 1.0  # Red
        
        # Convert ranks to colors
        color_matrix = np.vectorize(rank_to_color)(matrix)
        
        # Plot heatmap
        sns.heatmap(color_matrix, annot=matrix, fmt='d', cmap='RdYlGn_r',
                   xticklabels=query_labels, yticklabels=[a.capitalize() for a in approaches],
                   cbar_kws={'label': 'Rank Quality'},
                   linewidths=0.5, linecolor='gray',
                   vmin=0, vmax=1, ax=ax, annot_kws={'fontsize': 10, 'fontweight': 'bold'})
        
        ax.set_title('Golden Chunk Rank by Query and Approach\n(Lower is Better)', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Queries', fontsize=12, fontweight='bold')
        ax.set_ylabel('RAG Approach', fontsize=12, fontweight='bold')
        
        # Rotate x labels
        plt.xticks(rotation=45, ha='right')
        
        plt.tight_layout()
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Saved: {filepath}")
        return str(filepath)
    
    def plot_difficulty_heatmap(
        self,
        query_results: Dict[str, List[int]],
        difficulties: List[str],
        filename: str = "difficulty_heatmap.png"
    ):
        """
        Plot heatmap grouped by query difficulty.
        
        Args:
            query_results: Dict mapping approach -> list of ranks
            difficulties: List of difficulty labels for each query
            filename: Output filename
        """
        approaches = list(query_results.keys())
        
        # Group by difficulty
        difficulty_levels = ['easy', 'medium', 'hard']
        grouped_data = {diff: {approach: [] for approach in approaches} for diff in difficulty_levels}
        
        for i, diff in enumerate(difficulties):
            for approach in approaches:
                if i < len(query_results[approach]):
                    grouped_data[diff][approach].append(query_results[approach][i])
        
        # Calculate average rank for each difficulty
        avg_ranks = []
        for diff in difficulty_levels:
            row = []
            for approach in approaches:
                ranks = grouped_data[diff][approach]
                avg_rank = np.mean(ranks) if ranks else 0
                row.append(avg_rank)
            avg_ranks.append(row)
        
        matrix = np.array(avg_ranks)
        
        # Create figure
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Plot heatmap
        sns.heatmap(matrix, annot=True, fmt='.2f', cmap='RdYlGn_r',
                   xticklabels=[a.capitalize() for a in approaches],
                   yticklabels=[d.capitalize() for d in difficulty_levels],
                   cbar_kws={'label': 'Average Rank'},
                   linewidths=0.5, linecolor='gray',
                   ax=ax, annot_kws={'fontsize': 11, 'fontweight': 'bold'})
        
        ax.set_title('Average Golden Chunk Rank by Query Difficulty\n(Lower is Better)', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('RAG Approach', fontsize=12, fontweight='bold')
        ax.set_ylabel('Query Difficulty', fontsize=12, fontweight='bold')
        
        plt.tight_layout()
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Saved: {filepath}")
        return str(filepath)


if __name__ == "__main__":
    # Test heatmap generation
    generator = HeatmapGenerator()
    
    # Mock data
    query_results = {
        'baseline': [2, 5, 1, -1, 3, 4, 2],
        'contextualized': [1, 2, 1, 3, 1, 2, 1],
        'hybrid': [1, 3, 1, 2, 2, 3, 1]
    }
    
    difficulties = ['easy', 'hard', 'easy', 'hard', 'medium', 'medium', 'easy']
    
    generator.plot_query_performance_heatmap(query_results)
    generator.plot_difficulty_heatmap(query_results, difficulties)
