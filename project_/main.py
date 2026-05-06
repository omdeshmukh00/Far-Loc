import os
import argparse
from data_ingestion.parser import extract_functions
from data_ingestion.functionality_extractor import FunctionalityExtractor
from retrieval.vector_store import VectorStore
from models.fault_localizer import FaultReRanker
from realtime.monitor import RealTimeMonitor

def main(code_dir, log_file, api_key=None):
    # Step 1: Initialize FaR-Loc components
    print("Initializing FaR-Loc Components (UniXcoder & LLMs)...")
    vec_store = VectorStore(model_name='microsoft/unixcoder-base')
    reranker = FaultReRanker(api_key=api_key)
    extractor = FunctionalityExtractor(api_key=api_key)
    
    # Step 2: Index Source Code
    print(f"Indexing source code in {code_dir} into UniXcoder vector space...")
    documents = []
    for root, _, files in os.walk(code_dir):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                documents.extend(extract_functions(file_path))
    
    if documents:
        vec_store.add_documents(documents)
        print(f"Indexed {len(documents)} functions.")
    else:
        print("No Python files found for indexing.")
        return

    # Step 3: Start Real-Time Monitor with FaR-Loc pipeline
    print("Starting FaR-Loc Real-Time Monitor...")
    monitor = RealTimeMonitor(log_file, vec_store, reranker, extractor)
    monitor.listen()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FaR-Loc: Real-Time Software Fault Localization")
    parser.add_argument("--code", type=str, required=True, help="Directory containing source code.")
    parser.add_argument("--log", type=str, required=True, help="Path to continuous log file.")
    parser.add_argument("--apikey", type=str, default=None, help="LLM API Key for re-ranking and extraction.")
    
    args = parser.parse_args()
    main(args.code, args.log, args.apikey)
