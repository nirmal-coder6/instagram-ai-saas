"""Instagram API Service using Meta Graph API."""
import httpx
import json
import hmac
import hashlib
from typing import Optional, Dict, Any, List
from loguru import logger

from backend.config import settings


class InstagramService:
    """Instagram Graph API service."""

    GRAPH_API_URL = "https://graph.facebook.com/v18.0"

    def __init__(self):
        self.app_id = settings.instagram_app_id
        self.app_secret = settings.instagram_app_secret
        self.access_token = settings.instagram_access_token
        self.page_id = settings.instagram_page_id

    def verify_webhook_signature(self, payload: str, signature: str) -> bool:
        """Verify webhook signature from Instagram."""
        if not signature:
            return False

        expected_signature = hmac.new(
            self.app_secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

        return f"sha256={expected_signature}" == signature

    def verify_webhook_mode(self, mode: str, token: str) -> bool:
        """Verify webhook setup mode."""
        return token == settings.webhook_verify_token

    async def send_dm(
        self,
        recipient_id: str,
        message: str,
        page_access_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send direct message via Instagram API."""
        token = page_access_token or self.access_token

        url = f"{self.GRAPH_API_URL}/me/messages"
        headers = {"Content-Type": "application/json"}
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": message},
            "access_token": token
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=headers)
                result = response.json()

                if "error" in result:
                    logger.error(f"Failed to send DM: {result}")
                    return {"success": False, "error": result["error"]}

                return {
                    "success": True,
                    "message_id": result.get("message_id"),
                    "message": "Message sent successfully"
                }
            except Exception as e:
                logger.error(f"DM send error: {e}")
                return {"success": False, "error": str(e)}

    async def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """Get Instagram user profile."""
        url = f"{self.GRAPH_API_URL}/{user_id}"
        params = {
            "fields": "id,username,account_type,media_count",
            "access_token": self.access_token
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            return response.json()

    async def get_conversation_messages(
        self,
        conversation_id: str,
        page_access_token: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get messages from a conversation."""
        token = page_access_token or self.access_token
        url = f"{self.GRAPH_API_URL}/{conversation_id}"
        params = {
            "fields": "messages{message,from,to,created_time}",
            "access_token": token
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()

            messages = data.get("messages", {}).get("data", [])
            return list(reversed(messages))

    def parse_webhook_entry(self, entry: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Parse Instagram webhook entry."""
        messaging_events = []

        if "messaging" in entry:
            for event in entry["messaging"]:
                messaging_events.append({
                    "type": "messaging",
                    "sender_id": event["sender"]["id"],
                    "recipient_id": event["recipient"]["id"],
                    "timestamp": event.get("timestamp"),
                    "message": event.get("message", {})
                })

        if "changes" in entry:
            for change in entry["changes"]:
                messaging_events.append({
                    "type": change.get("field"),
                    "value": change.get("value", {})
                })

        return messaging_events


# Global service instance
instagram_service = InstagramService()