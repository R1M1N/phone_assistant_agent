"""
AI Model Integration Layer
Handles both cloud APIs and local models with automatic fallback
"""
import asyncio
import json
import logging
import aiohttp
import openai
from typing import Dict, Any, Optional, List, AsyncGenerator
from enum import Enum
from dataclasses import dataclass
from ..config.settings import settings, AI_MODELS


logger = logging.getLogger(__name__)


class ModelProvider(Enum):
    """Supported AI model providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    QWEN = "qwen"
    OLLAMA = "ollama"
    HUGGINGFACE = "huggingface"


@dataclass
class ModelResponse:
    """Standard response format from AI models"""
    content: str
    provider: ModelProvider
    model_name: str
    tokens_used: int = 0
    response_time: float = 0.0
    success: bool = True
    error: Optional[str] = None


class AIModelManager:
    """Manages multiple AI models with fallback support"""
    
    def __init__(self):
        self.cloud_apis = {}
        self.local_models = {}
        self.fallback_enabled = settings.LOCAL_MODEL_FALLBACK
        self.default_model = settings.DEFAULT_MODEL
        
        # Initialize API clients
        self._init_cloud_clients()
        self._init_local_clients()
    
    def _init_cloud_clients(self):
        """Initialize cloud API clients"""
        try:
            # OpenAI
            if settings.OPENAI_API_KEY:
                openai.api_key = settings.OPENAI_API_KEY
                self.cloud_apis[ModelProvider.OPENAI] = openai
            
            # Other APIs would be initialized here
            # (Anthropic, Google, Qwen, etc.)
            
        except Exception as e:
            logger.error(f"Failed to initialize cloud APIs: {e}")
    
    def _init_local_clients(self):
        """Initialize local model clients"""
        try:
            # Ollama client initialization
            if settings.ENABLE_LOCAL_MODELS:
                self.local_models[ModelProvider.OLLAMA] = OllamaClient(settings.OLLAMA_HOST)
                self.local_models[ModelProvider.HUGGINGFACE] = HuggingFaceClient()
        except Exception as e:
            logger.error(f"Failed to initialize local models: {e}")
    
    async def generate_response(
        self, 
        prompt: str, 
        model_provider: ModelProvider = ModelProvider.OPENAI,
        model_name: str = None,
        system_prompt: str = None,
        context: List[Dict[str, str]] = None,
        **kwargs
    ) -> ModelResponse:
        """
        Generate response using specified model or fallback to available models
        
        Args:
            prompt: User input prompt
            model_provider: Preferred model provider
            model_name: Specific model name
            system_prompt: System instructions for the model
            context: Previous conversation context
            **kwargs: Additional parameters
        
        Returns:
            ModelResponse with generated content
        """
        start_time = asyncio.get_event_loop().time()
        
        # Try preferred model first
        model_sequence = [model_provider]
        
        # Add fallback models if enabled
        if self.fallback_enabled:
            model_sequence.extend([
                ModelProvider.OPENAI, ModelProvider.ANTHROPIC, 
                ModelProvider.GOOGLE, ModelProvider.QWEN,
                ModelProvider.OLLAMA, ModelProvider.HUGGINGFACE
            ])
            
            # Remove duplicates while preserving order
            model_sequence = list(dict.fromkeys(model_sequence))
        
        last_error = None
        for provider in model_sequence:
            try:
                response = await self._call_model(
                    provider, model_name, prompt, system_prompt, context, **kwargs
                )
                if response.success:
                    response.response_time = asyncio.get_event_loop().time() - start_time
                    return response
                last_error = response.error
                
            except Exception as e:
                last_error = str(e)
                logger.warning(f"Model {provider.value} failed: {e}")
                continue
        
        # All models failed
        return ModelResponse(
            content="I'm sorry, I'm having trouble processing your request right now. Please try again later.",
            provider=ModelProvider.OPENAI,
            model_name="error_fallback",
            response_time=asyncio.get_event_loop().time() - start_time,
            success=False,
            error=last_error or "All models unavailable"
        )
    
    async def _call_model(
        self,
        provider: ModelProvider,
        model_name: str,
        prompt: str,
        system_prompt: str,
        context: List[Dict[str, str]],
        **kwargs
    ) -> ModelResponse:
        """Call specific model provider"""
        
        if provider == ModelProvider.OPENAI:
            return await self._call_openai(model_name, prompt, system_prompt, context, **kwargs)
        elif provider == ModelProvider.ANTHROPIC:
            return await self._call_anthropic(model_name, prompt, system_prompt, context, **kwargs)
        elif provider == ModelProvider.GOOGLE:
            return await self._call_google(model_name, prompt, system_prompt, context, **kwargs)
        elif provider == ModelProvider.QWEN:
            return await self._call_qwen(model_name, prompt, system_prompt, context, **kwargs)
        elif provider == ModelProvider.OLLAMA:
            return await self._call_ollama(model_name, prompt, system_prompt, context, **kwargs)
        elif provider == ModelProvider.HUGGINGFACE:
            return await self._call_huggingface(model_name, prompt, system_prompt, context, **kwargs)
        else:
            raise ValueError(f"Unsupported model provider: {provider}")
    
    async def _call_openai(
        self, model_name: str, prompt: str, system_prompt: str, 
        context: List[Dict[str, str]], **kwargs
    ) -> ModelResponse:
        """Call OpenAI API"""
        try:
            model = model_name or "gpt-4o"
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            if context:
                messages.extend(context)
            messages.append({"role": "user", "content": prompt})
            
            response = await openai.ChatCompletion.acreate(
                model=model,
                messages=messages,
                **kwargs
            )
            
            return ModelResponse(
                content=response.choices[0].message.content,
                provider=ModelProvider.OPENAI,
                model_name=model,
                tokens_used=response.usage.total_tokens
            )
            
        except Exception as e:
            return ModelResponse(
                content="",
                provider=ModelProvider.OPENAI,
                model_name=model_name or "gpt-4o",
                success=False,
                error=str(e)
            )
    
    async def _call_anthropic(self, model_name: str, prompt: str, 
                             system_prompt: str, context: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """Call Anthropic Claude API"""
        # Implementation for Anthropic Claude
        # This would use the anthropic library or direct API calls
        pass
    
    async def _call_google(self, model_name: str, prompt: str, 
                          system_prompt: str, context: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """Call Google Gemini API"""
        # Implementation for Google Gemini
        pass
    
    async def _call_qwen(self, model_name: str, prompt: str, 
                        system_prompt: str, context: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """Call Qwen API"""
        # Implementation for Qwen
        pass
    
    async def _call_ollama(self, model_name: str, prompt: str, 
                          system_prompt: str, context: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """Call Ollama local models"""
        try:
            client = self.local_models.get(ModelProvider.OLLAMA)
            if not client:
                raise Exception("Ollama client not initialized")
            
            response = await client.generate(model_name, prompt, system_prompt, context)
            
            return ModelResponse(
                content=response["response"],
                provider=ModelProvider.OLLAMA,
                model_name=model_name,
                tokens_used=response.get("eval_count", 0)
            )
            
        except Exception as e:
            return ModelResponse(
                content="",
                provider=ModelProvider.OLLAMA,
                model_name=model_name or "qwen2",
                success=False,
                error=str(e)
            )
    
    async def _call_huggingface(self, model_name: str, prompt: str, 
                               system_prompt: str, context: List[Dict[str, str]], **kwargs) -> ModelResponse:
        """Call HuggingFace Inference API"""
        try:
            client = self.local_models.get(ModelProvider.HUGGINGFACE)
            if not client:
                raise Exception("HuggingFace client not initialized")
            
            full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
            response = await client.generate(model_name, full_prompt, **kwargs)
            
            return ModelResponse(
                content=response["generated_text"],
                provider=ModelProvider.HUGGINGFACE,
                model_name=model_name,
                tokens_used=response.get("token_count", 0)
            )
            
        except Exception as e:
            return ModelResponse(
                content="",
                provider=ModelProvider.HUGGINGFACE,
                model_name=model_name,
                success=False,
                error=str(e)
            )
    
    async def generate_stream_response(
        self, prompt: str, model_provider: ModelProvider = ModelProvider.OPENAI,
        model_name: str = None, **kwargs
    ) -> AsyncGenerator[ModelResponse, None]:
        """Generate streaming response"""
        # Streaming implementation would go here
        pass
    
    def get_available_models(self) -> Dict[str, List[str]]:
        """Get list of available models by provider"""
        available = {}
        
        for provider in ModelProvider:
            provider_name = provider.value
            
            if provider == ModelProvider.OPENAI and settings.OPENAI_API_KEY:
                available[provider_name] = AI_MODELS["cloud"]["openai"]["models"]
            elif provider == ModelProvider.ANTHROPIC and settings.ANTHROPIC_API_KEY:
                available[provider_name] = AI_MODELS["cloud"]["anthropic"]["models"]
            elif provider == ModelProvider.GOOGLE and settings.GOOGLE_API_KEY:
                available[provider_name] = AI_MODELS["cloud"]["google"]["models"]
            elif provider == ModelProvider.QWEN and settings.QWEN_API_KEY:
                available[provider_name] = AI_MODELS["cloud"]["qwen"]["models"]
            elif provider == ModelProvider.OLLAMA and settings.ENABLE_LOCAL_MODELS:
                available[provider_name] = AI_MODELS["local"]["ollama"]["models"]
            elif provider == ModelProvider.HUGGINGFACE and settings.ENABLE_LOCAL_MODELS:
                available[provider_name] = AI_MODELS["local"]["huggingface"]["models"]
        
        return available


class OllamaClient:
    """Client for Ollama local models"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
    
    async def generate(self, model: str, prompt: str, system_prompt: str = None, 
                      context: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """Generate response using Ollama"""
        
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system_prompt or "",
            "context": context or []
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/api/generate", json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    return result
                else:
                    raise Exception(f"Ollama API error: {response.status}")


class HuggingFaceClient:
    """Client for HuggingFace Inference API"""
    
    def __init__(self):
        self.base_url = "https://api-inference.huggingface.co"
    
    async def generate(self, model: str, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate response using HuggingFace"""
        
        headers = {
            "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": kwargs.get("max_tokens", 1000),
                "temperature": kwargs.get("temperature", 0.7),
                "return_full_text": kwargs.get("return_full_text", False)
            }
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.base_url}/models/{model}", 
                headers=headers, 
                json=payload
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    # Handle different response formats
                    if isinstance(result, list):
                        result = result[0]
                    return result
                else:
                    raise Exception(f"HuggingFace API error: {response.status}")


# Global AI model manager instance
ai_manager = AIModelManager()