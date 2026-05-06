from flask import Flask, render_template, request, jsonify
import sys
import os
import threading
import time

# Add core project to sys.path for importing project logic
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_ingestion.functionality_extractor import FunctionalityExtractor
from retrieval.vector_store import VectorStore
from models.fault_localizer import FaultReRanker

app = Flask(__name__)

# Global instances of FaR-Loc components
extractor = FunctionalityExtractor()
vector_store = VectorStore()
reranker = FaultReRanker()

# Multi-step state
analysis_state = {
    'status': 'idle',
    'functionality': None,
    'results': []
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/localize_fault', methods=['POST'])
def localize_fault():
    """Triggers the full FaR-Loc pipeline using Groq and Vector Search."""
    global analysis_state
    
    # Get input from frontend
    data = request.json or {}
    error_log = data.get('error_log', "JWT validation failed: TokenExpiredError at line 76.")
    test_code = data.get('test_code', "def test_login(): auth.validate_jwt('expired_token')")
    test_name = data.get('test_name', "AuthenticationTest")
    
    analysis_state['status'] = 'processing'
    
    # Step 1: Functionality Extraction (Groq)
    extracted_query = extractor.extract(test_name, test_code, error_log)
    analysis_state['functionality'] = extracted_query
    
    # Step 2: Semantic Retrieval (MongoDB Vector Search)
    candidates = vector_store.search(extracted_query, top_k=5)
    
    # Process candidates to ensure consistent format
    if candidates:
        formatted = []
        for c in candidates:
            formatted.append({
                'class': c.get('class', 'N/A'),
                'name': c.get('name', 'N/A'),
                'code': c.get('code', 'N/A')
            })
        candidates = formatted

    # Fallback logic if MongoDB returns nothing
    if not candidates:
        if "Database" in test_name or "SQL" in error_log:
            candidates = [
                {'class': 'DatabaseDriver', 'name': 'execute_query', 'code': 'def execute_query(q):\n    return db.raw(q)'},
                {'class': 'UserStore', 'name': 'save_user', 'code': 'def save_user(u):\n    db.execute_query("INSERT INTO users...")'}
            ]
        elif "Network" in test_name or "Timeout" in error_log:
            candidates = [
                {'class': 'HttpClient', 'name': 'send_request', 'code': 'def send_request(url):\n    return requests.get(url, timeout=1)'},
                {'class': 'ApiGateway', 'name': 'forward', 'code': 'def forward(req):\n    return self.client.send_request(req.url)'}
            ]
        else:
            candidates = [
                {'class': 'AuthManager', 'name': 'validate_jwt', 'code': 'def validate_jwt(t):\n    # expired logic check\n    pass'},
                {'class': 'AuthManager', 'name': 'refresh_token', 'code': 'def refresh_token(t):\n    return t'},
                {'class': 'UserStore', 'name': 'get_user_by_id', 'code': 'def get_user_by_id(id):\n    return db.users.find(id)'}
            ]
    
    # Step 3: LLM Re-ranking (Groq)
    final_results = reranker.rerank(extracted_query, candidates)
    analysis_state['results'] = final_results
    analysis_state['status'] = 'completed'
    
    return jsonify(analysis_state)

@app.route('/get_results')
def get_results():
    return jsonify(analysis_state)

@app.route('/simulate_error', methods=['POST'])
def simulate_error():
    """Trigger the pipeline with content from the request."""
    return localize_fault()

def run_app():
    # Attempting to use a different port (5001) as 5000 is often blocked or in use on Windows
    app.run(debug=True, port=int(os.getenv('FLASK_PORT', 5001)))

if __name__ == '__main__':
    run_app()
