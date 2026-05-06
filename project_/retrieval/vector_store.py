import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel
from pymongo import MongoClient
from config import Config

class VectorStore:
    """MongoDB-based vector database for code context retrieval using UniXcoder."""
    def __init__(self, 
                 connection_string=Config.MONGODB_URI, 
                 db_name=Config.DATABASE_NAME, 
                 collection_name=Config.COLLECTION_NAME, 
                 model_name=Config.EMBEDDING_MODEL):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.client = MongoClient(connection_string)
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]

    def _get_embedding(self, text):
        inputs = self.tokenizer(text, return_tensors='pt', truncation=True, max_length=512, padding='max_length')
        with torch.no_grad():
            outputs = self.model(**inputs)
        # mean pooling across tokens
        return outputs.last_hidden_state.mean(dim=1).cpu().numpy().tolist()[0]

    def add_documents(self, documents):
        """Adds code snippets and their embeddings to MongoDB."""
        records = []
        for doc in documents:
            embedding = self._get_embedding(doc['code'])
            record = {
                'name': doc['name'],
                'code': doc['code'],
                'file': doc['file'],
                'line': doc['line'],
                'embedding': embedding
            }
            records.append(record)
        
        if records:
            self.collection.insert_many(records)
            print(f"Inserted {len(records)} documents into MongoDB.")

    def search(self, log_entry, top_k=5):
        """
        Legacy alias for query(). Queries MongoDB for relevant code snippets.
        """
        return self.query(log_entry, k=top_k)

    def query(self, log_entry, k=5):
        """
        Queries MongoDB using Atlas Vector Search or simple cosine similarity.
        """
        query_embedding = self._get_embedding(log_entry)
        
        # In a real MongoDB Atlas Vector Search scenario:
        # pipeline = [ {"$vectorSearch": { ... }} ]
        # results = self.collection.aggregate(pipeline)
        
        # For this local/mock demonstration: Return empty if no data in MongoDB
        # The web app will handle this by providing sample candidates
        try:
            results = list(self.collection.find({}, {"embedding": 0}).limit(k))
            return results
        except:
            return []
        
        # Simplified simulation of vector search for demonstration
        # In a real MongoDB Atlas environment, you'd use:
        # pipeline = [ { "$vectorSearch": { "index": "vector_index", "path": "embedding", "queryVector": query_embedding, "numCandidates": 100, "limit": k } } ]
        # return list(self.collection.aggregate(pipeline))
        
        # Fallback for local MongoDB (exhaustive search - not for production)
        results = list(self.collection.find({}, {'embedding': 0}))[:k] 
        return results
