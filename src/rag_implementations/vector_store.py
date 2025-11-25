"""
Vector Store Module
MongoDB Atlas Vector Search integration.
"""
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from typing import List, Dict, Any, Optional
import numpy as np
from datetime import datetime
import os


class VectorStore:
    """MongoDB Atlas Vector Store for embeddings."""
    
    def __init__(self, connection_string: str = None, db_name: str = None):
        """
        Initialize vector store.
        
        Args:
            connection_string: MongoDB Atlas connection string
            db_name: Database name
        """
        self.connection_string = connection_string or os.getenv('MONGODB_URI')
        self.db_name = db_name or os.getenv('MONGODB_DB_NAME', 'rag_arena')
        
        if not self.connection_string or 'your_' in self.connection_string:
            print("⚠️  WARNING: MongoDB connection not configured!")
            print("   Using in-memory fallback (results won't persist)")
            self.client = None
            self.db = None
            self.use_fallback = True
            self.fallback_storage = {}  # In-memory storage
        else:
            try:
                self.client = MongoClient(self.connection_string, serverSelectionTimeoutMS=5000)
                # Test connection
                self.client.admin.command('ping')
                self.db = self.client[self.db_name]
                self.use_fallback = False
                print(f"✅ Connected to MongoDB Atlas: {self.db_name}")
            except ConnectionFailure as e:
                print(f"⚠️  MongoDB connection failed: {e}")
                print("   Using in-memory fallback")
                self.client = None
                self.db = None
                self.use_fallback = True
                self.fallback_storage = {}
    
    def create_collection(self, collection_name: str, vector_dimension: int = 1024):
        """
        Create a collection for vector storage.
        
        Args:
            collection_name: Name of the collection
            vector_dimension: Dimension of the embedding vectors
        """
        if self.use_fallback:
            self.fallback_storage[collection_name] = []
            return
        
        # Create collection if it doesn't exist
        if collection_name not in self.db.list_collection_names():
            self.db.create_collection(collection_name)
            print(f"✅ Created collection: {collection_name}")
        
        # Note: Vector search index creation is done manually in Atlas UI
        # or via Atlas API (not covered here for simplicity)
    
    def insert_embeddings(
        self,
        collection_name: str,
        chunks: List[Any],
        embeddings: List[List[float]],
        metadata: List[Dict[str, Any]] = None
    ):
        """
        Insert chunk embeddings into the collection.
        
        Args:
            collection_name: Name of the collection
            chunks: List of Chunk objects
            embeddings: List of embedding vectors
            metadata: Optional additional metadata
        """
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks must match number of embeddings")
        
        documents = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            doc = {
                'chunk_id': chunk.chunk_id,
                'doc_id': chunk.doc_id,
                'text': chunk.text,
                'embedding': embedding,
                'metadata': chunk.metadata,
                'token_count': chunk.token_count,
                'created_at': datetime.utcnow()
            }
            
            if metadata and i < len(metadata):
                doc['metadata'].update(metadata[i])
            
            documents.append(doc)
        
        if self.use_fallback:
            if collection_name not in self.fallback_storage:
                self.fallback_storage[collection_name] = []
            self.fallback_storage[collection_name].extend(documents)
            print(f"✅ Inserted {len(documents)} embeddings (in-memory)")
        else:
            collection = self.db[collection_name]
            result = collection.insert_many(documents)
            print(f"✅ Inserted {len(result.inserted_ids)} embeddings into {collection_name}")
    
    def search(
        self,
        collection_name: str,
        query_embedding: List[float],
        top_k: int = 5,
        filter_dict: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar vectors.
        
        Args:
            collection_name: Name of the collection
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filter_dict: Optional metadata filter
        
        Returns:
            List of matching documents with similarity scores
        """
        if self.use_fallback:
            return self._fallback_search(collection_name, query_embedding, top_k, filter_dict)
        
        collection = self.db[collection_name]
        
        # MongoDB Atlas Vector Search query
        # Note: This requires a vector search index to be created in Atlas
        # For now, we'll use a simple cosine similarity search
        
        # Get all documents (for small datasets)
        all_docs = list(collection.find(filter_dict or {}))
        
        # Calculate cosine similarity
        query_vec = np.array(query_embedding)
        results = []
        
        for doc in all_docs:
            doc_vec = np.array(doc['embedding'])
            similarity = self._cosine_similarity(query_vec, doc_vec)
            
            results.append({
                'chunk_id': doc['chunk_id'],
                'doc_id': doc['doc_id'],
                'text': doc['text'],
                'metadata': doc['metadata'],
                'score': float(similarity)
            })
        
        # Sort by similarity and return top-k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def _fallback_search(
        self,
        collection_name: str,
        query_embedding: List[float],
        top_k: int = 5,
        filter_dict: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """In-memory fallback search using cosine similarity."""
        if collection_name not in self.fallback_storage:
            return []
        
        all_docs = self.fallback_storage[collection_name]
        
        # Apply filter if provided
        if filter_dict:
            filtered_docs = []
            for doc in all_docs:
                match = True
                for key, value in filter_dict.items():
                    if key not in doc or doc[key] != value:
                        match = False
                        break
                if match:
                    filtered_docs.append(doc)
            all_docs = filtered_docs
        
        # Calculate cosine similarity
        query_vec = np.array(query_embedding)
        results = []
        
        for doc in all_docs:
            doc_vec = np.array(doc['embedding'])
            similarity = self._cosine_similarity(query_vec, doc_vec)
            
            results.append({
                'chunk_id': doc['chunk_id'],
                'doc_id': doc['doc_id'],
                'text': doc['text'],
                'metadata': doc['metadata'],
                'score': float(similarity)
            })
        
        # Sort by similarity and return top-k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def get_collection_stats(self, collection_name: str) -> Dict[str, Any]:
        """Get statistics about a collection."""
        if self.use_fallback:
            count = len(self.fallback_storage.get(collection_name, []))
            return {
                'collection': collection_name,
                'count': count,
                'storage': 'in-memory'
            }
        
        collection = self.db[collection_name]
        count = collection.count_documents({})
        
        return {
            'collection': collection_name,
            'count': count,
            'storage': 'MongoDB Atlas'
        }
    
    def clear_collection(self, collection_name: str):
        """Clear all documents from a collection."""
        if self.use_fallback:
            self.fallback_storage[collection_name] = []
        else:
            collection = self.db[collection_name]
            result = collection.delete_many({})
            print(f"✅ Deleted {result.deleted_count} documents from {collection_name}")
    
    def close(self):
        """Close the database connection."""
        if self.client:
            self.client.close()


if __name__ == "__main__":
    # Test the vector store
    from dotenv import load_dotenv
    load_dotenv()
    
    store = VectorStore()
    
    # Test collection creation
    store.create_collection("test_collection", vector_dimension=1024)
    
    # Test stats
    stats = store.get_collection_stats("test_collection")
    print(f"\nCollection stats: {stats}")
    
    store.close()
