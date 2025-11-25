"""
Cost Tracker Module
Tracks API usage and costs for RAG approaches.
"""
from typing import Dict, Any, List
import json
from datetime import datetime


class CostTracker:
    """Tracks API costs and token usage."""
    
    # Voyage AI pricing (as of 2024)
    # These are approximate - check current pricing at voyageai.com
    PRICING = {
        'voyage-3': {
            'per_1k_tokens': 0.00012  # $0.12 per 1M tokens
        },
        'voyage-3-large': {
            'per_1k_tokens': 0.00012
        },
        'voyage-context-3': {
            'per_1k_tokens': 0.00012
        }
    }
    
    def __init__(self):
        self.usage = {}
    
    def track_usage(
        self,
        approach_name: str,
        model: str,
        tokens: int,
        api_calls: int = 1
    ):
        """
        Track API usage for an approach.
        
        Args:
            approach_name: Name of the RAG approach
            model: Model name
            tokens: Number of tokens used
            api_calls: Number of API calls made
        """
        if approach_name not in self.usage:
            self.usage[approach_name] = {
                'model': model,
                'total_tokens': 0,
                'total_api_calls': 0,
                'total_cost': 0.0,
                'timestamp': datetime.utcnow().isoformat()
            }
        
        # Update usage
        self.usage[approach_name]['total_tokens'] += tokens
        self.usage[approach_name]['total_api_calls'] += api_calls
        
        # Calculate cost
        price_per_1k = self.PRICING.get(model, {}).get('per_1k_tokens', 0.0)
        cost = (tokens / 1000) * price_per_1k
        self.usage[approach_name]['total_cost'] += cost
    
    def get_usage(self, approach_name: str) -> Dict[str, Any]:
        """Get usage statistics for an approach."""
        return self.usage.get(approach_name, {})
    
    def get_all_usage(self) -> Dict[str, Any]:
        """Get usage statistics for all approaches."""
        return self.usage
    
    def compare_costs(self) -> Dict[str, Any]:
        """Compare costs across approaches."""
        if not self.usage:
            return {}
        
        comparison = {
            'approaches': list(self.usage.keys()),
            'costs': {},
            'tokens': {},
            'api_calls': {}
        }
        
        for approach, data in self.usage.items():
            comparison['costs'][approach] = data['total_cost']
            comparison['tokens'][approach] = data['total_tokens']
            comparison['api_calls'][approach] = data['total_api_calls']
        
        # Find most/least expensive
        comparison['most_expensive'] = max(self.usage.keys(), key=lambda a: self.usage[a]['total_cost'])
        comparison['least_expensive'] = min(self.usage.keys(), key=lambda a: self.usage[a]['total_cost'])
        
        return comparison
    
    def print_summary(self):
        """Print cost summary."""
        print("\n" + "="*60)
        print("COST & USAGE SUMMARY")
        print("="*60)
        
        for approach, data in self.usage.items():
            print(f"\n💰 {approach.upper()}")
            print(f"   Model: {data['model']}")
            print(f"   Total tokens: {data['total_tokens']:,}")
            print(f"   API calls: {data['total_api_calls']}")
            print(f"   Total cost: ${data['total_cost']:.4f}")
        
        if len(self.usage) > 1:
            comparison = self.compare_costs()
            print(f"\n📊 COMPARISON")
            print(f"   Most expensive: {comparison['most_expensive']}")
            print(f"   Least expensive: {comparison['least_expensive']}")
    
    def save_to_file(self, filepath: str):
        """Save usage data to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.usage, f, indent=2)
    
    def load_from_file(self, filepath: str):
        """Load usage data from JSON file."""
        with open(filepath, 'r') as f:
            self.usage = json.load(f)


if __name__ == "__main__":
    # Test cost tracker
    tracker = CostTracker()
    
    tracker.track_usage('baseline', 'voyage-3-large', tokens=100000, api_calls=10)
    tracker.track_usage('contextualized', 'voyage-context-3', tokens=120000, api_calls=8)
    
    tracker.print_summary()
