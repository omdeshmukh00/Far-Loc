import time
import os
import requests
from data_ingestion.parser import process_logs
from data_ingestion.functionality_extractor import FunctionalityExtractor
from retrieval.vector_store import VectorStore
from models.fault_localizer import FaultReRanker

class RealTimeMonitor:
    """Listens for new logs and triggers fault localization following FaR-Loc framework."""
    def __init__(self, log_path, vector_store, reranker, extractor):
        self.log_path = log_path
        self.vector_store = vector_store
        self.reranker = reranker
        self.extractor = extractor
        self.last_mtime = os.path.getmtime(log_path) if os.path.exists(log_path) else None

    def listen(self):
        print(f"Monitoring logs at {self.log_path} for FaR-Loc pipeline...")
        while True:
            if os.path.exists(self.log_path):
                current_mtime = os.path.getmtime(self.log_path)
                if self.last_mtime is None or current_mtime > self.last_mtime:
                    self.last_mtime = current_mtime
                    self.on_new_log()
            time.sleep(5)

    def on_new_log(self):
        logs = process_logs(self.log_path)
        if logs:
            for log_entry in logs:
                print(f"\n--- New Error Detected ---")
                
                # Step 1: LLM Functionality Extraction
                print("Step 1: Extracting failing functionality with LLM...")
                functionality = self.extractor.extract(
                    test_name="UnknownTest", # In a real test-runner integrated system, this would be provided
                    test_code="Not available",
                    stack_trace=log_entry
                )
                print(f"Extracted Functionality: {functionality}")
                
                # Step 2: Semantic Dense Retrieval
                print("Step 2: Performing Semantic Dense Retrieval (UniXcoder)...")
                retrieved_candidates = self.vector_store.query(functionality, k=40)
                
                # Step 3: LLM Re-ranking
                print(f"Step 3: Re-ranking top {len(retrieved_candidates)} candidates with LLM...")
                ranked_results = self.reranker.rerank(functionality, retrieved_candidates)
                
                # Display Top Results
                print("\nFaR-Loc Ranked Results:")
                for i, r in enumerate(ranked_results[:5]):
                    print(f"Rank {i+1}: Class: {r['class']} | Method: {r['method']}")
                print("-" * 30)
