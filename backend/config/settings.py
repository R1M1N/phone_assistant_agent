"""
Configuration settings for Phone Assistant Agent
"""
import os
from typing import List, Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Phone Assistant Agent"
    VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    # Database
    DATABASE_URL: str = Field(default="sqlite:///./phone_assistant.db", env="DATABASE_URL")
    
    # Phone/VoIP Configuration
    TWILIO_ACCOUNT_SID: Optional[str] = Field(None, env="TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: Optional[str] = Field(None, env="TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER: Optional[str] = Field(None, env="TWILIO_PHONE_NUMBER")
    
    # AI Model APIs
    OPENAI_API_KEY: Optional[str] = Field(None, env="OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    GOOGLE_API_KEY: Optional[str] = Field(None, env="GOOGLE_API_KEY")
    DEEPSEEK_API_KEY: Optional[str] = Field(None, env="DEEPSEEK_API_KEY")
    QWEN_API_KEY: Optional[str] = Field(None, env="QWEN_API_KEY")
    
    # Local Model Configuration
    OLLAMA_HOST: str = "http://localhost:11434"
    ENABLE_LOCAL_MODELS: bool = True
    LOCAL_MODEL_FALLBACK: bool = True
    
    # Calendar Integration
    GOOGLE_CALENDAR_CLIENT_ID: Optional[str] = Field(None, env="GOOGLE_CALENDAR_CLIENT_ID")
    GOOGLE_CALENDAR_CLIENT_SECRET: Optional[str] = Field(None, env="GOOGLE_CALENDAR_CLIENT_SECRET")
    OUTLOOK_CLIENT_ID: Optional[str] = Field(None, env="OUTLOOK_CLIENT_ID")
    OUTLOOK_CLIENT_SECRET: Optional[str] = Field(None, env="OUTLOOK_CLIENT_SECRET")
    
    # File Processing
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_DIR: str = "data/uploads"
    SUPPORTED_DOCUMENT_TYPES: List[str] = [".pdf", ".docx", ".txt", ".md"]
    
    # Booking Services
    AMADEUS_API_KEY: Optional[str] = Field(None, env="AMADEUS_API_KEY")
    AMADEUS_API_SECRET: Optional[str] = Field(None, env="AMADEUS_API_SECRET")
    OPENAI_RESTAURANT_API: Optional[str] = Field(None, env="OPENAI_RESTAURANT_API")
    
    # Web Interface
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # AI Model Settings
    DEFAULT_MODEL: str = "gpt-4o"
    ENABLE_MULTI_MODEL: bool = True
    MODEL_TIMEOUT: int = 30
    
    # Conversation Settings
    MAX_CONVERSATION_TURNS: int = 50
    CONTEXT_WINDOW: int = 4000
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/phone_assistant.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()


# Model configurations
AI_MODELS = {
    "cloud": {
        "openai": {
            "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"],
            "api_key_env": "OPENAI_API_KEY",
            "base_url": "https://api.openai.com/v1",
            "supports_streaming": True
        },
        "anthropic": {
            "models": ["claude-3-sonnet", "claude-3-haiku", "claude-3-opus"],
            "api_key_env": "ANTHROPIC_API_KEY",
            "base_url": "https://api.anthropic.com",
            "supports_streaming": True
        },
        "google": {
            "models": ["gemini-1.5-pro", "gemini-1.5-flash"],
            "api_key_env": "GOOGLE_API_KEY",
            "base_url": "https://generativelanguage.googleapis.com",
            "supports_streaming": False
        },
        "qwen": {
            "models": ["qwen-plus", "qwen-turbo", "qwen-max"],
            "api_key_env": "QWEN_API_KEY",
            "base_url": "https://dashscope.aliyuncs.com/api/v1",
            "supports_streaming": True
        }
    },
    "local": {
        "ollama": {
            "base_url": "http://localhost:11434",
            "models": [
                "qwen3-0.6b",
                "qwen3-8b",
                "qwen3-2b-vl",
                "maya1",
                "fara-7b"
            ]
        },
        "huggingface": {
            "base_url": "https://api-inference.huggingface.co",
            "models": [
                "Qwen/Qwen3-0.6B",
                "microsoft/Fara-7B",
                "maya-research/maya1",
                "openai/whisper-large-v3"
            ]
        }
    }
}


# Voice processing models from your list
VOICE_MODELS = {
    "speech_to_text": [
        {
            "name": "Whisper Large v3",
            "model_id": "openai/whisper-large-v3",
            "type": "huggingface",
            "languages": ["en", "zh", "es", "fr", "de", "ja"],
            "accuracy": "high"
        },
        {
            "name": "Parakeet TDT 0.6B",
            "model_id": "nvidia/parakeet-tdt-0.6b-v3", 
            "type": "huggingface",
            "languages": ["en"],
            "accuracy": "medium"
        }
    ],
    "text_to_speech": [
        {
            "name": "NeutTS Air",
            "model_id": "neuphonic/neutts-air",
            "type": "huggingface",
            "voices": ["multiple"],
            "quality": "high"
        },
        {
            "name": "Chatterbox",
            "model_id": "ResembleAI/chatterbox",
            "type": "huggingface", 
            "voices": ["multiple"],
            "quality": "high"
        },
        {
            "name": "OpenAudio S1 Mini",
            "model_id": "fishaudio/openaudio-s1-mini",
            "type": "huggingface",
            "voices": ["single"],
            "quality": "medium"
        }
    ],
    "conversation": [
        {
            "name": "Maya1",
            "model_id": "maya-research/maya1",
            "type": "huggingface",
            "capabilities": ["conversation", "general"],
            "context_length": 4096
        },
        {
            "name": "Fara-7B",
            "model_id": "microsoft/Fara-7B",
            "type": "huggingface",
            "capabilities": ["document_processing", "general"],
            "context_length": 8192
        }
    ],
    "document_processing": [
        {
            "name": "NVIDIA Nemotron Parse v1.1",
            "model_id": "nvidia/NVIDIA-Nemotron-Parse-v1.1",
            "type": "huggingface",
            "capabilities": ["document_parsing", "ocr"],
            "accuracy": "high"
        },
        {
            "name": "Qwen3-VL-8B",
            "model_id": "Qwen/Qwen3-VL-8B-Instruct",
            "type": "huggingface",
            "capabilities": ["vision", "document_understanding", "ocr"],
            "accuracy": "high"
        },
        {
            "name": "Qwen3-VL-2B",
            "model_id": "Qwen/Qwen3-VL-2B-Instruct",
            "type": "huggingface",
            "capabilities": ["vision", "document_understanding", "ocr"],
            "accuracy": "medium"
        }
    ]
}