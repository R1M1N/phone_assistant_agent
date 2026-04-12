"""
Voice Processing Module
Handles speech-to-text, text-to-speech, and audio processing
"""
import asyncio
import logging
import numpy as np
import soundfile as sf
import io
from typing import Optional, Dict, Any, List, Union
from enum import Enum
from dataclasses import dataclass
import aiohttp
import aiofiles
from pathlib import Path

from ..config.settings import settings, VOICE_MODELS


logger = logging.getLogger(__name__)


class VoiceProvider(Enum):
    """Supported voice processing providers"""
    OPENAI_WHISPER = "openai_whisper"
    NVIDIA_PARAKEET = "nvidia_parakeet"
    NEUTTS = "neutts"
    CHATTERBOX = "chatterbox"
    OPENAI_TTS = "openai_tts"


@dataclass
class VoiceRequest:
    """Voice processing request"""
    audio_data: Optional[bytes] = None
    audio_file_path: Optional[str] = None
    text: Optional[str] = None
    language: str = "en"
    voice_id: Optional[str] = None
    model_provider: VoiceProvider = VoiceProvider.OPENAI_WHISPER
    model_name: str = "openai/whisper-large-v3"


@dataclass
class VoiceResponse:
    """Voice processing response"""
    content: str
    provider: VoiceProvider
    model_name: str
    confidence: float = 0.0
    duration: float = 0.0
    tokens_used: int = 0
    success: bool = True
    error: Optional[str] = None


