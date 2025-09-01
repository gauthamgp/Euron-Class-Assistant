# 🎓 Euron Class Assistant - RAG Chat Application

A clean, interactive RAG (Retrieval-Augmented Generation) chat application that lets you ask questions about your documents using AI.

## ✨ Features

- **Clean Dark UI** - Professional dark theme optimized for user experience
- **Smart Document Processing** - Supports TXT, PDF, DOCX, MD, and VTT files
- **AI-Powered Chat** - Uses Euri API for intelligent responses
- **Vector Search** - ChromaDB for fast document retrieval
- **Auto-Loading** - Documents are loaded automatically on startup
- **Source Citations** - Shows which documents were used for answers

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Add Your Documents
Place your documents in the `data/` folder. Supported formats:
- `.txt` - Text files
- `.pdf` - PDF documents  
- `.docx` - Word documents
- `.md` - Markdown files
- `.vtt` - Video subtitle files

### 3. Run the Application
```bash
streamlit run app.py
```

The app will automatically:
- Load all documents from the `data/` folder
- Create embeddings using HuggingFace models
- Start the chat interface at `http://localhost:8501`

## 📁 Project Structure

```
ragnewapp/
├── app.py              # Main Streamlit application
├── config.py           # Configuration settings
├── data_processor.py   # Document processing logic
├── llm_client.py       # Euri API integration
├── rag_system.py       # RAG orchestration
├── vector_store.py     # ChromaDB vector operations
├── requirements.txt    # Python dependencies
├── data/              # Your documents go here
│   ├── sample_document.txt
│   ├── machine_learning_guide.txt
│   └── deep_learning_basics.txt
└── [Cloud Storage]    # ChromaDB Cloud (no local files)
```

## 🔧 Configuration

The application uses:
- **Euri API** for AI responses
- **ChromaDB Cloud** for vector storage

Configuration in `config.py`:

```python
# Euri API
EURI_API_KEY = "euri-0d0f7d9990aaace6d3296a6970bc301f18bd04c09e3434fd8a94c024c4bab793"

# ChromaDB Cloud
CHROMA_API_KEY = "ck-F6Yz5mvhgxvnPnZbohXj8ThAxbcrrgrGpNueaogdg2Ns"
CHROMA_TENANT = "3a0ae10f-51dd-474b-a8fb-8d05626bc9b0"
CHROMA_DATABASE = "euron"
```

## 💬 How to Use

1. **Start the app** - Run `streamlit run app.py`
2. **Wait for loading** - Documents are processed automatically
3. **Start chatting** - Ask questions about your documents
4. **View sources** - Click on the "📚 Sources" expander to see which documents were used

### Example Questions:
- "What is machine learning?"
- "Summarize the key points from the documents"
- "Give me some practical examples"
- "Explain deep learning concepts"

## 🎯 Key Components

- **RAG System** - Combines document retrieval with AI generation
- **Vector Store** - Uses ChromaDB for semantic search
- **LLM Client** - Integrates with Euri API for responses
- **Data Processor** - Handles multiple file formats
- **Clean UI** - Streamlit-based chat interface

## 🛠️ Technical Details

- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2`
- **Vector DB**: ChromaDB Cloud
- **LLM**: Euri API (`gpt-4.1-nano` model)
- **UI Framework**: Streamlit with custom CSS
- **Text Chunking**: Overlapping chunks for better context

## 📝 Requirements

See `requirements.txt` for the complete list of dependencies:
- streamlit
- chromadb
- sentence-transformers
- requests
- python-dotenv
- And more...

## 🎨 UI Features

- **Dark Theme** - Easy on the eyes
- **Responsive Design** - Works on desktop and mobile
- **Loading Indicators** - Shows when AI is thinking
- **Source Attribution** - Displays document sources
- **Quick Actions** - Suggested questions to get started

---

Built with ❤️ for educational purposes using modern RAG techniques.