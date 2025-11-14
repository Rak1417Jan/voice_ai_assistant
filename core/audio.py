import speech_recognition as sr
from elevenlabs import generate, stream
from typing import Optional
import os
from pathlib import Path

class AudioHandler:
    """Handles all audio-related functionality including speech recognition and text-to-speech."""
    
    def __init__(self, elevenlabs_api_key: str):
        """Initialize the audio handler with API keys and audio settings."""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.elevenlabs_api_key = elevenlabs_api_key
        self._calibrate_microphone()
    
    def _calibrate_microphone(self):
        """Calibrate the microphone for ambient noise."""
        print("Calibrating microphone...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("✓ Microphone calibrated!")
    
    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """
        Listen for user input through the microphone.
        
        Args:
            timeout: Maximum seconds to wait for speech before timing out
            phrase_time_limit: Maximum seconds of speech to record
            
        Returns:
            str: Recognized text or None if no speech was detected
        """
        with self.microphone as source:
            try:
                print("\nListening...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout, 
                    phrase_time_limit=phrase_time_limit
                )
                print("Processing speech...")
                text = self.recognizer.recognize_google(audio)
                print(f"YOU: {text}")
                return text
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                print("\nNo speech detected or could not understand audio.")
                return None
            except sr.RequestError as e:
                print(f"\nError with the speech recognition service: {e}")
                return None
            except Exception as e:
                print(f"\nAn error occurred during speech recognition: {e}")
                return None
    
    def text_to_speech(self, text: str, voice_id: str, model: str) -> bool:
        """
        Convert text to speech and play it.
        
        Args:
            text: The text to convert to speech
            voice_id: The ElevenLabs voice ID to use
            model: The ElevenLabs model to use
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not text or not text.strip():
            print("Warning: Attempted to play empty audio")
            return False
            
        print(f"\nAI: {text}\n")
        print("Playing audio...")

        try:
            # Split long text into chunks to avoid timeouts
            max_chunk_length = 1000
            text_chunks = [text[i:i+max_chunk_length] for i in range(0, len(text), max_chunk_length)]
            
            for chunk in text_chunks:
                audio_stream = generate(
                    api_key=self.elevenlabs_api_key,
                    text=chunk,
                    voice=voice_id,
                    model=model,
                    stream=True
                )
                stream(audio_stream)
                
            print("Audio complete")
            print("-" * 50)
            return True
            
        except Exception as e:
            print(f"Audio error: {e}")
            import traceback
            traceback.print_exc()
            return False
