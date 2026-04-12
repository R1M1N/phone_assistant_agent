"""
Main FastAPI application for Phone Assistant Agent
"""
import logging
import asyncio
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import uvicorn

from .config.settings import settings
from .models.ai_models import ai_manager, ModelProvider
from .models.voice_models import voice_processor, VoiceProvider
from .services.call_manager import call_manager, CallContext
from .services.document_processor import document_processor, DocumentType, ProcessingMode


# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(settings.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Intelligent Phone Assistant Agent",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for API requests/responses
class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = None
    model_provider: Optional[str] = None
    model_name: Optional[str] = None


class ChatResponse(BaseModel):
    content: str
    provider: str
    model_name: str
    tokens_used: int
    response_time: float
    success: bool = True
    error: Optional[str] = None


class CallRequest(BaseModel):
    from_number: str
    to_number: str
    call_sid: str


class CallSpeechRequest(BaseModel):
    call_sid: str
    speech_result: str
    confidence: float = 0.0


class DocumentProcessRequest(BaseModel):
    document_type: str
    processing_mode: str
    instructions: Optional[str] = None


class InterviewPrepRequest(BaseModel):
    job_description: Optional[str] = None


# API Routes

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Phone Assistant Agent API",
        "version": settings.VERSION,
        "status": "active",
        "features": [
            "AI Chat Support",
            "Phone Call Handling", 
            "Document Processing",
            "Voice Processing",
            "Calendar Integration",
            "Booking Services"
        ]
    }


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "ai_models": "active",
            "voice_processing": "active",
            "call_manager": "active",
            "document_processor": "active"
        }
    }


