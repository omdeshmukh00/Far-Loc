import sys
import os
from retrieval.vector_store import VectorStore

def seed_database():
    print("Initializing VectorStore and UniXcoder...")
    store = VectorStore()
    
    # Sample methodology snippets from a typical microservice architecture
    # These represent the code context that FaR-Loc will search through
    documents = [
        # Authentication Service
        {
            'name': 'validate_jwt',
            'class': 'AuthManager',
            'file': 'auth_service.py',
            'line': 45,
            'code': """
def validate_jwt(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        # BUG: Currently doesn't log the expiry for auditing
        return None
    except jwt.InvalidTokenError:
        return False
"""
        },
        {
            'name': 'refresh_token',
            'class': 'AuthManager',
            'file': 'auth_service.py',
            'line': 90,
            'code': """
def refresh_token(old_token):
    if not old_token:
        return None
    user_id = decode_without_verify(old_token)['sub']
    return generate_new_token(user_id)
"""
        },
        # Database / User Store
        {
            'name': 'save_user',
            'class': 'UserStore',
            'file': 'database.py',
            'line': 112,
            'code': """
def save_user(user_data):
    query = f"INSERT INTO users (name, email) VALUES ('{user_data['name']}', '{user_data['email']}')"
    # BUG: Risk of SQL Injection if name contains single quotes
    return db.execute_query(query)
"""
        },
        {
            'name': 'get_user_by_id',
            'class': 'UserStore',
            'file': 'database.py',
            'line': 150,
            'code': """
def get_user_by_id(user_id):
    return db.users.find_one({"_id": user_id})
"""
        },
        # Network / API Gateway
        {
            'name': 'send_request',
            'class': 'HttpClient',
            'file': 'network_utils.py',
            'line': 20,
            'code': """
def send_request(url, params=None):
    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        # BUG: Retries are not implemented here
        raise ConnectionTimeout(f"Global timeout connecting to {url}")
"""
        },
        {
            'name': 'fetch_stock_prices',
            'class': 'ApiGateway',
            'file': 'gateway.py',
            'line': 65,
            'code': """
def fetch_stock_prices():
    external_url = "https://api.stocks.com/live"
    return self.http_client.send_request(external_url)
"""
        }
    ]
    
    print(f"Generating embeddings for {len(documents)} methods and pushing to MongoDB...")
    store.add_documents(documents)
    print("Database seeding complete. Your dashboard is now powered by real Vector Search data!")

if __name__ == "__main__":
    seed_database()
