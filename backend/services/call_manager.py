"""
Phone Call Management System
Handles incoming calls, conversations, and call routing
"""
import asyncio
import json
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, asdict
from pathlib import Path
import aiofiles
import aiohttp
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client

from ..models.ai_models import ai_manager, ModelProvider
from ..models.voice_models import voice_processor, VoiceProvider
from ..config.settings import settings


logger = logging.getLogger(__name__)


class CallStatus(Enum):
    """Call status enumeration"""
    INCOMING = "incoming"
    ANSWERING = "answering"
    ACTIVE = "active"
    HOLDING = "holding"
    TRANSFERRED = "transferred"
    ENDED = "ended"
    ERROR = "error"


class CallContext(Enum):
    """Call context enumeration"""
    GENERAL = "general"
    MEETING_REQUEST = "meeting_request"
    INTERVIEW = "interview"
    BOOKING_REQUEST = "booking_request"
    DOCUMENT_REVIEW = "document_review"
    EMERGENCY = "emergency"
    SALES = "sales"
    SUPPORT = "support"


@dataclass
class CallSession:
    """Call session data"""
    call_id: str
    caller_number: str
    status: CallStatus
    context: CallContext
    conversation_history: List[Dict[str, str]]
    current_agent: str
    start_time: datetime
    last_activity: datetime
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            **asdict(self),
            "start_time": self.start_time.isoformat(),
            "last_activity": self.last_activity.isoformat()
        }


@dataclass
class CallResponse:
    """Call response data"""
    audio_content: Optional[bytes] = None
    text_content: Optional[str] = None
    actions: List[str] = None
    transfer_number: Optional[str] = None
    sms_content: Optional[str] = None
    call_end: bool = False
    success: bool = True
    error: Optional[str] = None


