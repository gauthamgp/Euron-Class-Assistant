import streamlit as st
import time
from datetime import datetime
from rag_system import RAGSystem

# Page configuration
st.set_page_config(
    page_title="Euron Class Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simple dark theme CSS
st.markdown("""
<style>
    .main {
        background: #1a1a1a;
    }
    
    .stChatMessage {
        background: transparent !important;
    }
    
    .stChatInput textarea {
        background-color: #2d2d2d !important;
        color: white !important;
        border: 1px solid #404040 !important;
    }
    
    div[data-testid="stSidebar"] {
        background-color: #2d2d2d;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'rag_system' not in st.session_state:
    st.session_state.rag_system = RAGSystem()

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'documents_loaded' not in st.session_state:
    st.session_state.documents_loaded = False

# Auto-load documents function
def auto_load_documents():
    """Automatically load documents from the data folder"""
    data_folder = "./data"
    try:
        with st.spinner("🔄 Loading documents from data folder..."):
            result = st.session_state.rag_system.load_documents(data_folder)
            if result['success']:
                st.session_state.documents_loaded = True
                doc_count = result.get('documents_processed', 0)
                st.success(f"✅ Loaded {doc_count} documents successfully")
                return True
            else:
                error_msg = result.get('message', 'Unknown error')
                st.error(f"❌ Error loading documents: {error_msg}")
                return False
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
        return False

# Load documents on startup
if not st.session_state.documents_loaded:
    auto_load_documents()

# Sidebar
with st.sidebar:
    st.title("🎓 Euron Class Assistant")
    st.write("Your AI-powered learning companion")
    
    # System info
    if st.button("📊 System Info", use_container_width=True):
        info = st.session_state.rag_system.get_system_info()
        vector_info = info.get('vector_store', {})
        st.write("**Total documents:**", vector_info.get('total_documents', 0))
        st.write("**Collection:**", vector_info.get('collection_name', 'Unknown'))
        st.write("**Supported formats:**", ', '.join(info.get('supported_formats', [])))
    
    # Reload documents
    if st.button("🔄 Reload Documents", use_container_width=True):
        st.session_state.documents_loaded = False
        st.rerun()
    
    # Clear chat
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# Main chat interface
st.title("💬 Chat with your documents")

# Welcome message
if not st.session_state.chat_history:
    st.markdown("""
    <div style="text-align: center; padding: 50px 20px; color: #cccccc;">
        <div style="font-size: 64px; margin-bottom: 20px;">🎓</div>
        <div style="font-size: 28px; font-weight: 600; margin-bottom: 12px; color: #ffffff;">
            Welcome to Euron Class Assistant
        </div>
        <div style="font-size: 16px; color: #cccccc; line-height: 1.5;">
            Ask me anything about your documents and I'll provide detailed, helpful answers.
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick action buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("❓ What is machine learning?", use_container_width=True):
            st.session_state.quick_question = "What is machine learning?"
            st.rerun()
    with col2:
        if st.button("📚 Summarize documents", use_container_width=True):
            st.session_state.quick_question = "Summarize the key points from the documents"
            st.rerun()
    with col3:
        if st.button("💡 Show examples", use_container_width=True):
            st.session_state.quick_question = "Give me some practical examples from the documents"
            st.rerun()

# Display chat messages
for message in st.session_state.chat_history:
    if message['role'] == 'user':
        with st.chat_message("user"):
            st.write(message['content'])
    elif message['role'] == 'assistant':
        with st.chat_message("assistant"):
            st.markdown(message['content'])
            
            # Display sources if available
            if message.get('sources'):
                with st.expander("📚 Sources", expanded=False):
                    for source in message['sources']:
                        st.write(f"📄 **{source['file_name']}** (Relevance: {source.get('relevance_score', 'N/A')})")

# Handle chat input
if 'quick_question' in st.session_state:
    user_question = st.session_state.quick_question
    del st.session_state.quick_question
else:
    user_question = st.chat_input("Type your message here...")

if user_question and user_question.strip():
    # Add user message
    st.session_state.chat_history.append({
        'role': 'user',
        'content': user_question,
        'timestamp': datetime.now()
    })
    
    # Show thinking indicator and get response
    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            try:
                response = st.session_state.rag_system.ask_question(user_question)
                
                if response['success']:
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': response['answer'],
                        'sources': response['sources'],
                        'timestamp': datetime.now()
                    })
                else:
                    st.session_state.chat_history.append({
                        'role': 'assistant',
                        'content': response['answer'],
                        'sources': [],
                        'timestamp': datetime.now()
                    })
            except Exception as e:
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': f"Error: {str(e)}",
                    'sources': [],
                    'timestamp': datetime.now()
                })
    
    st.rerun()
