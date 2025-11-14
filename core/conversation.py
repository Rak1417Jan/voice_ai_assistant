from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import json

@dataclass
class Message:
    """Represents a single message in the conversation."""
    role: str  # 'system', 'user', or 'assistant'
    content: str
    
    def to_dict(self) -> Dict:
        """Convert message to dictionary format."""
        return {"role": self.role, "content": self.content}

class ConversationManager:
    """Manages the conversation history and user details."""
    
    def __init__(self, system_prompt: str):
        """Initialize with a system prompt."""
        self.messages: List[Message] = [
            Message(role="system", content=system_prompt)
        ]
        self.user_details = {
            "name": "Not provided",
            "phone": "Not provided",
            "email": "Not provided",
            "concerns": "Not mentioned"
        }
    
    def add_message(self, role: str, content: str) -> None:
        """Add a new message to the conversation."""
        if not content or not content.strip():
            return
        self.messages.append(Message(role=role, content=content))
    
    def get_messages(self) -> List[Dict]:
        """Get all messages as a list of dictionaries."""
        return [msg.to_dict() for msg in self.messages]
    
    def update_user_details(self, **details) -> None:
        """Update user details from the conversation."""
        for key, value in details.items():
            if key in self.user_details and value:
                self.user_details[key] = value
        
        # Update system prompt with latest user details
        self._update_system_prompt()
    
    def _update_system_prompt(self) -> None:
        """Update the system prompt with current user details."""
        if self.messages and self.messages[0].role == "system":
            self.messages[0].content = self.messages[0].content.format(
                name=self.user_details["name"],
                phone=self.user_details["phone"],
                email=self.user_details["email"],
                concerns=self.user_details["concerns"]
            )
    
    def extract_user_details(self, text: str) -> None:
        """Extract user details from conversation text."""
        text = text.lower()
        details = {}
        
        # Extract name
        if "my name is" in text:
            name = text.split("my name is")[1].strip().split()[0].capitalize()
            details["name"] = name
        elif "this is" in text:
            name = text.split("this is")[1].strip().split()[0].capitalize()
            details["name"] = name
            
        # Extract phone number
        if "my number is" in text:
            phone = "".join(filter(str.isdigit, text.split("my number is")[-1]))
            if phone:
                details["phone"] = phone
        elif "phone number is" in text:
            phone = "".join(filter(str.isdigit, text.split("phone number is")[-1]))
            if phone:
                details["phone"] = phone
                
        # Extract email
        if "@" in text:
            email = [word for word in text.split() if "@" in word]
            if email:
                details["email"] = email[0]
        
        if details:
            self.update_user_details(**details)
    
    def to_json(self) -> str:
        """Convert conversation to JSON string."""
        return json.dumps([asdict(msg) for msg in self.messages])
    
    @classmethod
    def from_json(cls, json_str: str, system_prompt: str) -> 'ConversationManager':
        """Create a ConversationManager from a JSON string."""
        manager = cls(system_prompt)
        try:
            messages = json.loads(json_str)
            manager.messages = [
                Message(role=msg["role"], content=msg["content"])
                for msg in messages
                if "role" in msg and "content" in msg
            ]
            # Extract user details from the system prompt if it exists
            if manager.messages and manager.messages[0].role == "system":
                manager._extract_from_system_prompt(manager.messages[0].content)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading conversation: {e}")
        return manager
    
    def _extract_from_system_prompt(self, system_prompt: str) -> None:
        """Extract user details from system prompt."""
        lines = system_prompt.split('\n')
        details = {}
        
        for line in lines:
            line = line.strip()
            if line.startswith('- Name:') and 'Not provided' not in line:
                details['name'] = line.split('Name:')[1].strip()
            elif line.startswith('- Phone:') and 'Not provided' not in line:
                details['phone'] = line.split('Phone:')[1].strip()
            elif line.startswith('- Email:') and 'Not provided' not in line:
                details['email'] = line.split('Email:')[1].strip()
            elif line.startswith('- Dental concerns:') and 'Not mentioned' not in line:
                details['concerns'] = line.split('Dental concerns:')[1].strip()
        
        if details:
            self.user_details.update(details)
