import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

class Config:
    """Centralized configuration for FaR-Loc Framework."""
    # LLM API Keys
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # MongoDB Settings
    MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    DATABASE_NAME = os.getenv('DATABASE_NAME', 'far_loc')
    COLLECTION_NAME = os.getenv('COLLECTION_NAME', 'code_embeddings')
    
    # AI Model Settings
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'microsoft/unixcoder-base')
    LLM_MODEL = os.getenv('LLM_MODEL', 'llama-3.3-70b-versatile')
    
    # Server Settings
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    DEBUG_MODE = os.getenv('DEBUG_MODE', 'True').lower() == 'true'

    @classmethod
    def validate(cls):
        """Ensure critical environment variables are set."""
        if not cls.OPENAI_API_KEY and not cls.GEMINI_API_KEY:
            print("WARNING: No LLM API Key detected. Functionality Extraction will be limited.")
