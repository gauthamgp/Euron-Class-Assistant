from data_processor import DataProcessor
from vector_store import VectorStore
from llm_client import LLMClient
from typing import List, Dict, Any
import os

class RAGSystem:
    """Main RAG system that orchestrates all components"""
    
    def __init__(self):
        self.data_processor = DataProcessor()
        self.vector_store = VectorStore()
        self.llm_client = LLMClient()
    
    def load_documents(self, folder_path: str) -> Dict[str, Any]:
        """Load and process documents from a folder"""
        try:
            # Process documents
            documents = self.data_processor.process_folder(folder_path)
            
            if not documents:
                return {
                    'success': False,
                    'message': f"No supported documents found in {folder_path}",
                    'documents_processed': 0
                }
            
            # Add to vector store
            self.vector_store.add_documents(documents)
            
            return {
                'success': True,
                'message': f"Successfully processed {len(documents)} documents",
                'documents_processed': len(documents),
                'documents': documents
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f"Error loading documents: {str(e)}",
                'documents_processed': 0
            }
    
    def ask_question(self, question: str, n_results: int = 8) -> Dict[str, Any]:
        """Ask a question and get an enhanced RAG response with better precision and examples"""
        try:
            # Search for relevant documents with more results for better context
            relevant_docs = self.vector_store.search(question, n_results)
            
            if not relevant_docs:
                return {
                    'success': False,
                    'answer': "I don't have enough information to answer your question. Please make sure you've uploaded some documents first.",
                    'relevant_docs': [],
                    'sources': []
                }
            
            # Filter and enhance relevant documents
            enhanced_docs = self._enhance_relevant_documents(question, relevant_docs)
            
            # Generate enhanced response using LLM
            answer = self.llm_client.generate_rag_response(question, enhanced_docs)
            
            # Prepare detailed sources information
            sources = []
            for doc in enhanced_docs:
                sources.append({
                    'file_name': doc['metadata']['file_name'],
                    'file_type': doc['metadata']['file_type'],
                    'relevance_score': round(1 - (doc['distance'] if doc['distance'] else 0), 3),
                    'content_preview': doc['content'][:100] + "..." if len(doc['content']) > 100 else doc['content']
                })
            
            return {
                'success': True,
                'answer': answer,
                'relevant_docs': enhanced_docs,
                'sources': sources
            }
            
        except Exception as e:
            return {
                'success': False,
                'answer': f"Error processing your question: {str(e)}",
                'relevant_docs': [],
                'sources': []
            }
    
    def _enhance_relevant_documents(self, question: str, relevant_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Enhance relevant documents by filtering and organizing them better"""
        
        # Sort by relevance (lower distance = higher relevance)
        sorted_docs = sorted(relevant_docs, key=lambda x: x.get('distance', 1.0))
        
        # Filter out very low relevance documents (distance > 0.8)
        filtered_docs = [doc for doc in sorted_docs if doc.get('distance', 1.0) < 0.8]
        
        # If we have too many documents, take the most relevant ones
        if len(filtered_docs) > 6:
            filtered_docs = filtered_docs[:6]
        
        # If we have too few documents, include some from the original list
        if len(filtered_docs) < 3 and len(sorted_docs) >= 3:
            filtered_docs = sorted_docs[:3]
        
        # Enhance document metadata with additional context
        enhanced_docs = []
        for doc in filtered_docs:
            enhanced_doc = doc.copy()
            
            # Add relevance score
            enhanced_doc['relevance_score'] = 1 - (doc.get('distance', 0))
            
            # Add content summary if not present
            if 'content_summary' not in enhanced_doc:
                content = doc.get('content', '')
                enhanced_doc['content_summary'] = content[:200] + "..." if len(content) > 200 else content
            
            enhanced_docs.append(enhanced_doc)
        
        return enhanced_docs
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get information about the current system state"""
        collection_info = self.vector_store.get_collection_info()
        
        return {
            'vector_store': collection_info,
            'supported_formats': self.data_processor.supported_extensions
        }
    
    def clear_knowledge_base(self) -> Dict[str, Any]:
        """Clear all documents from the knowledge base"""
        try:
            self.vector_store.clear_collection()
            return {
                'success': True,
                'message': "Knowledge base cleared successfully"
            }
        except Exception as e:
            return {
                'success': False,
                'message': f"Error clearing knowledge base: {str(e)}"
            }
