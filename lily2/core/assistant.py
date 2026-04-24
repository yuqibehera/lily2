"""
Core Voice Assistant Manager
Orchestrates all components: audio, ElevenLabs, and future extensions
"""
import asyncio
import time
import json
from typing import Optional, Dict, Any
from services import ElevenLabsVoiceAssistant, AudioProcessor, VoiceActivityDetector
from fastapi import WebSocket, WebSocketDisconnect
from utils.logger import setup_logger

logger = setup_logger(__name__)


class VoiceAssistantCore:
    """
    Main Voice Assistant Orchestrator
    This is the brain that coordinates all services
    """
    
    def __init__(self):
        # Core services
        self.elevenlabs = ElevenLabsVoiceAssistant()
        self.audio_processor = AudioProcessor()
        self.vad = VoiceActivityDetector()
        
        # State management
        self.is_running = False
        self.conversation_active = False
        self.conversation_history: list = []
        self.voice_clients: set = set()
        self.last_commit = 0
        
        # Setup callbacks
        self._setup_callbacks()
    
    def _setup_callbacks(self):
        """Configure callbacks for all services"""
        
        # ElevenLabs callbacks
        self.elevenlabs.set_audio_callback(self._on_assistant_audio)
        self.elevenlabs.set_text_callback(self._on_assistant_text)
        self.elevenlabs.set_metadata_callback(self._on_conversation_metadata)
    
    async def start(self):
        """Start the voice assistant"""
        if self.is_running:
            logger.warning("Assistant already running")
            return
        
        try:
            logger.info("Starting Voice Assistant...")
            
            # Initial state setup
            self.is_running = True
            self.conversation_active = True
            
            logger.info("✅ Voice Assistant is now active. Waiting for client...")
            
        except Exception as e:
            logger.error(f"Failed to start assistant: {e}")
            await self.stop()
            raise
    

    async def stop(self):
        """Stop the voice assistant"""
        if not self.is_running:
            return
        
        logger.info("Stopping Voice Assistant...")
        
        try:
            # Stop recording
            self.audio_processor.stop_recording()
            
            # End ElevenLabs session
            await self.elevenlabs.end_session()
            
            # Disconnect from ElevenLabs
            await self.elevenlabs.disconnect()
            
            # Cleanup audio
            self.audio_processor.cleanup()
            
            self.is_running = False
            self.conversation_active = False
            
            logger.info("✅ Voice Assistant stopped")
            
        except Exception as e:
            logger.error(f"Error stopping assistant: {e}")
    
    async def _on_microphone_audio(self, audio_data: bytes):
        """
        Handle audio from microphone
        
        Args:
            audio_data: Audio chunk from microphone
        """
        if not self.conversation_active:
            return
        
        try:
            # Send audio to ElevenLabs
            await self.elevenlabs.send_audio(audio_data)
            
            # Periodic commit (1.5 seconds) as per requested fix
            if time.time() - self.last_commit > 1.5:
                if self.elevenlabs.ws:
                    await self.elevenlabs.ws.send(json.dumps({
                        "type": "input_audio_buffer.commit"
                    }))
                    self.last_commit = time.time()
                    logger.debug("Committed ElevenLabs audio buffer")
            
        except Exception as e:
            logger.error(f"Error processing microphone audio: {e}")
    
    async def register_ws(self, ws):
        """Register a new voice WebSocket client and connect ElevenLabs if needed"""
        self.voice_clients.add(ws)
        
        # Connect to ElevenLabs when the first client joins
        if self.is_running and not self.elevenlabs.is_connected:
            logger.info("First voice client connected. Initiating ElevenLabs session...")
            await self.elevenlabs.connect()

    async def unregister_ws(self, ws):
        """Unregister a voice WebSocket client"""
        self.voice_clients.discard(ws)
        
        # Optionally disconnect if no more clients? 
        # For now, keep it connected until stop() is called.

    async def _on_assistant_audio(self, audio_data: bytes):
        """Broadcast assistant audio to all connected voice clients"""
        try:
            for ws in self.voice_clients:
                try:
                    await ws.send_bytes(audio_data)
                except Exception as e:
                    logger.error(f"Error sending audio to client: {e}")
        except Exception as e:
            logger.error(f"Error handling assistant audio: {e}")
    
    async def _on_assistant_text(self, text: str):
        """
        Handle text transcript from assistant
        
        Args:
            text: Assistant's response text
        """
        try:
            # Store in conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": text,
                "timestamp": asyncio.get_event_loop().time()
            })
            
            logger.info(f"🤖 Assistant: {text}")
            
            # Here you can add hooks for:
            # - Displaying text in UI
            # - Triggering actions based on responses
            # - Logging to database
            
        except Exception as e:
            logger.error(f"Error handling assistant text: {e}")
    
    async def _on_conversation_metadata(self, metadata: Dict[str, Any]):
        """
        Handle conversation metadata
        
        Args:
            metadata: Metadata from ElevenLabs
        """
        try:
            logger.info(f"Conversation metadata: {metadata}")
            
            # You can extend this to:
            # - Track conversation metrics
            # - Store conversation IDs
            # - Implement analytics
            
        except Exception as e:
            logger.error(f"Error handling metadata: {e}")
    
    async def send_text_command(self, text: str):
        """
        Send text command to assistant (for testing or text interface)
        
        Args:
            text: Text command to send
        """
        try:
            await self.elevenlabs.send_text(text)
            
            self.conversation_history.append({
                "role": "user",
                "content": text,
                "timestamp": asyncio.get_event_loop().time()
            })
            
            logger.info(f"👤 User (text): {text}")
            
        except Exception as e:
            logger.error(f"Error sending text command: {e}")
    
    def get_conversation_history(self) -> list:
        """Get conversation history"""
        return self.conversation_history
    
    async def clear_conversation_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")


# Requested Voice WebSocket Handler
# Note: This is typically handled in the API layer, but added here as requested.
# To use this, 'app' and 'assistant' must be accessible.
async def voice_ws(websocket: WebSocket):
    await websocket.accept()
    logger.info("🎤 Browser mic connected")

    try:
        while True:
            audio = await websocket.receive_bytes()
            # Note: 'assistant' variable needs to be external or passed in
            # For immediate use, this is handled in api/server.py
            # if assistant and assistant.is_running:
            #     await assistant.elevenlabs.send_audio(audio)
            pass

    except WebSocketDisconnect:
        logger.info("Browser mic disconnected")
