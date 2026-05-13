"""OpenCode Zen AI Service - Using ONLY free models."""
import asyncio
import httpx
import json
import time
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from backend.config import settings
from backend.database import get_db_session
from backend.models.models import (
    AIPrompt, Conversation, ConversationMemory, AILog
)


class OpenCodeZenService:
    """OpenCode Zen AI service using FREE models only."""

    def __init__(self):
        self.api_key = settings.opencode_zen_api_key
        self.base_url = settings.opencode_zen_base_url
        self.model = settings.ai_model
        self.temperature = settings.ai_temperature
        self.max_tokens = settings.ai_max_tokens
        self.timeout = 30.0  # seconds

    async def _make_request(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Make API request to OpenCode Zen."""
        if not self.api_key:
            raise ValueError("OpenCode Zen API key not configured")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload
            )

            if response.status_code != 200:
                error_text = response.text
                raise Exception(f"OpenCode Zen API error: {response.status_code} - {error_text}")

            return response.json()

    async def generate_response(
        self,
        user_message: str,
        system_prompt: str,
        conversation_id: Optional[int] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate AI response to user message."""
        start_time = time.time()

        # Build messages with system prompt
        messages = [
            {"role": "system", "content": system_prompt}
        ]

        # Add conversation history if available
        if conversation_id:
            memories = self._get_conversation_memory(conversation_id)
            for memory in memories:
                messages.append({
                    "role": "assistant",
                    "content": memory.content
                })

        messages.append({"role": "user", "content": user_message})

        try:
            result = await self._make_request(
                messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            response_text = result.get("choices", [{}])[0].get("message", {}).get("content", "")

            # Log the interaction
            latency_ms = int((time.time() - start_time) * 1000)
            self._log_ai_interaction(
                conversation_id=conversation_id,
                prompt_text=user_message,
                response_text=response_text,
                model=self.model,
                latency_ms=latency_ms
            )

            return response_text

        except Exception as e:
            logger.error(f"AI response generation failed: {e}")
            raise

    async def generate_chat_response(
        self,
        user_message: str,
        conversation_id: int,
        prompt_id: Optional[int] = None
    ) -> str:
        """Generate chat response using prompt configuration."""
        system_prompt = "You are a helpful Instagram chatbot assistant."

        if prompt_id:
            with get_db_session() as db:
                prompt = db.query(AIPrompt).filter(AIPrompt.id == prompt_id).first()
                if prompt and prompt.is_active:
                    system_prompt = prompt.system_prompt

        # Get conversation context
        conversation_context = self._get_conversation_context(conversation_id)
        if conversation_context:
            system_prompt += f"\n\nConversation context:\n{conversation_context}"

        return await self.generate_response(
            user_message=user_message,
            system_prompt=system_prompt,
            conversation_id=conversation_id
        )

    def _get_conversation_memory(self, conversation_id: int) -> List[ConversationMemory]:
        """Get conversation memory from database."""
        with get_db_session() as db:
            return db.query(ConversationMemory)\
                .filter(ConversationMemory.conversation_id == conversation_id)\
                .order_by(ConversationMemory.created_at.desc())\
                .limit(10)\
                .all()

    def _get_conversation_context(self, conversation_id: int) -> str:
        """Get conversation context for AI."""
        with get_db_session() as db:
            from backend.models.models import Message, Conversation

            conversation = db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).first()

            if not conversation:
                return ""

            messages = db.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at.desc()).limit(5).all()

            context_parts = []
            for msg in reversed(messages):
                role = "User" if msg.from_user else "Bot"
                context_parts.append(f"{role}: {msg.content}")

            return "\n".join(context_parts[-10:]) if context_parts else ""

    def _log_ai_interaction(
        self,
        conversation_id: Optional[int],
        prompt_text: str,
        response_text: str,
        model: str,
        latency_ms: int
    ):
        """Log AI interaction to database."""
        try:
            with get_db_session() as db:
                log_entry = AILog(
                    conversation_id=conversation_id,
                    prompt_text=prompt_text[:500],
                    response_text=response_text[:1000],
                    model=model,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    latency_ms=latency_ms,
                    output_tokens=len(response_text.split())
                )
                db.add(log_entry)
        except Exception as e:
            logger.error(f"Failed to log AI interaction: {e}")

    async def test_connection(self) -> bool:
        """Test OpenCode Zen API connection."""
        try:
            result = await self._make_request(
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            return bool(result.get("choices"))
        except Exception as e:
            logger.error(f"OpenCode Zen connection test failed: {e}")
            return False


# Global service instance
ai_service = OpenCodeZenService()