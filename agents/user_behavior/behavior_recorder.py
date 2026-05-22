from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
import logging


class BehaviorRecorder:
    """Records user behavior and preserves the project's legacy call shapes."""

    def __init__(self, behavior_service=None):
        self.behavior_service = behavior_service
        self.logger = logging.getLogger(__name__)

    @property
    def behavior_db(self):
        if self.behavior_service:
            return self.behavior_service.user_behavior_repo
        return None

    def _json_safe(self, value):
        if isinstance(value, datetime):
            return value.isoformat()
        if isinstance(value, dict):
            return {key: self._json_safe(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self._json_safe(item) for item in value]
        return value

    def _flatten_behavior(self, behavior: Dict[str, Any]) -> Dict[str, Any]:
        action_data = behavior.get("action_data") or {}
        if not isinstance(action_data, dict):
            return behavior
        flattened = {**action_data, **behavior}
        flattened.setdefault("action", behavior.get("action_type"))
        return flattened

    def record_behavior(
        self,
        action_type: str | Dict[str, Any],
        action_data: Dict[str, Any] | None = None,
        technician_id: int | None = None,
        session_id: str | None = None,
    ) -> Optional[int]:
        try:
            user_id = "default_user"
            if isinstance(action_type, dict):
                action_data = dict(action_type)
                user_id = action_data.get("user_id") or "default_user"
                action_type = action_data.get("action") or action_data.get("action_type") or "unknown"
                technician_id = action_data.get("technician_id", technician_id)
                session_id = action_data.get("session_id", session_id)

            action_data = self._json_safe(action_data or {})

            if self.behavior_service:
                success = self.behavior_service.record_behavior(
                    user_id=user_id,
                    action_type=str(action_type),
                    action_data=action_data,
                    technician_id=technician_id,
                    session_id=session_id or "default_session",
                )
                return 1 if success else None

            if not self.behavior_db:
                return None

            return self.behavior_db.record_behavior(
                user_id=user_id,
                action_type=str(action_type),
                action_data=action_data,
                technician_id=technician_id,
                session_id=session_id,
            )
        except Exception as e:
            self.logger.error(f"Failed to record user behavior: {e}")
            return None

    def record_appointment_behavior(
        self,
        appointment_data: Dict[str, Any],
        technician_id: int | None = None,
        session_id: str | None = None,
    ) -> Optional[int]:
        return self.record_behavior("appointment", appointment_data, technician_id, session_id)

    def record_consultation_behavior(
        self,
        consultation_data: Dict[str, Any],
        session_id: str | None = None,
    ) -> Optional[int]:
        return self.record_behavior("consultation", consultation_data, session_id=session_id)

    def get_recent_behavior(self, user_id: str = "default_user", limit: int = 10) -> List[Dict[str, Any]]:
        try:
            records = self.behavior_db.get_recent_behaviors(user_id, limit) if self.behavior_db else []
            return [self._flatten_behavior(record) for record in records]
        except Exception as e:
            self.logger.error(f"Failed to get recent behavior: {e}")
            return []

    def get_user_behaviors(
        self,
        user_id: str = "default_user",
        action_type: str | None = None,
        days_back: int | None = 30,
    ) -> List[Dict[str, Any]]:
        try:
            records = self.behavior_db.get_user_behaviors(user_id, action_type, days_back) if self.behavior_db else []
            return [self._flatten_behavior(record) for record in records]
        except Exception as e:
            self.logger.error(f"Failed to get user behavior records: {e}")
            return []

    def get_behavior_statistics(self, user_id: str = "default_user", days_back: int = 30) -> Dict[str, Any]:
        try:
            return self.behavior_db.get_user_statistics(user_id, days_back) if self.behavior_db else {}
        except Exception as e:
            self.logger.error(f"Failed to get behavior statistics: {e}")
            return {}

    def delete_old_behaviors(self, days_to_keep: int = 90) -> int:
        return 0

    def validate_behavior_data(self, action_type: str, action_data: Dict[str, Any]) -> bool:
        return bool(action_type)
