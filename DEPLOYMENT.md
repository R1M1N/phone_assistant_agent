# Phone Assistant Agent - Deployment Guide

This guide will help you set up and deploy the Phone Assistant Agent system.

## 🚀 Quick Start

### Prerequisites

- Python 3.8+ 
- Node.js 16+
- npm or yarn
- Internet connection for API calls

### 1. Backend Setup

```bash
# Navigate to the project directory
cd phone_assistant_agent

# Install Python dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Edit .env file with your API keys
# Minimum required: OPENAI_API_KEY for basic functionality
```

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Start development server
npm run dev
```

### 3. Start Backend Server

```bash
# From the backend directory
cd phone_assistant_agent
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Access the Application

Open your browser to: `http://localhost:3000`

## 🔧 Configuration

### Required API Keys

1. **OpenAI API Key** (Required for AI chat and speech processing)
   - Get from: https://platform.openai.com/api-keys
   - Minimum: GPT-4o access

2. **Twilio Account** (Required for phone calls)
   - Sign up: https://www.twilio.com/try-twilio
   - Get Account SID and Auth Token
   - Purchase a phone number

### Optional API Keys (for extended features)

3. **Anthropic Claude API**
   - Get from: https://console.anthropic.com/

4. **Google API Key**
   - Get from: https://console.cloud.google.com/

5. **HuggingFace API Key**
   - Get from: https://huggingface.co/settings/tokens

### Local Models Setup (Optional)

Install Ollama for local AI models:

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull models
ollama pull qwen2
ollama pull llama2
ollama pull mistral
```

## 📱 Features Overview

### 🤖 AI Chat
- Multi-model support (OpenAI, Claude, Gemini, local models)
- Real-time conversation with voice input
- Context awareness and memory

### 📞 Phone Call Management
- Incoming call handling with Twilio
- Context-aware responses
- Call transcription and analysis
- Call scheduling and follow-ups

### 📄 Document Processing
- PDF, Word, text file support
- OCR for image documents
- Resume interview preparation
- Contract and legal document analysis
- Multi-language support

### 🎤 Voice Tools
- Speech-to-text with multiple providers
- Text-to-speech with various voices
- Real-time voice processing
- Audio file handling

## 🏗️ Architecture

```
Phone Assistant Agent
├── Backend (FastAPI)
│   ├── AI Models Integration
│   ├── Phone Call Management
│   ├── Document Processing
│   ├── Voice Processing
│   └── API Endpoints
├── Frontend (React)
│   ├── Dashboard
│   ├── Chat Interface
│   ├── Call Management
│   ├── Document Processor
│   └── Settings
└── External Services
    ├── Twilio (Phone)
    ├── OpenAI (AI & Voice)
    ├── Anthropic (AI)
    ├── Google (AI)
    └── Local Models (Ollama)
```

## 🔒 Security

### Environment Variables
- All sensitive data stored in `.env` file
- API keys never logged or exposed
- CORS properly configured

### Best Practices
- Use HTTPS in production
- Implement proper authentication
- Rate limiting on API endpoints
- Input validation and sanitization

## 🚀 Production Deployment

### Option 1: Docker Deployment

```dockerfile
# Create Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Option 2: Cloud Deployment

#### Render.com
1. Connect your GitHub repository
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables in dashboard

#### Railway
1. Install Railway CLI: `npm install -g @railway/cli`
2. Login: `railway login`
3. Deploy: `railway up`

#### Heroku
```bash
# Install Heroku CLI
pip install gunicorn
echo "web: uvicorn backend.main:app --host 0.0.0.0 --port \$PORT" > Procfile
git add .
git commit -m "Deploy to Heroku"
heroku create your-app-name
heroku config:set OPENAI_API_KEY=your-key
git push heroku main
```

### Frontend Deployment (Netlify/Vercel)

```bash
# Build for production
cd frontend
npm run build

# Deploy dist/ folder to Netlify/Vercel
```

## 📊 Monitoring and Logging

### Health Checks
- `/api/v1/health` - System health status
- Call statistics and metrics
- API response time monitoring

### Logging
- Application logs: `logs/phone_assistant.log`
- Error tracking and debugging
- Performance metrics

## 🧪 Testing

### Backend Tests
```bash
# Run tests
pytest backend/tests/

# Run with coverage
pytest --cov=backend backend/tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🛠️ Troubleshooting

### Common Issues

1. **API Connection Failed**
   - Check API keys in `.env` file
   - Verify internet connection
   - Check API service status

2. **Phone Calls Not Working**
   - Verify Twilio credentials
   - Check phone number format (+1234567890)
   - Ensure webhook URL is accessible

3. **Voice Processing Fails**
   - Check microphone permissions
   - Verify audio format compatibility
   - Check API quota limits

4. **Document Upload Fails**
   - Check file size limits (50MB default)
   - Verify supported file types
   - Check storage permissions

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
uvicorn backend.main:app --reload
```

## 📚 API Documentation

Once the backend is running, visit:
- Interactive docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 🆘 Support

For issues and questions:
1. Check the troubleshooting guide
2. Search existing issues
3. Create a new issue with detailed description
4. Include error logs and configuration details

---