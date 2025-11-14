import sqlite3
import json
from typing import Optional
from pathlib import Path

class ConversationDB:
    """Handles database operations for conversation storage."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the database connection.
        
        Args:
            db_path: Path to the SQLite database file. If None, uses the default path.
        """
        if db_path is None:
            from ..config.settings import DATABASE_PATH
            db_path = DATABASE_PATH
            
        # Ensure the directory exists
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize the database schema if it doesn't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    messages TEXT NOT NULL
                )
            ''')
            conn.commit()
    
    def save_conversation(self, messages_json: str) -> int:
        """
        Save a conversation to the database.
        
        Args:
            messages_json: JSON string of conversation messages
            
        Returns:
            int: The ID of the saved conversation
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO conversations (messages) VALUES (?);',
                (messages_json,)
            )
            conn.commit()
            return cursor.lastrowid
    
    def get_latest_conversation(self) -> Optional[str]:
        """
        Retrieve the most recent conversation from the database.
        
        Returns:
            Optional[str]: JSON string of the conversation messages, or None if no conversations exist
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT messages FROM conversations 
                ORDER BY created_at DESC 
                LIMIT 1
            ''')
            result = cursor.fetchone()
            return result[0] if result else None
    
    def get_conversation_by_id(self, conversation_id: int) -> Optional[str]:
        """
        Retrieve a specific conversation by its ID.
        
        Args:
            conversation_id: The ID of the conversation to retrieve
            
        Returns:
            Optional[str]: JSON string of the conversation messages, or None if not found
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT messages FROM conversations WHERE id = ?',
                (conversation_id,)
            )
            result = cursor.fetchone()
            return result[0] if result else None
    
    def get_all_conversations(self, limit: int = 10) -> list:
        """
        Retrieve a list of recent conversations.
        
        Args:
            limit: Maximum number of conversations to return
            
        Returns:
            list: List of tuples containing (id, created_at, message_count)
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, created_at, 
                       json_array_length(messages, '$') as message_count
                FROM conversations 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            return cursor.fetchall()
    
    def delete_conversation(self, conversation_id: int) -> bool:
        """
        Delete a conversation by its ID.
        
        Args:
            conversation_id: The ID of the conversation to delete
            
        Returns:
            bool: True if the conversation was deleted, False otherwise
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'DELETE FROM conversations WHERE id = ?',
                (conversation_id,)
            )
            conn.commit()
            return cursor.rowcount > 0
    
    def clear_all_conversations(self) -> int:
        """
        Delete all conversations from the database.
        
        Returns:
            int: Number of conversations deleted
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM conversations')
            count = cursor.fetchone()[0]
            cursor.execute('DELETE FROM conversations')
            conn.commit()
            return count
