from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Dict, Any
import os
from datetime import datetime

class GoogleDocsLogger:
    """Handles logging conversations to Google Docs."""
    
    # Define the required OAuth scopes
    SCOPES = ['https://www.googleapis.com/auth/documents']
    
    def __init__(self, credentials_path: str, document_id: str):
        """
        Initialize the Google Docs logger.
        
        Args:
            credentials_path: Path to the service account JSON key file
            document_id: ID of the Google Doc to update (from the URL)
        """
        if not os.path.exists(credentials_path):
            raise FileNotFoundError(f"Credentials file not found: {credentials_path}")
            
        self.credentials = service_account.Credentials.from_service_account_file(
            credentials_path, 
            scopes=self.SCOPES
        )
        self.service = build('docs', 'v1', credentials=self.credentials)
        self.document_id = document_id
    
    def _get_document(self) -> Dict[str, Any]:
        """
        Retrieve the current state of the document.
        
        Returns:
            Dict containing the document content and metadata
        """
        try:
            return self.service.documents().get(documentId=self.document_id).execute()
        except HttpError as error:
            print(f"Error retrieving document: {error}")
            raise
    
    def _add_page_break(self) -> None:
        """Add a page break to the document."""
        requests = [{
            'insertPageBreak': {
                'location': {
                    'index': 1  # Insert at the beginning of the document
                }
            }
        }]
        
        try:
            self.service.documents().batchUpdate(
                documentId=self.document_id,
                body={'requests': requests}
            ).execute()
        except HttpError as error:
            print(f"Error adding page break: {error}")
            raise
    
    def log_conversation(self, messages: List[Dict[str, str]]) -> bool:
        """
        Log a conversation to the Google Doc.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            
        Returns:
            bool: True if logging was successful, False otherwise
        """
        if not messages:
            print("No messages to log")
            return False
            
        print("\n=== Starting Google Docs Logging ===")
        print(f"Document ID: {self.document_id}")
        print(f"Number of messages to log: {len(messages)}")
        
        try:
            # Check if we need to add a page break (if not the first entry)
            doc = self._get_document()
            if doc and 'body' in doc and 'content' in doc['body']:
                # Check if document has content (other than the initial empty paragraph)
                if len(doc['body']['content']) > 1:
                    print("Adding page break before new conversation...")
                    self._add_page_break()
            
            # Prepare the text to insert
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            text = f"\n\n=== Conversation ({timestamp}) ===\n\n"
            
            for message in messages:
                role = message.get('role', 'unknown').capitalize()
                content = message.get('content', '')
                text += f"{role}: {content}\n\n"
            
            print(f"Prepared text to insert ({len(text)} characters)")
            
            # Insert the text at the beginning of the document
            requests = [{
                'insertText': {
                    'location': {
                        'index': 1  # Insert at the beginning
                    },
                    'text': text
                }
            }]
            
            print("Sending update request to Google Docs API...")
            result = self.service.documents().batchUpdate(
                documentId=self.document_id,
                body={'requests': requests}
            ).execute()
            
            print("✓ Successfully logged conversation to Google Docs")
            return True
            
        except Exception as e:
            print(f"Error logging to Google Docs: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def clear_document(self) -> bool:
        """
        Clear all content from the document.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # First, get the document structure
            doc = self._get_document()
            if not doc or 'body' not in doc or 'content' not in doc['body']:
                print("Invalid document structure")
                return False
            
            # Find all elements to delete
            requests = []
            for element in doc['body']['content']:
                if 'paragraph' in element:
                    # Delete the paragraph's text
                    if 'elements' in element['paragraph']:
                        for i, elem in enumerate(element['paragraph']['elements']):
                            if 'textRun' in elem and 'content' in elem['textRun']:
                                if elem['textRun']['content'].strip():
                                    requests.append({
                                        'deleteContentRange': {
                                            'range': {
                                                'startIndex': element['startIndex'] + i,
                                                'endIndex': element['endIndex']
                                            }
                                        }
                                    })
            
            # If there's anything to delete, execute the requests
            if requests:
                self.service.documents().batchUpdate(
                    documentId=self.document_id,
                    body={'requests': requests}
                ).execute()
            
            print("✓ Document cleared successfully")
            return True
            
        except Exception as e:
            print(f"Error clearing document: {e}")
            return False
