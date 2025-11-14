from typing import Optional, Dict, Any, List
import threading
import time
import os
from openai import OpenAI
from .conversation import ConversationManager
from .audio import AudioHandler
from ..services.database import ConversationDB
from ..services.gdocs_integration import GoogleDocsLogger
from ..config.settings import (
    OPENAI_API_KEY, ELEVENLABS_API_KEY, AI_SETTINGS, AUDIO_SETTINGS,
    GOOGLE_CREDENTIALS_PATH, GOOGLE_DOCUMENT_ID
)

class AIAssistant:
    """Main AI Assistant class that orchestrates the conversation and services."""
    
    def __init__(self):
        """Initialize the AI Assistant with all necessary components."""
        print("Initializing AI Assistant...")
        
        # Initialize services
        self.db = ConversationDB()
        self.audio_handler = AudioHandler(ELEVENLABS_API_KEY)
        self.openai_client = OpenAI(api_key=OPENAI_API_KEY)
        
        # Initialize Google Docs logger if configured
        self.gdocs_logger = None
        self._init_gdocs_logger()
        
        # Initialize conversation
        self.conversation = self._load_or_create_conversation()
        
        # Threading
        self.is_listening = False
        self.listen_thread = None
        
        print("✓ AI Assistant ready!\n")
    
    def _init_gdocs_logger(self):
        """Initialize Google Docs logger if credentials are available."""
        if GOOGLE_CREDENTIALS_PATH and GOOGLE_DOCUMENT_ID and os.path.exists(GOOGLE_CREDENTIALS_PATH):
            try:
                self.gdocs_logger = GoogleDocsLogger(GOOGLE_CREDENTIALS_PATH, GOOGLE_DOCUMENT_ID)
                print("✓ Google Docs logger initialized")
            except Exception as e:
                print(f"⚠ Could not initialize Google Docs logger: {e}")
        else:
            print("⚠ Google Docs logging not configured")
    
    def _load_or_create_conversation(self) -> ConversationManager:
        """Load an existing conversation or create a new one."""
        # Try to load the latest conversation from the database
        saved_conversation = self.db.get_latest_conversation()
        
        if saved_conversation:
            print("✓ Loaded previous conversation from database")
            return ConversationManager.from_json(
                saved_conversation,
                AI_SETTINGS["system_prompt"]
            )
        else:
            print("✓ Started a new conversation")
            return ConversationManager(AI_SETTINGS["system_prompt"])
    
    def start_listening(self):
        """Start the continuous listening loop in a separate thread."""
        if self.is_listening:
            return
            
        self.is_listening = True
        print("Microphone active. Speak now!")
        print("-" * 50)
        
        # Start listening in background thread
        self.listen_thread = threading.Thread(target=self._listening_loop)
        self.listen_thread.daemon = True
        self.listen_thread.start()
    
    def _listening_loop(self):
        """Main loop for continuous listening."""
        while self.is_listening:
            user_text = self.audio_handler.listen()
            if user_text:
                self.process_user_input(user_text)
    
    def process_user_input(self, user_text: str):
        """Process user input and generate a response."""
        # Add user message to conversation
        self.conversation.add_message("user", user_text)
        
        # Extract any user details from the message
        self.conversation.extract_user_details(user_text)
        
        # Save the conversation
        self._save_conversation()
        
        # Generate AI response
        ai_response = self._generate_ai_response()
        
        # Speak the response
        if ai_response:
            self.audio_handler.text_to_speech(
                ai_response,
                AUDIO_SETTINGS["voice_id"],
                AUDIO_SETTINGS["model"]
            )
    
    def _generate_ai_response(self) -> Optional[str]:
        """Generate a response using OpenAI's API."""
        print("\nGenerating AI response...")
        
        try:
            response = self.openai_client.chat.completions.create(
                model=AI_SETTINGS["model"],
                messages=self.conversation.get_messages(),
                temperature=AI_SETTINGS["temperature"],
                max_tokens=AI_SETTINGS["max_tokens"]
            )
            
            ai_response = response.choices[0].message.content
            self.conversation.add_message("assistant", ai_response)
            self._save_conversation()
            
            return ai_response
            
        except Exception as e:
            error_msg = f"Error generating AI response: {e}"
            print(error_msg)
            return "I'm sorry, I encountered an error. Please try again."
    
    def _save_conversation(self):
        """Save the current conversation to the database."""
        try:
            # Only save if we have at least one user message
            if any(msg.role == "user" for msg in self.conversation.messages):
                self.db.save_conversation(self.conversation.to_json())
        except Exception as e:
            print(f"Error saving conversation: {e}")
    
    def stop_listening(self):
        """Stop listening and perform cleanup."""
        if not self.is_listening:
            return
            
        print("\n=== Stopping listener and saving data ===")
        self.is_listening = False
        
        # Wait for thread to finish
        if self.listen_thread and self.listen_thread.is_alive():
            self.listen_thread.join(timeout=2)
        
        try:
            # Save to local database
            print("Saving conversation to database...")
            self._save_conversation()
            
            # Log to Google Docs if configured
            if self.gdocs_logger and len(self.conversation.messages) > 1:
                print("Logging conversation to Google Docs...")
                try:
                    self.gdocs_logger.log_conversation(
                        [msg.to_dict() for msg in self.conversation.messages[1:]]  # Skip system prompt
                    )
                    print("✓ Successfully logged to Google Docs")
                except Exception as e:
                    print(f"⚠ Could not log to Google Docs: {e}")
            
        except Exception as e:
            print(f"Error during shutdown: {e}")
            import traceback
            traceback.print_exc()
        finally:
            print("Cleanup complete")
    
    def __del__(self):
        """Ensure cleanup on object destruction."""
        if hasattr(self, 'is_listening') and self.is_listening:
            self.stop_listening()
