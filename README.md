# AI-Powered Dental Receptionist Voice Bot

🔑 **[Sign up for AssemblyAI's API](https://www.assemblyai.com/?utm_source=github&utm_medium=referral&utm_campaign=smitha)** to get a free API key and $50 in credits.

Build your very own AI-powered dental assistant! This project creates a real-time AI voice bot using Python, OpenAI, and ElevenLabs. The bot is designed to handle incoming calls, transcribe speech, generate intelligent responses, and provide a human-like conversational experience. Ideal for dental clinics, medical offices, and appointment scheduling.

## Features

- **Real-Time Speech Recognition**: Convert speech to text using Python's SpeechRecognition library
- **AI-Powered Responses**: Generate context-aware responses using OpenAI's GPT models
- **Natural Voice Synthesis**: Convert text responses to natural-sounding speech with ElevenLabs
- **Conversation Management**: Maintain context and history of conversations
- **Google Docs Integration**: Log conversations to a Google Doc for record-keeping
- **Local Database**: Store conversation history in a local SQLite database

## Prerequisites

- Python 3.8 or higher
- Microphone and speakers (or headset)
- API keys for required services (see below)

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/AssemblyAI-AI-Voice-Bot.git
   cd AssemblyAI-AI-Voice-Bot/voice_bot
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   If you don't have a requirements.txt, install the following packages:
   ```bash
   pip install openai python-dotenv python-dotenv speechrecognition elevenlabs google-api-python-client google-auth-oauthlib
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root with the following variables:
   ```
   OPENAI_API_KEY=your_openai_api_key
   ELEVENLABS_API_KEY=your_elevenlabs_api_key
   GOOGLE_CREDENTIALS_PATH=path/to/your/credentials.json
   GOOGLE_DOCUMENT_ID=your_google_doc_id
   ```

5. **Google Docs Integration (Optional)**
   - Enable the Google Docs API in the Google Cloud Console
   - Download the credentials JSON file and update the path in `.env`
   - Share your Google Doc with the service account email from your credentials

## Usage

1. **Run the application**
   ```bash
   python -m voice_bot
   ```

2. **Interact with the bot**
   - The bot will listen for your voice input
   - Speak clearly and wait for the response
   - The conversation will be logged to the database and optionally to Google Docs

3. **Conversation Flow**
   - The bot will ask for the patient's name, contact information, and dental concerns
   - It will remember these details throughout the conversation
   - The conversation will be saved for future reference

## Configuration

You can customize the bot's behavior by modifying the following settings in `config/settings.py`:

- `AI_SETTINGS`: Adjust the AI model, temperature, and system prompt
- `AUDIO_SETTINGS`: Configure voice ID and audio parameters
- `DATABASE_PATH`: Change the location of the SQLite database

## Troubleshooting

- **Microphone not working**: Ensure your microphone is properly connected and selected as the default input device
- **API errors**: Verify your API keys are correct and have sufficient credits
- **Google Docs integration**: Make sure the service account has edit permissions on the Google Doc

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [OpenAI](https://openai.com/) for the powerful language models
- [ElevenLabs](https://elevenlabs.io/) for high-quality text-to-speech
- [Google Docs API](https://developers.google.com/docs/api) for document integration

[![IMAGE ALT TEXT](https://img.youtube.com/vi/Nyo5m_glZXs/0.jpg)](https://www.youtube.com/watch?v=Nyo5m_glZXs)