class CallManager:
    """Main call management system"""
    
    def __init__(self):
        self.active_calls: Dict[str, CallSession] = {}
        self.call_routes: Dict[CallContext, Callable] = {}
        self.twilio_client = None
        self.conversation_buffer = {}
        
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
            self.twilio_client = Client(
                settings.TWILIO_ACCOUNT_SID, 
                settings.TWILIO_AUTH_TOKEN
            )
        
        self._setup_call_routes()
    
    def _setup_call_routes(self):
        """Setup call handling routes"""
        self.call_routes = {
            CallContext.GENERAL: self._handle_general_call,
            CallContext.MEETING_REQUEST: self._handle_meeting_request,
            CallContext.INTERVIEW: self._handle_interview,
            CallContext.BOOKING_REQUEST: self._handle_booking_request,
            CallContext.DOCUMENT_REVIEW: self._handle_document_review,
            CallContext.EMERGENCY: self._handle_emergency,
            CallContext.SALES: self._handle_sales_call,
            CallContext.SUPPORT: self._handle_support_call,
        }
    
    async def handle_incoming_call(self, from_number: str, to_number: str, 
                                  call_sid: str) -> str:
        """
        Handle incoming call and return TwiML response
        
        Args:
            from_number: Caller's phone number
            to_number: Your phone number
            call_sid: Twilio call SID
            
        Returns:
            TwiML XML response
        """
        
        # Create call session
        call_session = CallSession(
            call_id=call_sid,
            caller_number=from_number,
            status=CallStatus.INCOMING,
            context=CallContext.GENERAL,
            conversation_history=[],
            current_agent="phone_assistant",
            start_time=datetime.now(),
            last_activity=datetime.now(),
            metadata={"from": from_number, "to": to_number}
        )
        
        self.active_calls[call_sid] = call_session
        
        # Analyze caller and determine context
        context = await self._analyze_caller_context(from_number, call_session.metadata)
        call_session.context = context
        
        # Generate greeting
        greeting_response = await self._generate_greeting(call_session)
        
        # Create TwiML response
        twiml = VoiceResponse()
        
        if greeting_response.audio_content:
            # Play audio greeting
            # Note: In a real implementation, you'd save the audio to a URL
            # For now, we'll use text-to-speech
            twiml.say(greeting_response.text_content, voice="alice")
        else:
            twiml.say(greeting_response.text_content, voice="alice")
        
        # Set up speech recognition for next input
        gather = Gather(
            input='speech',
            action='/api/v1/calls/handle-speech',
            method='POST',
            speech_timeout='auto',
            speech_model='enhanced'
        )
        twiml.append(gather)
        
        # Fallback if no speech detected
        twiml.say("I didn't catch that. Could you please repeat your request?")
        twiml.redirect('/api/v1/calls/retry')
        
        return str(twiml)
    
    async def handle_speech_input(self, call_sid: str, speech_result: str, 
                                 confidence: float = 0.0) -> str:
        """
        Handle speech input from caller
        
        Args:
            call_sid: Call SID
            speech_result: Recognized speech text
            confidence: Speech recognition confidence
            
        Returns:
            TwiML response
        """
        
        if call_sid not in self.active_calls:
            logger.error(f"Call {call_sid} not found")
            return self._generate_error_response()
        
        call_session = self.active_calls[call_sid]
        call_session.last_activity = datetime.now()
        call_session.status = CallStatus.ACTIVE
        
        # Add to conversation history
        call_session.conversation_history.append({
            "role": "user",
            "content": speech_result,
            "timestamp": datetime.now().isoformat(),
            "confidence": confidence
        })
        
        # Route to appropriate handler
        handler = self.call_routes.get(call_session.context, self._handle_general_call)
        response = await handler(speech_result, call_session)
        
        # Convert response to TwiML
        twiml = VoiceResponse()
        
        if response.audio_content:
            # Play generated audio
            # In real implementation, stream or play from URL
            if response.text_content:
                twiml.say(response.text_content, voice="alice")
        elif response.text_content:
            twiml.say(response.text_content, voice="alice")
        
        # Handle actions
        if response.actions:
            for action in response.actions:
                if action == "gather_speech":
                    # Continue conversation
                    gather = Gather(
                        input='speech',
                        action='/api/v1/calls/handle-speech',
                        method='POST',
                        speech_timeout='auto'
                    )
                    twiml.append(gather)
                elif action == "send_sms":
                    if response.sms_content:
                        await self._send_sms(call_session.caller_number, response.sms_content)
                elif action == "end_call":
                    response.call_end = True
                    twiml.say("Thank you for calling. Have a great day!")
        
        if response.call_end:
            twiml.hangup()
        else:
            # Keep conversation going
            gather = Gather(
                input='speech',
                action='/api/v1/calls/handle-speech', 
                method='POST',
                speech_timeout='auto'
            )
            twiml.append(gather)
        
        return str(twiml)
    
    async def _analyze_caller_context(self, from_number: str, 
                                    metadata: Dict[str, Any]) -> CallContext:
        """Analyze caller to determine context"""
        
        # Check known contacts
        caller_context = await self._get_caller_context(from_number)
        if caller_context:
            return caller_context
        
        # Analyze time of day
        now = datetime.now()
        if now.hour >= 18 or now.hour <= 8:
            return CallContext.GENERAL
        
        # Default to general
        return CallContext.GENERAL
    
    async def _get_caller_context(self, from_number: str) -> Optional[CallContext]:
        """Get caller context from contact database"""
        # Implementation would check your contact database
        # For known contacts like "Jacob" as mentioned in the requirement
        return None
    
    async def _generate_greeting(self, call_session: CallSession) -> CallResponse:
        """Generate appropriate greeting for the call"""
        
        system_prompt = f"""
        You are a professional phone assistant. 
        
        Call Context: {call_session.context.value}
        Caller: {call_session.caller_number}
        Time: {datetime.now().strftime('%I:%M %p')}
        
        Generate a warm, professional greeting that:
        1. Introduces yourself as a phone assistant
        2. Asks how you can help
        3. Keeps it brief and engaging
        4. Matches the time of day
        
        Keep the greeting under 2 sentences.
        """
        
        response = await ai_manager.generate_response(
            prompt="Generate a professional greeting for this incoming call.",
            system_prompt=system_prompt,
            model_provider=ModelProvider.OPENAI
        )
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"]
        )
    
    async def _handle_general_call(self, speech_result: str, 
                                 call_session: CallSession) -> CallResponse:
        """Handle general conversation"""
        
        system_prompt = f"""
        You are a professional phone assistant. Handle this call professionally and helpfully.
        
        Call Context: {call_session.context.value}
        Conversation History: {json.dumps(call_session.conversation_history[-5:])}
        
        Respond naturally and helpfully. Determine what the caller needs and either:
        1. Provide immediate assistance
        2. Transfer to appropriate service
        3. Schedule follow-up
        4. End the call politely
        
        Keep responses conversational and under 3 sentences.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Caller said: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        # Determine if call should continue
        should_continue = self._should_continue_conversation(response.content)
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"] if should_continue else ["end_call"]
        )
    
    async def _handle_meeting_request(self, speech_result: str, 
                                    call_session: CallSession) -> CallResponse:
        """Handle meeting request"""
        
        system_prompt = f"""
        You are handling a meeting request call. Help schedule meetings and appointments.
        
        Extract key information from the caller's request:
        - Meeting purpose
        - Preferred date/time
        - Duration needed
        - Number of attendees
        - Any special requirements
        
        If you have calendar access, propose available times.
        If not, take detailed notes for manual scheduling.
        
        Be professional and efficient.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Meeting request: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        # Check if calendar integration is available
        calendar_available = await self._check_calendar_availability()
        
        actions = ["gather_speech"]
        if calendar_available:
            actions.append("check_calendar")
        
        return CallResponse(
            text_content=response.content,
            actions=actions
        )
    
    async def _handle_interview(self, speech_result: str, 
                              call_session: CallSession) -> CallResponse:
        """Handle interview scheduling or conducting"""
        
        system_prompt = f"""
        You are handling an interview-related call. You can either:
        1. Schedule interviews for candidates
        2. Conduct initial screening interviews
        3. Provide interview feedback
        
        For scheduling: Ask about availability and coordinate with calendar
        For conducting: Follow standard interview questions and evaluation criteria
        
        Keep it professional and engaging.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Interview request: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"]
        )
    
    async def _handle_booking_request(self, speech_result: str, 
                                    call_session: CallSession) -> CallResponse:
        """Handle booking requests (travel, restaurant, etc.)"""
        
        system_prompt = f"""
        You are handling booking requests. Help with:
        - Travel bookings (flights, hotels, rental cars)
        - Restaurant reservations
        - Event tickets
        - Other services
        
        Extract details like destination, dates, preferences, and budget.
        Use available booking APIs or provide detailed information for manual booking.
        
        Be helpful and efficient.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Booking request: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"]
        )
    
    async def _handle_document_review(self, speech_result: str, 
                                    call_session: CallSession) -> CallResponse:
        """Handle document-related calls"""
        
        system_prompt = f"""
        You are handling document-related calls. Help with:
        - Document review requests
        - Contract discussions
        - Resume screening
        - Document processing and analysis
        
        If a document needs to be processed, guide the caller to send it via email or upload.
        Provide summaries and key points of documents.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Document request: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"]
        )
    
    async def _handle_emergency(self, speech_result: str, 
                              call_session: CallSession) -> CallResponse:
        """Handle emergency calls"""
        
        # For emergencies, transfer to human or emergency services
        return CallResponse(
            text_content="I'm connecting you to emergency services immediately.",
            actions=["transfer_emergency"]
        )
    
    async def _handle_sales_call(self, speech_result: str, 
                               call_session: CallSession) -> CallResponse:
        """Handle sales calls"""
        
        system_prompt = f"""
        You are handling sales-related calls. Be helpful and:
        - Answer product questions
        - Provide pricing information
        - Schedule sales meetings
        - Handle objections professionally
        
        Focus on understanding the customer's needs and providing value.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Sales inquiry: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"]
        )
    
    async def _handle_support_call(self, speech_result: str, 
                                 call_session: CallSession) -> CallResponse:
        """Handle support calls"""
        
        system_prompt = f"""
        You are handling customer support calls. Be patient and helpful:
        - Understand the customer's issue
        - Provide troubleshooting steps
        - Escalate when needed
        - Follow up on resolutions
        
        Show empathy and work to resolve issues efficiently.
        """
        
        response = await ai_manager.generate_response(
            prompt=f"Support issue: {speech_result}",
            system_prompt=system_prompt,
            context=call_session.conversation_history
        )
        
        return CallResponse(
            text_content=response.content,
            actions=["gather_speech"]
        )
    
    def _should_continue_conversation(self, response_content: str) -> bool:
        """Determine if conversation should continue"""
        # Simple heuristic - check for closure indicators
        closure_words = ["goodbye", "thank you", "that's all", "bye", "have a good day"]
        return not any(word in response_content.lower() for word in closure_words)
    
    async def _check_calendar_availability(self) -> bool:
        """Check if calendar integration is available"""
        # Placeholder - would check actual calendar API
        return False
    
    async def _send_sms(self, to_number: str, message: str):
        """Send SMS message"""
        if not self.twilio_client:
            return
        
        try:
            self.twilio_client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=to_number
            )
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
    
    def _generate_error_response(self) -> str:
        """Generate error TwiML response"""
        twiml = VoiceResponse()
        twiml.say("I'm sorry, there seems to be a technical issue. Please try calling again.", 
                 voice="alice")
        twiml.hangup()
        return str(twiml)
    
    def end_call(self, call_sid: str, reason: str = "normal_end"):
        """End a call and clean up session"""
        if call_sid in self.active_calls:
            call_session = self.active_calls[call_sid]
            call_session.status = CallStatus.ENDED
            call_session.metadata["end_reason"] = reason
            call_session.metadata["end_time"] = datetime.now().isoformat()
            
            # Log call details
            logger.info(f"Call {call_sid} ended: {reason}")
            
            # Remove from active calls after logging
            del self.active_calls[call_sid]
    
    def get_call_statistics(self) -> Dict[str, Any]:
        """Get call statistics"""
        total_calls = len(self.active_calls)
        if total_calls == 0:
            return {"active_calls": 0, "total_duration": 0, "context_breakdown": {}}
        
        now = datetime.now()
        context_breakdown = {}
        total_duration = 0
        
        for call in self.active_calls.values():
            context = call.context.value
            context_breakdown[context] = context_breakdown.get(context, 0) + 1
            duration = (now - call.start_time).total_seconds()
            total_duration += duration
        
        return {
            "active_calls": total_calls,
            "total_duration": total_duration,
            "context_breakdown": context_breakdown,
            "average_duration": total_duration / total_calls if total_calls > 0 else 0
        }


# Global call manager instance
call_manager = CallManager()