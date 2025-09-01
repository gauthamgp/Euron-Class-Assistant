import chromadb
from sentence_transformers import SentenceTransformer
import os
from typing import List, Dict, Any
import config

class VectorStore:
    """Handles ChromaDB operations and embeddings"""
    
    def __init__(self):
        self.embedding_model = SentenceTransformer(config.EMBEDDING_MODEL)
        
        # Try to initialize ChromaDB Cloud Client, fallback to local if fails
        try:
            print("🌐 Attempting to connect to ChromaDB Cloud...")
            self.client = chromadb.CloudClient(
                api_key=config.CHROMA_API_KEY,
                tenant=config.CHROMA_TENANT,
                database=config.CHROMA_DATABASE
            )
            print("✅ Connected to ChromaDB Cloud successfully!")
        except Exception as e:
            print(f"⚠️ Failed to connect to ChromaDB Cloud: {str(e)}")
            print("🔄 Falling back to local ChromaDB...")
            # Fallback to local persistent client
            self.client = chromadb.PersistentClient(path="./chroma_db")
            print("✅ Connected to local ChromaDB successfully!")
            
        self.collection = self._get_or_create_collection()
    
    def _get_or_create_collection(self):
        """Get existing collection or create a new one"""
        try:
            collection = self.client.get_collection(config.COLLECTION_NAME)
            print(f"Using existing collection: {config.COLLECTION_NAME}")
        except:
            collection = self.client.create_collection(
                name=config.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"Created new collection: {config.COLLECTION_NAME}")
        return collection
    
    def add_documents(self, documents: List[Dict[str, Any]], chunk_size: int = 2000):
        """Add documents to the vector store with chunking"""
        from data_processor import DataProcessor
        
        processor = DataProcessor()
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        for doc in documents:
            # Chunk the document content
            chunks = processor.chunk_text(doc['content'], chunk_size)
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{doc['file_name']}_chunk_{i}"
                all_ids.append(chunk_id)
                all_chunks.append(chunk)
                all_metadatas.append({
                    'file_name': doc['file_name'],
                    'file_path': doc['file_path'],
                    'file_type': doc['file_type'],
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                })
        
        # Add chunks to collection with network error handling
        if all_chunks:
            try:
                self.collection.add(
                    documents=all_chunks,
                    metadatas=all_metadatas,
                    ids=all_ids
                )
                print(f"Added {len(all_chunks)} chunks to vector store")
            except Exception as network_error:
                if "Quota exceeded" in str(network_error) or "getaddrinfo failed" in str(network_error):
                    print(f"⚠️ Cloud error: {str(network_error)}")
                    print("🔄 Switching to local ChromaDB...")
                    # Switch to local client on network failure
                    self.client = chromadb.PersistentClient(path="./chroma_db")
                    self.collection = self._get_or_create_collection()
                    # Try again with local client
                    self.collection.add(
                        documents=all_chunks,
                        metadatas=all_metadatas,
                        ids=all_ids
                    )
                    print(f"Added {len(all_chunks)} chunks to local vector store")
                else:
                    raise Exception(f"Failed to add documents: {str(network_error)}")
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents with network error handling"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                results = self.collection.query(
                    query_texts=[query],
                    n_results=n_results
                )
                
                # Format results
                formatted_results = []
                if results['documents'] and results['documents'][0]:
                    for i, doc in enumerate(results['documents'][0]):
                        formatted_results.append({
                            'content': doc,
                            'metadata': results['metadatas'][0][i],
                            'distance': results['distances'][0][i] if 'distances' in results else None
                        })
                
                return formatted_results
            except Exception as network_error:
                if attempt < max_retries - 1:
                    print(f"⚠️ Search network error (attempt {attempt + 1}/{max_retries}): {str(network_error)}")
                    print("🔄 Switching to local ChromaDB...")
                    # Switch to local client on network failure
                    self.client = chromadb.PersistentClient(path="./chroma_db")
                    self.collection = self._get_or_create_collection()
                    continue
                else:
                    print(f"❌ Failed to search after {max_retries} attempts")
                    return []
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        try:
            count = self.collection.count()
            return {
                'total_documents': count,
                'collection_name': config.COLLECTION_NAME
            }
        except Exception as e:
            return {
                'total_documents': 0,
                'collection_name': config.COLLECTION_NAME,
                'error': str(e)
            }
    
    def clear_collection(self):
        """Clear all documents from the collection"""
        try:
            self.client.delete_collection(config.COLLECTION_NAME)
            self.collection = self._get_or_create_collection()
            print("Collection cleared successfully")
        except Exception as e:
            print(f"Error clearing collection: {e}")