class VoiceProcessor:
    """Main voice processing handler"""
    
    def __init__(self):
        self.models = VOICE_MODELS
        self.temp_dir = Path("data/audio/temp")
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    async def speech_to_text(
        self, 
        audio_data: bytes, 
        language: str = "en",
        provider: VoiceProvider = VoiceProvider.OPENAI_WHISPER,
        model_name: str = "openai/whisper-large-v3"
    ) -> VoiceResponse:
        """
        Convert speech to text
        
        Args:
            audio_data: Audio bytes to process
            language: Target language code
            provider: Speech-to-text provider
            model_name: Specific model name
            
        Returns:
            VoiceResponse with transcribed text
        """
        
        if provider == VoiceProvider.OPENAI_WHISPER:
            return await self._whisper_stt(audio_data, language, model_name)
        elif provider == VoiceProvider.NVIDIA_PARAKEET:
            return await self._parakeet_stt(audio_data, language, model_name)
        else:
            return await self._huggingface_stt(audio_data, language, model_name)
    
    async def text_to_speech(
        self, 
        text: str, 
        voice_id: str = "alloy",
        provider: VoiceProvider = VoiceProvider.OPENAI_TTS,
        model_name: str = "openai/tts-1"
    ) -> bytes:
        """
        Convert text to speech
        
        Args:
            text: Text to convert
            voice_id: Voice identifier
            provider: TTS provider
            model_name: Model to use
            
        Returns:
            Audio bytes
        """
        
        if provider == VoiceProvider.OPENAI_TTS:
            return await self._openai_tts(text, voice_id, model_name)
        elif provider == VoiceProvider.NEUTTS:
            return await self._neutts_tts(text, voice_id, model_name)
        elif provider == VoiceProvider.CHATTERBOX:
            return await self._chatterbox_tts(text, voice_id, model_name)
        else:
            return await self._huggingface_tts(text, voice_id, model_name)
    
    async def _whisper_stt(
        self, 
        audio_data: bytes, 
        language: str, 
        model_name: str
    ) -> VoiceResponse:
        """Whisper speech-to-text using OpenAI API"""
        
        try:
            # Save audio to temporary file
            temp_file = self.temp_dir / f"audio_{id(audio_data)}.wav"
            async with aiofiles.open(temp_file, 'wb') as f:
                await f.write(audio_data)
            
            # Call OpenAI Whisper API
            import openai
            client = openai.AsyncOpenAI()
            
            with open(temp_file, 'rb') as audio_file:
                transcript = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=language,
                    response_format="verbose_json"
                )
            
            # Clean up
            temp_file.unlink(missing_ok=True)
            
            return VoiceResponse(
                content=transcript.text,
                provider=VoiceProvider.OPENAI_WHISPER,
                model_name="whisper-1",
                confidence=transcript.get("confidence", 1.0)
            )
            
        except Exception as e:
            logger.error(f"Whisper STT failed: {e}")
            return VoiceResponse(
                content="",
                provider=VoiceProvider.OPENAI_WHISPER,
                model_name="whisper-1",
                success=False,
                error=str(e)
            )
    
    async def _parakeet_stt(
        self, 
        audio_data: bytes, 
        language: str, 
        model_name: str
    ) -> VoiceResponse:
        """NVIDIA Parakeet speech-to-text"""
        
        try:
            # This would use the NVIDIA Parakeet model via HuggingFace
            headers = {
                "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            # Convert audio to base64
            import base64
            audio_b64 = base64.b64encode(audio_data).decode()
            
            payload = {
                "inputs": audio_b64,
                "parameters": {
                    "language": language,
                    "model": model_name
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://api-inference.huggingface.co/models/nvidia/parakeet-tdt-0.6b-v3",
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        text = result.get("text", "")
                        
                        return VoiceResponse(
                            content=text,
                            provider=VoiceProvider.NVIDIA_PARAKEET,
                            model_name=model_name,
                            confidence=0.9  # Placeholder
                        )
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"Parakeet STT failed: {e}")
            return VoiceResponse(
                content="",
                provider=VoiceProvider.NVIDIA_PARAKEET,
                model_name=model_name,
                success=False,
                error=str(e)
            )
    
    async def _openai_tts(
        self, 
        text: str, 
        voice_id: str, 
        model_name: str
    ) -> bytes:
        """OpenAI text-to-speech"""
        
        try:
            import openai
            client = openai.AsyncOpenAI()
            
            response = await client.audio.speech.create(
                model="tts-1",
                voice=voice_id,
                input=text,
                format="wav"
            )
            
            # Read the audio content
            audio_data = b""
            async for chunk in response.iter_bytes():
                audio_data += chunk
            
            return audio_data
            
        except Exception as e:
            logger.error(f"OpenAI TTS failed: {e}")
            raise
    
    async def _neutts_tts(
        self, 
        text: str, 
        voice_id: str, 
        model_name: str
    ) -> bytes:
        """NeutTS text-to-speech via HuggingFace"""
        
        try:
            headers = {
                "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": text,
                "parameters": {
                    "voice": voice_id,
                    "model": model_name
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://api-inference.huggingface.co/models/neuphonic/neutts-air",
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status == 200:
                        audio_data = await response.read()
                        return audio_data
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"NeutTS TTS failed: {e}")
            raise
    
    async def _chatterbox_tts(
        self, 
        text: str, 
        voice_id: str, 
        model_name: str
    ) -> bytes:
        """Chatterbox text-to-speech via HuggingFace"""
        
        try:
            headers = {
                "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": text,
                "parameters": {
                    "voice": voice_id,
                    "model": model_name
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://api-inference.huggingface.co/models/ResembleAI/chatterbox",
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status == 200:
                        audio_data = await response.read()
                        return audio_data
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"Chatterbox TTS failed: {e}")
            raise
    
    async def _huggingface_stt(
        self, 
        audio_data: bytes, 
        language: str, 
        model_name: str
    ) -> VoiceResponse:
        """Generic HuggingFace speech-to-text"""
        
        try:
            headers = {
                "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            import base64
            audio_b64 = base64.b64encode(audio_data).decode()
            
            payload = {
                "inputs": audio_b64,
                "parameters": {
                    "language": language
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"https://api-inference.huggingface.co/models/{model_name}",
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        text = result.get("text", "")
                        
                        return VoiceResponse(
                            content=text,
                            provider=VoiceProvider.OPENAI_WHISPER,
                            model_name=model_name,
                            confidence=0.85  # Placeholder
                        )
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"HuggingFace STT failed: {e}")
            return VoiceResponse(
                content="",
                provider=VoiceProvider.OPENAI_WHISPER,
                model_name=model_name,
                success=False,
                error=str(e)
            )
    
    async def _huggingface_tts(
        self, 
        text: str, 
        voice_id: str, 
        model_name: str
    ) -> bytes:
        """Generic HuggingFace text-to-speech"""
        
        try:
            headers = {
                "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": text,
                "parameters": {
                    "voice": voice_id
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"https://api-inference.huggingface.co/models/{model_name}",
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status == 200:
                        audio_data = await response.read()
                        return audio_data
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            logger.error(f"HuggingFace TTS failed: {e}")
            raise
    
    def get_available_voices(self, provider: VoiceProvider) -> Dict[str, Any]:
        """Get available voices for a provider"""
        
        if provider == VoiceProvider.OPENAI_TTS:
            return {
                "alloy": "Neutral, balanced voice",
                "echo": "Male voice with clear articulation", 
                "fable": "British accent with character",
                "onyx": "Deep, authoritative male voice",
                "nova": "Young, energetic female voice",
                "shimmer": "Warm, professional female voice"
            }
        elif provider in [VoiceProvider.NEUTTS, VoiceProvider.CHATTERBOX]:
            return {
                "default": "Multiple voice options available",
                "voice_1": "Professional voice",
                "voice_2": "Casual voice"
            }
        else:
            return {"default": "Single default voice"}
    
    async def process_audio_file(
        self, 
        file_path: str, 
        operation: str = "stt",
        **kwargs
    ) -> Union[VoiceResponse, bytes]:
        """
        Process audio file (STT or TTS)
        
        Args:
            file_path: Path to audio file
            operation: 'stt' or 'tts'
            **kwargs: Additional parameters
            
        Returns:
            VoiceResponse for STT, audio bytes for TTS
        """
        
        if operation == "stt":
            # Read audio file
            async with aiofiles.open(file_path, 'rb') as f:
                audio_data = await f.read()
            
            return await self.speech_to_text(audio_data, **kwargs)
            
        else:
            # TTS operation
            text = kwargs.get("text", "")
            return await self.text_to_speech(text, **kwargs)


# Global voice processor instance
voice_processor = VoiceProcessor()