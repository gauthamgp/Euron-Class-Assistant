import os
import PyPDF2
from docx import Document
from typing import List, Dict, Any
import config
import re

class DataProcessor:
    """Handles processing of different file types and text extraction"""
    
    def __init__(self):
        self.supported_extensions = config.SUPPORTED_EXTENSIONS
    
    def read_text_file(self, file_path: str) -> str:
        """Read text from a .txt or .md file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error reading text file {file_path}: {e}")
            return ""
    
    def read_pdf_file(self, file_path: str) -> str:
        """Extract text from a PDF file"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error reading PDF file {file_path}: {e}")
            return ""
    
    def read_docx_file(self, file_path: str) -> str:
        """Extract text from a Word document"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error reading DOCX file {file_path}: {e}")
            return ""
    
    def read_vtt_file(self, file_path: str) -> str:
        """Extract text from a VTT subtitle file"""
        try:
            text = ""
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
                
            # Skip WEBVTT header and empty lines
            content_lines = []
            for line in lines:
                line = line.strip()
                # Skip WEBVTT, timestamps, and empty lines
                if (line and 
                    not line.startswith('WEBVTT') and 
                    not re.match(r'^\d{2}:\d{2}:\d{2}\.\d{3} --> \d{2}:\d{2}:\d{2}\.\d{3}$', line) and
                    not line.isdigit()):
                    content_lines.append(line)
            
            # Join all content lines
            text = ' '.join(content_lines)
            return text
        except Exception as e:
            print(f"Error reading VTT file {file_path}: {e}")
            return ""
    
    def read_chat_recording_file(self, file_path: str) -> str:
        """Extract text from chat recording files with timestamps"""
        try:
            text = ""
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            
            # Extract messages from chat format: timestamp\tSpeaker:\tMessage
            messages = []
            for line in lines:
                line = line.strip()
                if line and '\t' in line:
                    parts = line.split('\t')
                    if len(parts) >= 3:
                        # Extract just the message content (skip timestamp and speaker)
                        message = parts[2].strip()
                        if message:
                            messages.append(message)
            
            # Join all messages
            text = ' '.join(messages)
            return text
        except Exception as e:
            print(f"Error reading chat recording file {file_path}: {e}")
            return ""
    
    def process_file(self, file_path: str) -> Dict[str, Any]:
        """Process a single file and return its content with metadata"""
        file_extension = os.path.splitext(file_path)[1].lower()
        file_name = os.path.basename(file_path)
        
        # Check if it's a supported extension or special file type
        if file_extension not in self.supported_extensions:
            # Check for special file types
            if file_extension == '.vtt':
                content = self.read_vtt_file(file_path)
            elif 'RecordingnewChat' in file_name or 'Recording' in file_name:
                content = self.read_chat_recording_file(file_path)
            else:
                return None
        else:
            # Extract text based on file type
            if file_extension in ['.txt', '.md']:
                content = self.read_text_file(file_path)
            elif file_extension == '.pdf':
                content = self.read_pdf_file(file_path)
            elif file_extension == '.docx':
                content = self.read_docx_file(file_path)
            else:
                content = ""
        
        if not content.strip():
            return None
        
        return {
            'file_name': file_name,
            'file_path': file_path,
            'content': content,
            'file_type': file_extension
        }
    
    def process_folder(self, folder_path: str) -> List[Dict[str, Any]]:
        """Process all supported files in a folder"""
        documents = []
        
        if not os.path.exists(folder_path):
            print(f"Folder {folder_path} does not exist")
            return documents
        
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                file_path = os.path.join(root, file)
                file_extension = os.path.splitext(file)[1].lower()
                
                # Check if it's a supported file type
                is_supported = (file_extension in self.supported_extensions or 
                              file_extension == '.vtt' or 
                              'Recording' in file)
                
                if is_supported:
                    document = self.process_file(file_path)
                    if document:
                        documents.append(document)
        
        return documents
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # If this is not the first chunk, include some overlap
            if start > 0:
                start = start - overlap
            
            chunk = text[start:end]
            chunks.append(chunk)
            start = end
        
        return chunks
