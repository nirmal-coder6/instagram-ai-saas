"""Automation service for keyword triggers and AI responses."""
from typing import Optional, List, Dict, Any
from loguru import logger

from backend.database import get_db_session
from backend.models.models import (
    Automation, AutomationType, Conversation, Message, AIPrompt
)
from backend.services.ai_service import ai_service
from backend.services.instagram_service import instagram_service


class AutomationService:
    """Service for handling automations."""

    async def process_message(
        self,
        message_content: str,
        conversation_id: int,
        instagram_account_id: int
    ) -> Optional[str]:
        """Process incoming message and return automated response."""
        with get_db_session() as db:
            # Get active automations for this account
            automations = db.query(Automation).filter(
                Automation.instagram_account_id == instagram_account_id,
                Automation.is_active == True
            ).order_by(Automation.priority.desc()).all()

            # Check for keyword triggers
            for automation in automations:
                if automation.automation_type == AutomationType.KEYWORD_TRIGGER:
                    response = self._check_keyword_trigger(
                        message_content,
                        automation,
                        conversation_id
                    )
                    if response:
                        return response

            # Check for AI chatbot triggers
            for automation in automations:
                if automation.automation_type == AutomationType.AI_CHATBOT:
                    response = await self._process_ai_chatbot(
                        message_content,
                        automation,
                        conversation_id
                    )
                    if response:
                        return response

            return None

    def _check_keyword_trigger(
        self,
        message_content: str,
        automation: Automation,
        conversation_id: int
    ) -> Optional[str]:
        """Check if message contains trigger keywords."""
        message_lower = message_content.lower()
        keywords = automation.trigger_keywords or []

        for keyword in keywords:
            if keyword.lower() in message_lower:
                logger.info(f"Keyword trigger matched: {keyword}")

                # Update usage stats
                automation.usage_count += 1
                from datetime import datetime
                automation.last_triggered_at = datetime.utcnow()

                return automation.response_template

        return None

    async def _process_ai_chatbot(
        self,
        message_content: str,
        automation: Automation,
        conversation_id: int
    ) -> Optional[str]:
        """Process message with AI chatbot."""
        try:
            prompt_id = automation.ai_prompt_id

            response = await ai_service.generate_chat_response(
                user_message=message_content,
                conversation_id=conversation_id,
                prompt_id=prompt_id
            )

            # Update usage stats
            automation.usage_count += 1
            from datetime import datetime
            automation.last_triggered_at = datetime.utcnow()

            return response

        except Exception as e:
            logger.error(f"AI chatbot processing failed: {e}")
            return None

    async def process_comment(
        self,
        comment_text: str,
        comment_id: str,
        post_id: str,
        user_id: str,
        instagram_account_id: int
    ) -> Optional[str]:
        """Process incoming comment with automation."""
        with get_db_session() as db:
            # Get comment-triggered automations
            automations = db.query(Automation).filter(
                Automation.instagram_account_id == instagram_account_id,
                Automation.automation_type == AutomationType.COMMENT_TRIGGER,
                Automation.is_active == True
            ).all()

            # Check for keyword triggers in comments
            for automation in automations:
                response = self._check_keyword_trigger(
                    comment_text,
                    automation,
                    None
                )
                if response:
                    # TODO: Send reply to comment via Instagram API
                    logger.info(f"Comment trigger matched, would reply: {response}")
                    return response

            return None


# Global service instance
automation_service = AutomationService()