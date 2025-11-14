import sys
import time
from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout, 
                            QWidget, QLabel, QTextEdit, QHBoxLayout)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from voice_bot.core.assistant import AIAssistant
from voice_bot.config.settings import AI_SETTINGS, AUDIO_SETTINGS

class VoiceBotThread(QThread):
    """Thread to run the voice bot in the background."""
    update_signal = pyqtSignal(str, str)  # (role, message)
    
    def __init__(self):
        super().__init__()
        self.assistant = None
        self.is_running = False
    
    def run(self):
        """Main thread loop."""
        self.is_running = True
        self.assistant = AIAssistant()
        self.assistant.audio_handler = CustomAudioHandler(
            self.assistant.audio_handler, 
            self.update_signal
        )
        self.assistant.start_listening()
        
        while self.is_running:
            time.sleep(0.1)
    
    def stop(self):
        """Stop the voice bot thread."""
        self.is_running = False
        if self.assistant:
            self.assistant.stop_listening()
        self.wait()

class CustomAudioHandler:
    """Wrapper around AudioHandler to capture speech for the UI."""
    def __init__(self, original_handler, update_signal):
        self.original_handler = original_handler
        self.update_signal = update_signal
    
    def __getattr__(self, name):
        return getattr(self.original_handler, name)
    
    def listen(self):
        """Capture user speech and emit signal."""
        text = self.original_handler.listen()
        if text:
            self.update_signal.emit("user", text)
        return text
    
    def text_to_speech(self, text, voice_id, model):
        """Convert text to speech and emit signal."""
        self.update_signal.emit("assistant", text)
        return self.original_handler.text_to_speech(text, voice_id, model)

class VoiceBotUI(QMainWindow):
    """Main application window for the Voice Bot UI."""
    def __init__(self):
        super().__init__()
        self.voice_thread = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Dental Clinic AI Receptionist")
        self.setMinimumSize(600, 500)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Title
        title = QLabel("Dental Clinic AI Receptionist")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            padding: 15px;
            text-align: center;
        """)
        layout.addWidget(title)
        
        # Conversation display
        self.conversation_display = QTextEdit()
        self.conversation_display.setReadOnly(True)
        self.conversation_display.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ccc;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
                min-height: 300px;
            }
        """)
        layout.addWidget(self.conversation_display)
        
        # Button container
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 10, 0, 10)
        
        # Start button
        self.start_button = QPushButton("Start Conversation")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 16px;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        self.start_button.clicked.connect(self.start_conversation)
        
        # Stop button
        self.stop_button = QPushButton("Stop Conversation")
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 16px;
                min-width: 150px;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
            QPushButton:hover:enabled {
                background-color: #d32f2f;
            }
        """)
        self.stop_button.clicked.connect(self.stop_conversation)
        
        button_layout.addStretch()
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        button_layout.addStretch()
        
        layout.addWidget(button_container)
        
        # Status bar
        self.statusBar().showMessage("Ready")
        
        # Set the style for the main window
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #333;
            }
        """)
    
    def update_conversation(self, role, text):
        """Update the conversation display with new messages."""
        if role == "user":
            prefix = "You: "
            color = "#2c3e50"
        else:
            prefix = "AI: "
            color = "#2980b9"
        
        self.conversation_display.append(f'<span style="color: {color}; font-weight: bold;">{prefix}</span> {text}')
        self.conversation_display.verticalScrollBar().setValue(
            self.conversation_display.verticalScrollBar().maximum()
        )
    
    def start_conversation(self):
        """Start the voice bot conversation."""
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.conversation_display.clear()
        self.statusBar().showMessage("Listening...")
        
        # Start the voice bot in a separate thread
        self.voice_thread = VoiceBotThread()
        self.voice_thread.update_signal.connect(self.update_conversation)
        self.voice_thread.finished.connect(self.conversation_ended)
        self.voice_thread.start()
    
    def stop_conversation(self):
        """Stop the voice bot conversation."""
        if self.voice_thread:
            self.voice_thread.stop()
            self.voice_thread = None
        
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.statusBar().showMessage("Conversation ended")
    
    def conversation_ended(self):
        """Handle the end of a conversation."""
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.statusBar().showMessage("Conversation ended")
    
    def closeEvent(self, event):
        """Handle window close event."""
        if self.voice_thread and self.voice_thread.isRunning():
            self.voice_thread.stop()
        event.accept()

def main():
    """Main function to run the application."""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show the main window
    window = VoiceBotUI()
    window.show()
    
    # Run the application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