# AI Chat Endpoints
@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat with AI models"""
    try:
        start_time = asyncio.get_event_loop().time()
        
        # Determine model provider
        model_provider = ModelProvider.OPENAI
        if request.model_provider:
            try:
                model_provider = ModelProvider(request.model_provider.lower())
            except ValueError:
                pass
        
        response = await ai_manager.generate_response(
            prompt=request.message,
            model_provider=model_provider,
            model_name=request.model_name,
            system_prompt=request.context
        )
        
        response_time = asyncio.get_event_loop().time() - start_time
        
        return ChatResponse(
            content=response.content,
            provider=response.provider.value,
            model_name=response.model_name,
            tokens_used=response.tokens_used,
            response_time=response_time,
            success=response.success,
            error=response.error
        )
        
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/models")
async def get_available_models():
    """Get list of available AI models"""
    models = ai_manager.get_available_models()
    return {
        "cloud_models": models,
        "default_model": settings.DEFAULT_MODEL,
        "fallback_enabled": settings.LOCAL_MODEL_FALLBACK
    }


@app.get("/api/v1/voices")
async def get_available_voices():
    """Get list of available voices for TTS"""
    voices = {}
    for provider in VoiceProvider:
        try:
            voices[provider.value] = voice_processor.get_available_voices(provider)
        except Exception as e:
            logger.warning(f"Failed to get voices for {provider.value}: {e}")
    
    return {"voices": voices}


# Phone Call Endpoints
@app.post("/api/v1/calls/incoming")
async def handle_incoming_call(request: CallRequest):
    """Handle incoming call and return TwiML"""
    try:
        twiml_response = await call_manager.handle_incoming_call(
            from_number=request.from_number,
            to_number=request.to_number,
            call_sid=request.call_sid
        )
        
        return JSONResponse(
            content={"twiml": twiml_response},
            media_type="application/xml"
        )
        
    except Exception as e:
        logger.error(f"Incoming call handling error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/calls/handle-speech")
async def handle_call_speech(request: CallSpeechRequest):
    """Handle speech input from call"""
    try:
        twiml_response = await call_manager.handle_speech_input(
            call_sid=request.call_sid,
            speech_result=request.speech_result,
            confidence=request.confidence
        )
        
        return JSONResponse(
            content={"twiml": twiml_response},
            media_type="application/xml"
        )
        
    except Exception as e:
        logger.error(f"Speech handling error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/calls/retry")
async def retry_speech_input():
    """Retry speech input"""
    twiml = '<Response><Gather input="speech" action="/api/v1/calls/handle-speech" method="POST" speechTimeout="auto"><Say>Could you please repeat your request?</Say></Gather></Response>'
    return JSONResponse(content={"twiml": twiml}, media_type="application/xml")


@app.post("/api/v1/calls/end/{call_sid}")
async def end_call(call_sid: str, reason: str = "normal_end"):
    """End a call"""
    try:
        call_manager.end_call(call_sid, reason)
        return {"status": "call_ended", "call_sid": call_sid}
    except Exception as e:
        logger.error(f"Call ending error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/calls/stats")
async def get_call_statistics():
    """Get call statistics"""
    stats = call_manager.get_call_statistics()
    return stats


@app.get("/api/v1/calls/active")
async def get_active_calls():
    """Get list of active calls"""
    active_calls = {}
    for call_id, call_session in call_manager.active_calls.items():
        active_calls[call_id] = call_session.to_dict()
    
    return {"active_calls": active_calls}


# Voice Processing Endpoints
@app.post("/api/v1/voice/speech-to-text")
async def speech_to_text(
    audio: UploadFile = File(...),
    language: str = Form("en"),
    provider: str = Form("openai_whisper"),
    model_name: str = Form("openai/whisper-large-v3")
):
    """Convert speech to text"""
    try:
        audio_data = await audio.read()
        
        voice_response = await voice_processor.speech_to_text(
            audio_data=audio_data,
            language=language,
            provider=VoiceProvider(provider),
            model_name=model_name
        )
        
        return {
            "transcription": voice_response.content,
            "confidence": voice_response.confidence,
            "provider": voice_response.provider.value,
            "model_name": voice_response.model_name,
            "duration": voice_response.duration,
            "success": voice_response.success,
            "error": voice_response.error
        }
        
    except Exception as e:
        logger.error(f"Speech-to-text error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/voice/text-to-speech")
async def text_to_speech(
    text: str = Form(...),
    voice_id: str = Form("alloy"),
    provider: str = Form("openai_tts"),
    model_name: str = Form("openai/tts-1")
):
    """Convert text to speech"""
    try:
        audio_data = await voice_processor.text_to_speech(
            text=text,
            voice_id=voice_id,
            provider=VoiceProvider(provider),
            model_name=model_name
        )
        
        # Return audio file
        return FileResponse(
            content=audio_data,
            media_type="audio/wav",
            filename="speech_output.wav"
        )
        
    except Exception as e:
        logger.error(f"Text-to-speech error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Document Processing Endpoints
@app.post("/api/v1/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form("general"),
    processing_mode: str = Form("summary")
):
    """Upload and process document"""
    try:
        # Validate file
        if file.size and file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File too large")
        
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.SUPPORTED_DOCUMENT_TYPES:
            raise HTTPException(status_code=415, detail="Unsupported file type")
        
        # Save file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        file_path = settings.UPLOAD_DIR / filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Process document
        result = await document_processor.process_document(
            file_path=str(file_path),
            document_type=DocumentType(document_type),
            processing_mode=ProcessingMode(processing_mode)
        )
        
        return {
            "success": result.success,
            "file_info": {
                "filename": filename,
                "original_name": file.filename,
                "file_size": result.metadata.file_size,
                "file_type": result.metadata.file_type,
                "pages": result.metadata.pages
            },
            "processing_result": {
                "summary": result.summary,
                "key_points": result.key_points,
                "entities": result.entities,
                "sentiment": result.sentiment,
                "confidence": result.confidence,
                "processing_time": result.processing_time,
                "suggestions": result.suggestions,
                "error": result.error
            }
        }
        
    except Exception as e:
        logger.error(f"Document processing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/documents/resume-interview")
async def resume_interview_prep(
    file: UploadFile = File(...),
    job_description: Optional[str] = Form(None)
):
    """Process resume for interview preparation"""
    try:
        # Save file temporarily
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        file_path = settings.UPLOAD_DIR / filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Process resume for interview
        result = await document_processor.process_resume_for_interview(
            file_path=str(file_path),
            job_description=job_description
        )
        
        return {
            "success": True,
            "file_info": {
                "filename": filename,
                "original_name": file.filename
            },
            "interview_prep": result
        }
        
    except Exception as e:
        logger.error(f"Resume interview prep error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Calendar Integration Endpoints
@app.get("/api/v1/calendar/events")
async def get_calendar_events():
    """Get calendar events (placeholder)"""
    # Placeholder for calendar integration
    return {
        "events": [],
        "calendar_connected": False,
        "message": "Calendar integration not configured"
    }


@app.post("/api/v1/calendar/events")
async def create_calendar_event(event_data: Dict[str, Any]):
    """Create calendar event (placeholder)"""
    # Placeholder for calendar integration
    return {
        "success": False,
        "message": "Calendar integration not configured"
    }


# Booking Service Endpoints
@app.get("/api/v1/bookings/flights/search")
async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    return_date: Optional[str] = None
):
    """Search for flights (placeholder)"""
    return {
        "flights": [],
        "booking_service": "not_configured",
        "message": "Flight booking service not configured"
    }


@app.get("/api/v1/bookings/restaurants/search")
async def search_restaurants(
    location: str,
    cuisine: Optional[str] = None,
    date: Optional[str] = None,
    time: Optional[str] = None,
    party_size: int = 2
):
    """Search for restaurants (placeholder)"""
    return {
        "restaurants": [],
        "booking_service": "not_configured",
        "message": "Restaurant booking service not configured"
    }


# WebSocket endpoints for real-time features
@app.websocket("/ws/chat")
async def websocket_chat(websocket):
    """WebSocket endpoint for real-time chat"""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            
            response = await ai_manager.generate_response(prompt=message)
            
            await websocket.send_json({
                "content": response.content,
                "provider": response.provider.value,
                "model_name": response.model_name,
                "success": response.success
            })
            
    except Exception as e:
        logger.error(f"WebSocket chat error: {e}")
        await websocket.close()


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "status_code": 500}
    )


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Startup event"""
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    
    # Create necessary directories
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
    
    # Initialize services
    logger.info("Initializing AI models...")
    logger.info("Initializing voice processing...")
    logger.info("Starting call manager...")
    
    logger.info("Phone Assistant Agent started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event"""
    logger.info(f"Shutting down {settings.PROJECT_NAME}")


# Static files (for frontend)
if Path("frontend").exists():
    app.mount("/static", StaticFiles(directory="frontend/dist"), name="static")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )