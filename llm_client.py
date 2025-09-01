import requests
import json
from typing import List, Dict, Any
import config
import socket

class LLMClient:
    """Handles communication with the Euri API"""
    
    def __init__(self):
        self.api_key = config.EURI_API_KEY
        self.api_url = config.EURI_API_URL
        self.model = "gpt-4.1-nano"
        self.max_tokens = 2000  # Increased for better responses
        self.temperature = 0.7
    
    def check_connectivity(self) -> Dict[str, Any]:
        """Check if the API endpoint is reachable"""
        try:
            # Extract hostname from URL
            hostname = self.api_url.split('/')[2]
            
            # Try to resolve the hostname
            socket.gethostbyname(hostname)
            
            # Try a simple connection test
            response = requests.get(f"https://{hostname}", timeout=5)
            return {
                'success': True,
                'message': f"✅ Successfully connected to {hostname}"
            }
        except socket.gaierror as e:
            return {
                'success': False,
                'message': f"❌ DNS resolution failed for {hostname}: {str(e)}"
            }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'message': f"❌ Connection failed: {str(e)}"
            }
        except Exception as e:
            return {
                'success': False,
                'message': f"❌ Unexpected error: {str(e)}"
            }
    
    def generate_response(self, messages: List[Dict[str, str]], context: str = "") -> str:
        """Generate a response using the Euri API"""
        
        # Check connectivity first
        connectivity = self.check_connectivity()
        if not connectivity['success']:
            return f"🌐 Network Error: {connectivity['message']}\n\n💡 Troubleshooting tips:\n• Check your internet connection\n• Verify the API endpoint is correct\n• Try using a different network\n• Contact support if the issue persists"
        
        # Prepare the system message with context if provided
        system_message = {
            "role": "system",
            "content": "You are a helpful AI assistant. Answer questions based on the provided context. If the context doesn't contain relevant information, say so politely."
        }
        
        if context:
            system_message["content"] += f"\n\nContext: {context}"
        
        # Prepare the API request
        payload = {
            "messages": [system_message] + messages,
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'choices' in data and len(data['choices']) > 0:
                    return data['choices'][0]['message']['content']
                else:
                    return "Sorry, I couldn't generate a response. Please try again."
            else:
                error_msg = f"API Error: {response.status_code}"
                if response.text:
                    try:
                        error_data = response.json()
                        if 'error' in error_data:
                            error_msg += f" - {error_data['error']}"
                    except:
                        error_msg += f" - {response.text}"
                
                return f"Error communicating with the AI service: {error_msg}"
                
        except requests.exceptions.Timeout:
            return "⏰ Request timed out. Please try again."
        except requests.exceptions.ConnectionError as e:
            return f"🌐 Connection Error: Unable to connect to the AI service. Please check your internet connection and try again.\n\nError details: {str(e)}"
        except requests.exceptions.RequestException as e:
            return f"🌐 Network Error: {str(e)}\n\n💡 Please check your internet connection and try again."
        except Exception as e:
            return f"❌ Unexpected error: {str(e)}"
    
    def generate_rag_response(self, query: str, relevant_docs: List[Dict[str, Any]]) -> str:
        """Generate an enhanced RAG response with better precision, examples, and documentation"""
        
        if not relevant_docs:
            return "I don't have enough information to answer your question. Please make sure you've uploaded some documents first."
        
        # Prepare context from relevant documents
        context_parts = []
        for i, doc in enumerate(relevant_docs, 1):
            context_parts.append(f"Document {i} ({doc['metadata']['file_name']}):\n{doc['content']}\n")
        
        context = "\n".join(context_parts)
        
        # Enhanced system prompt for better responses
        enhanced_system_prompt = """You are an expert AI assistant specializing in providing comprehensive, precise, and helpful answers. When answering questions:

1. **Be Precise**: Provide accurate, detailed information based on the context
2. **Include Examples**: Where appropriate, provide practical examples to illustrate concepts
3. **Add Documentation**: Include relevant code snippets, commands, or documentation when helpful
4. **Structure Well**: Use clear headings, bullet points, and formatting for readability
5. **Be Comprehensive**: Cover all relevant aspects of the question
6. **Cite Sources**: Reference the specific documents you're using for information

Format your responses with:
- Clear headings using markdown
- Code blocks for examples and commands
- Bullet points for lists
- Bold text for important concepts
- Step-by-step instructions when applicable

Always base your answer on the provided context, but enhance it with your knowledge to make it more helpful and comprehensive."""

        # Create the user message with enhanced instructions
        user_message = {
            "role": "user",
            "content": f"""Please provide a comprehensive answer to this question: **{query}**

Based on the provided context, create a detailed response that includes:
- A clear, precise answer to the question
- Practical examples where applicable
- Relevant code snippets or commands if helpful
- Step-by-step instructions if needed
- Additional helpful information that would benefit the user

If the context doesn't contain enough information to answer the question completely, acknowledge this and provide what you can based on the available information."""
        }
        
        # Prepare the API request with enhanced system prompt
        payload = {
            "messages": [
                {"role": "system", "content": enhanced_system_prompt},
                {"role": "user", "content": f"Context from documents:\n\n{context}\n\n{user_message['content']}"}
            ],
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": 0.7
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=45  # Increased timeout for better responses
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'choices' in data and len(data['choices']) > 0:
                    return data['choices'][0]['message']['content']
                else:
                    return "Sorry, I couldn't generate a response. Please try again."
            else:
                error_msg = f"API Error: {response.status_code}"
                if response.text:
                    try:
                        error_data = response.json()
                        if 'error' in error_data:
                            error_msg += f" - {error_data['error']}"
                    except:
                        error_msg += f" - {response.text}"
                
                return f"Error communicating with the AI service: {error_msg}"
                
        except requests.exceptions.Timeout:
            return "⏰ Request timed out. Please try again."
        except requests.exceptions.ConnectionError as e:
            return f"🌐 Connection Error: Unable to connect to the AI service. Please check your internet connection and try again.\n\nError details: {str(e)}"
        except requests.exceptions.RequestException as e:
            return f"🌐 Network Error: {str(e)}\n\n💡 Please check your internet connection and try again."
        except Exception as e:
            return f"❌ Unexpected error: {str(e)}"
