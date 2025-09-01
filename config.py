import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
EURI_API_KEY = "euri-0d0f7d9990aaace6d3296a6970bc301f18bd04c09e3434fd8a94c024c4bab793"
EURI_API_URL = "https://api.euron.one/api/v1/euri/chat/completions"

# Embedding Model Configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ChromaDB Cloud Configuration
CHROMA_API_KEY = "ck-F6Yz5mvhgxvnPnZbohXj8ThAxbcrrgrGpNueaogdg2Ns"
CHROMA_TENANT = "3a0ae10f-51dd-474b-a8fb-8d05626bc9b0"
CHROMA_DATABASE = "euron"
COLLECTION_NAME = "documents"

# Streamlit Configuration
PAGE_TITLE = "RAG Chat Assistant"
PAGE_ICON = "🤖"

# File Processing
SUPPORTED_EXTENSIONS = ['.txt', '.pdf', '.docx', '.md', '.vtt']
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
