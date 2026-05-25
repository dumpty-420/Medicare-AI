"""Conversation memory manager for MediCare AI."""
import json
from typing import Optional
from database.db_manager import execute, query
from config.logger import get_logger

logger = get_logger(__name__)


def add_conversation(
    session_id: str,
    user_message: str,
    assistant_message: str,
    intent: Optional[str] = None,
    metadata: Optional[dict] = None
) -> None:
    """Save a conversation turn to the database."""
    try:
        execute(
            """INSERT INTO conversations (session_id, user_message, assistant_message, intent, metadata)
               VALUES (%s, %s, %s, %s, %s)""",
            (session_id, user_message, assistant_message, intent, json.dumps(metadata or {}))
        )
    except Exception as e:
        logger.error(f"Failed to save conversation: {e}")


def get_conversation_history(session_id: str, limit: int = 10) -> list:
    """Get recent conversation history for a session."""
    try:
        return query(
            """SELECT user_message, assistant_message, intent, created_at
               FROM conversations WHERE session_id = %s
               ORDER BY created_at DESC LIMIT %s""",
            (session_id, limit)
        )
    except Exception as e:
        logger.error(f"Failed to get conversation history: {e}")
        return []
