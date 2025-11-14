#!/usr/bin/env python3
"""
Main entry point for the Voice Bot application.
"""
import time
from .core.assistant import AIAssistant

def main():
    """Run the main application."""
    print("\n" + "=" * 50)
    print("DENTAL CLINIC AI RECEPTIONIST")
    print("=" * 50 + "\n")
    
    # Initialize the assistant
    assistant = AIAssistant()
    
    try:
        # Start the assistant
        assistant.start_listening()
        
        # Keep the main thread alive
        print("\nPress Ctrl+C to exit\n")
        while True:
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        assistant.stop_listening()
        print("Goodbye!")

if __name__ == "__main__":
    main()
