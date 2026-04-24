"""
ElevenLabs Voice Assistant Integration
Handles all communication with ElevenLabs Conversational AI
"""
import asyncio
import json
import base64
import time
import websockets
from typing import Optional, Callable, Dict, Any
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ElevenLabsVoiceAssistant:
    """
    Advanced ElevenLabs Voice Assistant Manager
    Handles WebSocket connections, audio streaming, and conversation flow
    """
    
    def __init__(self):
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.is_connected: bool = False
        self.conversation_id: Optional[str] = None
        self.audio_callback: Optional[Callable] = None
        self.text_callback: Optional[Callable] = None
        self.metadata_callback: Optional[Callable] = None
        self.last_commit_time: float = 0
        
    async def connect(self):
        try:
            url = f"{settings.ELEVEN_LABS_WS_URL}?agent_id={settings.ELEVEN_LABS_AGENT_ID}"

            self.ws = await websockets.connect(
                url,
                extra_headers={"xi-api-key": settings.ELEVEN_LABS_API_KEY},
                ping_interval=20,
                ping_timeout=10
            )

            self.is_connected = True
            logger.info("Connected to ElevenLabs")

            # REQUIRED handshake
            await self.ws.send(json.dumps({
                "type": "conversation_initiation",
                "agent_id": settings.ELEVEN_LABS_AGENT_ID
            }))

            await self.ws.send(json.dumps({
                "type": "audio_config",
                "sample_rate": 16000,
                "format": "pcm16"
            }))

            asyncio.create_task(self._listen_for_responses())

        except Exception as e:
            logger.error(f"ElevenLabs connect failed: {e}")
            raise
    
    async def disconnect(self):
        """Close WebSocket connection"""
        if self.ws:
            await self.ws.close()
            self.is_connected = False
            logger.info("Disconnected from ElevenLabs")
    
    async def send_audio(self, audio_data: bytes):
        if not self.is_connected:
            return

        audio_base64 = base64.b64encode(audio_data).decode("utf-8")

        await self.ws.send(json.dumps({
            "type": "input_audio_buffer.append",
            "audio": audio_base64
        }))
    
    async def send_text(self, text: str):
        """
        Send text message to assistant
        
        Args:
            text: Text message to send
        """
        if not self.is_connected or not self.ws:
            logger.error("Not connected to ElevenLabs")
            return
        
        try:
            message = {
                "type": "text",
                "text": text
            }
            
            await self.ws.send(json.dumps(message))
            logger.info(f"Sent text: {text}")
            
        except Exception as e:
            logger.error(f"Error sending text: {e}")
    
    async def _listen_for_responses(self):
        """Listen for incoming messages from ElevenLabs"""
        try:
            async for message in self.ws:
                await self._handle_message(message)
                
        except websockets.exceptions.ConnectionClosed:
            logger.warning("WebSocket connection closed")
            self.is_connected = False
        except Exception as e:
            logger.error(f"Error in response listener: {e}")
    
    async def _handle_message(self, message: str):
        """
        Process incoming messages from ElevenLabs
        
        Args:
            message: JSON message from ElevenLabs
        """
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "audio":
                # Audio response from assistant
                audio_base64 = data.get("audio")
                if audio_base64 and self.audio_callback:
                    audio_bytes = base64.b64decode(audio_base64)
                    await self.audio_callback(audio_bytes)
                    logger.debug("Received audio response")
            
            elif msg_type == "transcript":
                # Text transcript of assistant's response
                text = data.get("text")
                if text and self.text_callback:
                    await self.text_callback(text)
                    logger.info(f"Assistant said: {text}")
            
            elif msg_type == "user_transcript":
                # User's speech transcribed
                text = data.get("text")
                logger.info(f"User said: {text}")
            
            elif msg_type == "conversation_initiation_metadata":
                # Conversation started
                self.conversation_id = data.get("conversation_id")
                logger.info(f"Conversation started: {self.conversation_id}")
                
                if self.metadata_callback:
                    await self.metadata_callback(data)
            
            elif msg_type == "interruption":
                # User interrupted the assistant
                logger.info("User interrupted assistant")
            
            elif msg_type == "ping":
                # Heartbeat - send pong
                await self.ws.send(json.dumps({"type": "pong"}))
            
            else:
                logger.debug(f"Received message type: {msg_type}")
                
        except json.JSONDecodeError:
            logger.error("Failed to decode message from ElevenLabs")
        except Exception as e:
            logger.error(f"Error handling message: {e}")
    
    def set_audio_callback(self, callback: Callable):
        """Set callback for audio responses"""
        self.audio_callback = callback
    
    def set_text_callback(self, callback: Callable):
        """Set callback for text transcripts"""
        self.text_callback = callback
    
    def set_metadata_callback(self, callback: Callable):
        """Set callback for metadata events"""
        self.metadata_callback = callback
    
    async def end_session(self):
        """End the current conversation session"""
        if self.is_connected and self.ws:
            try:
                message = {"type": "end_session"}
                await self.ws.send(json.dumps(message))
                logger.info("Session ended")
            except Exception as e:
                logger.error(f"Error ending session: {e}")
