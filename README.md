# Phone Assistant Agent 🤖📞

An intelligent phone assistant that can handle calls, process documents, book appointments, conduct interviews, and automate various administrative tasks.

## Features

- **📞 Phone Call Handling**: Answer calls, have conversations, handle appointments
- **📄 Document Processing**: Scan and analyze resumes, contracts, and other documents  
- **🗓️ Calendar Integration**: Schedule meetings, sync with Google Calendar/Outlook
- **✈️ Travel & Restaurant Booking**: Book flights, hotels, restaurant reservations
- **💬 Interview Management**: Conduct structured interviews with candidates
- **🤖 AI-Powered**: Multiple AI model support (OpenAI, Gemini, Claude, local models)
- **🔄 Fallback System**: Cloud API to local model switching
- **🌐 Web Interface**: Modern, responsive web application

## Architecture

```
phone_assistant_agent/
├── backend/
│   ├── api/                 # FastAPI routes
│   ├── core/               # Core business logic
│   ├── services/           # External integrations
│   ├── models/             # AI model integration
│   ├── utils/              # Utility functions
├── frontend/               # React/Vue web interface
├── docs/                   # Documentation
└── config/                 # Configuration files
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the backend
python -m uvicorn backend.main:app --reload

# Start the frontend
cd frontend && npm install && npm run dev
```

## Supported AI Models

### Cloud APIs
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- Google (Gemini)
- Deepseek
- Qwen

### Local Models (HuggingFace/Ollama)
- Qwen3-0.6B (General tasks)
- Qwen3-VL-8B/2B (Vision tasks)
- Maya-Research Maya1 (Conversational AI)
- Microsoft Fara-7B (Document processing)
- NVIDIA Nemotron-Parse (Document parsing)
- Parakeet-TDT (Speech processing)
- Whisper Large v3 (Speech-to-text)
- NeutTS/TTS (Text-to-speech)

## Phone Integration

**Recommended**: Twilio for VoIP integration
- Free tier available
- Excellent documentation
- Multiple API endpoints
- International support

## Contributing

This is an open-source project. Contributions are welcome!