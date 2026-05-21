import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    FLASK_APP = os.getenv('FLASK_APP', 'app.py')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))

    LLM_API_BASE_URL = os.getenv('LLM_API_BASE_URL', 'http://localhost:11434/api/generate')
    LLM_MODEL = os.getenv('LLM_MODEL', 'llama3:8b')
    LLM_API_KEY = os.getenv('LLM_API_KEY', '')
    LLM_TIMEOUT = int(os.getenv('LLM_TIMEOUT', 120))

    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 10 * 1024 * 1024))
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'pdf').split(','))

    MAX_CHUNK_SIZE = int(os.getenv('MAX_CHUNK_SIZE', 4000))
    CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', 200))
    LONG_TEXT_THRESHOLD = int(os.getenv('LONG_TEXT_THRESHOLD', 8000))
    USE_LLM_FOR_SUMMARY = os.getenv('USE_LLM_FOR_SUMMARY', 'false').lower() == 'true'
    MAX_SUMMARY_CONTEXT_LENGTH = int(os.getenv('MAX_SUMMARY_CONTEXT_LENGTH', 6000))
