"""
Query Loader Module
Loads and manages evaluation queries.
"""
import json
from typing import List, Dict, Any
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Query:
    """Represents an evaluation query."""
    query_id: str
    text: str
    search_hint: str = ""
    difficulty: str = "medium"
    golden_chunk_id: str = None
    
    def __repr__(self):
        return f"Query(id={self.query_id}, difficulty={self.difficulty})"


class QueryLoader:
    """Loads and manages evaluation queries."""
    
    def __init__(self):
        self.queries: List[Query] = []
        self.golden_chunks: Dict[str, str] = {}  # query_id -> chunk_id
    
    def load_queries(self, filepath: str) -> List[Query]:
        """
        Load queries from JSON file.
        
        Args:
            filepath: Path to queries JSON file
        
        Returns:
            List of Query objects
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Queries file not found: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.queries = []
        for q in data['queries']:
            query = Query(
                query_id=q['id'],
                text=q['text'],
                search_hint=q.get('search_hint', ''),
                difficulty=q.get('difficulty', 'medium'),
                golden_chunk_id=q.get('golden_chunk_id')
            )
            self.queries.append(query)
        
        return self.queries
    
    def load_golden_chunks(self, filepath: str):
        """
        Load golden chunk mappings from JSON file.
        
        Args:
            filepath: Path to golden chunks JSON file
        """
        path = Path(filepath)
        if not path.exists():
            # Golden chunks file is optional
            print(f"Warning: Golden chunks file not found: {filepath}")
            return
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.golden_chunks = data.get('golden_chunks', {})
        
        # Update queries with golden chunk IDs
        for query in self.queries:
            if query.query_id in self.golden_chunks:
                query.golden_chunk_id = self.golden_chunks[query.query_id]
    
    def save_golden_chunks(self, filepath: str):
        """
        Save golden chunk mappings to JSON file.
        
        Args:
            filepath: Path to save golden chunks JSON file
        """
        golden_chunks_dict = {}
        for query in self.queries:
            if query.golden_chunk_id:
                golden_chunks_dict[query.query_id] = query.golden_chunk_id
        
        data = {'golden_chunks': golden_chunks_dict}
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def set_golden_chunk(self, query_id: str, chunk_id: str):
        """
        Set the golden chunk for a query.
        
        Args:
            query_id: Query ID
            chunk_id: Chunk ID that contains the correct answer
        """
        for query in self.queries:
            if query.query_id == query_id:
                query.golden_chunk_id = chunk_id
                self.golden_chunks[query_id] = chunk_id
                return
        
        raise ValueError(f"Query not found: {query_id}")
    
    def get_query(self, query_id: str) -> Query:
        """Get a query by ID."""
        for query in self.queries:
            if query.query_id == query_id:
                return query
        raise ValueError(f"Query not found: {query_id}")
    
    def get_queries_by_difficulty(self, difficulty: str) -> List[Query]:
        """Get all queries of a specific difficulty."""
        return [q for q in self.queries if q.difficulty == difficulty]
    
    def summary(self) -> str:
        """Get a summary of loaded queries."""
        total = len(self.queries)
        with_golden = sum(1 for q in self.queries if q.golden_chunk_id)
        
        difficulties = {}
        for q in self.queries:
            difficulties[q.difficulty] = difficulties.get(q.difficulty, 0) + 1
        
        summary = f"Total queries: {total}\n"
        summary += f"Queries with golden chunks: {with_golden}\n"
        summary += f"By difficulty: {difficulties}"
        
        return summary


if __name__ == "__main__":
    # Test the loader
    loader = QueryLoader()
    queries = loader.load_queries("data/queries.json")
    
    print(f"Loaded {len(queries)} queries")
    print(f"\n{loader.summary()}")
    
    print("\nQueries:")
    for q in queries:
        print(f"\n{q}")
        print(f"  Text: {q.text[:80]}...")
        print(f"  Hint: {q.search_hint}")
