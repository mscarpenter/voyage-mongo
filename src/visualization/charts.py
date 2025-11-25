"""
Charts Module
Generates comparison charts for RAG approaches.
"""
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, Any, List
from pathlib import Path

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


class ChartGenerator:
    """Generates visualization charts for RAG evaluation."""
    
    def __init__(self, output_dir: str = "results/plots"):
        """
        Initialize chart generator.
        
        Args:
            output_dir: Directory to save charts
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # MongoDB and Voyage AI brand colors
        self.colors = {
            'baseline': '#00684A',      # MongoDB green
            'contextualized': '#00ED64', # MongoDB light green
            'hybrid': '#001E2B'          # MongoDB dark blue
        }
    
    def plot_recall_comparison(
        self,
        metrics: Dict[str, Dict[str, Any]],
        filename: str = "recall_comparison.png"
    ):
        """
        Plot Recall@k comparison across approaches.
        
        Args:
            metrics: Dictionary of metrics for each approach
            filename: Output filename
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        k_values = [1, 3, 5, 10]
        x = np.arange(len(k_values))
        width = 0.25
        
        approaches = list(metrics.keys())
        
        for i, approach in enumerate(approaches):
            recall_values = [
                metrics[approach].get(f'recall@{k}', 0.0)
                for k in k_values
            ]
            
            offset = width * (i - len(approaches) / 2 + 0.5)
            color = self.colors.get(approach, f'C{i}')
            
            ax.bar(x + offset, recall_values, width, label=approach.capitalize(),
                   color=color, alpha=0.8)
        
        ax.set_xlabel('k (Top-k Results)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Recall@k', fontsize=12, fontweight='bold')
        ax.set_title('Recall@k Comparison Across RAG Approaches', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels([f'@{k}' for k in k_values])
        ax.legend(loc='upper left', framealpha=0.9)
        ax.set_ylim(0, 1.0)
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for container in ax.containers:
            ax.bar_label(container, fmt='%.2f', padding=3)
        
        plt.tight_layout()
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Saved: {filepath}")
        return str(filepath)
    
    def plot_mrr_comparison(
        self,
        metrics: Dict[str, Dict[str, Any]],
        filename: str = "mrr_comparison.png"
    ):
        """
        Plot MRR comparison across approaches.
        
        Args:
            metrics: Dictionary of metrics for each approach
            filename: Output filename
        """
        fig, ax = plt.subplots(figsize=(8, 6))
        
        approaches = list(metrics.keys())
        mrr_values = [metrics[approach].get('mrr', 0.0) for approach in approaches]
        colors_list = [self.colors.get(approach, f'C{i}') for i, approach in enumerate(approaches)]
        
        bars = ax.bar(approaches, mrr_values, color=colors_list, alpha=0.8, edgecolor='black', linewidth=1.5)
        
        ax.set_ylabel('Mean Reciprocal Rank (MRR)', fontsize=12, fontweight='bold')
        ax.set_title('MRR Comparison Across RAG Approaches', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.set_ylim(0, 1.0)
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}',
                   ha='center', va='bottom', fontweight='bold', fontsize=11)
        
        # Capitalize x-axis labels
        ax.set_xticklabels([a.capitalize() for a in approaches])
        
        plt.tight_layout()
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Saved: {filepath}")
        return str(filepath)
    
    def plot_cost_vs_performance(
        self,
        metrics: Dict[str, Dict[str, Any]],
        costs: Dict[str, float],
        filename: str = "cost_vs_performance.png"
    ):
        """
        Plot cost vs performance scatter plot.
        
        Args:
            metrics: Dictionary of metrics for each approach
            costs: Dictionary of costs for each approach
            filename: Output filename
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        approaches = list(metrics.keys())
        
        for approach in approaches:
            recall_5 = metrics[approach].get('recall@5', 0.0)
            cost = costs.get(approach, 0.0)
            color = self.colors.get(approach, 'gray')
            
            ax.scatter(cost, recall_5, s=300, alpha=0.7, color=color, 
                      edgecolors='black', linewidth=2, label=approach.capitalize())
            
            # Add label
            ax.annotate(approach.capitalize(), 
                       (cost, recall_5),
                       xytext=(10, 10), textcoords='offset points',
                       fontsize=11, fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.5', facecolor=color, alpha=0.3))
        
        ax.set_xlabel('Total Cost (USD)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Recall@5', fontsize=12, fontweight='bold')
        ax.set_title('Cost vs Performance Trade-off', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3)
        ax.legend(loc='best', framealpha=0.9)
        
        plt.tight_layout()
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Saved: {filepath}")
        return str(filepath)
    
    def plot_metrics_radar(
        self,
        metrics: Dict[str, Dict[str, Any]],
        filename: str = "metrics_radar.png"
    ):
        """
        Plot radar chart comparing multiple metrics.
        
        Args:
            metrics: Dictionary of metrics for each approach
            filename: Output filename
        """
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        # Metrics to compare
        metric_names = ['Recall@1', 'Recall@3', 'Recall@5', 'MRR', 'NDCG@5']
        metric_keys = ['recall@1', 'recall@3', 'recall@5', 'mrr', 'ndcg@5']
        
        angles = np.linspace(0, 2 * np.pi, len(metric_names), endpoint=False).tolist()
        angles += angles[:1]  # Complete the circle
        
        approaches = list(metrics.keys())
        
        for i, approach in enumerate(approaches):
            values = [metrics[approach].get(key, 0.0) for key in metric_keys]
            values += values[:1]  # Complete the circle
            
            color = self.colors.get(approach, f'C{i}')
            ax.plot(angles, values, 'o-', linewidth=2, label=approach.capitalize(),
                   color=color, markersize=8)
            ax.fill(angles, values, alpha=0.15, color=color)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(metric_names, fontsize=11, fontweight='bold')
        ax.set_ylim(0, 1.0)
        ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), framealpha=0.9)
        
        plt.title('Multi-Metric Comparison (Radar Chart)', 
                 fontsize=14, fontweight='bold', pad=30)
        
        plt.tight_layout()
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"✅ Saved: {filepath}")
        return str(filepath)
    
    def generate_all_charts(
        self,
        metrics: Dict[str, Dict[str, Any]],
        costs: Dict[str, float] = None
    ) -> List[str]:
        """
        Generate all comparison charts.
        
        Args:
            metrics: Dictionary of metrics for each approach
            costs: Optional dictionary of costs
        
        Returns:
            List of generated file paths
        """
        print("\n📊 Generating charts...")
        
        filepaths = []
        
        # Recall comparison
        filepaths.append(self.plot_recall_comparison(metrics))
        
        # MRR comparison
        filepaths.append(self.plot_mrr_comparison(metrics))
        
        # Radar chart
        filepaths.append(self.plot_metrics_radar(metrics))
        
        # Cost vs performance (if costs provided)
        if costs:
            filepaths.append(self.plot_cost_vs_performance(metrics, costs))
        
        print(f"\n✅ Generated {len(filepaths)} charts")
        
        return filepaths


if __name__ == "__main__":
    # Test chart generation
    generator = ChartGenerator()
    
    # Mock metrics
    metrics = {
        'baseline': {
            'recall@1': 0.4,
            'recall@3': 0.6,
            'recall@5': 0.7,
            'recall@10': 0.8,
            'mrr': 0.55,
            'ndcg@5': 0.65
        },
        'contextualized': {
            'recall@1': 0.6,
            'recall@3': 0.8,
            'recall@5': 0.9,
            'recall@10': 0.95,
            'mrr': 0.75,
            'ndcg@5': 0.85
        },
        'hybrid': {
            'recall@1': 0.5,
            'recall@3': 0.75,
            'recall@5': 0.85,
            'recall@10': 0.9,
            'mrr': 0.68,
            'ndcg@5': 0.78
        }
    }
    
    costs = {
        'baseline': 0.15,
        'contextualized': 0.25,
        'hybrid': 0.40
    }
    
    generator.generate_all_charts(metrics, costs)
