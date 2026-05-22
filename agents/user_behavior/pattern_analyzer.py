from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import Any, Dict, List, Optional
import logging


class PatternAnalyzer:
    """Analyzes recorded user behavior with conservative deterministic rules."""

    def __init__(self, behavior_service=None):
        self.behavior_service = behavior_service
        self.logger = logging.getLogger(__name__)

    @property
    def behavior_db(self):
        if self.behavior_service:
            return self.behavior_service.user_behavior_repo
        return None

    def _records(self, user_id: str, action_type: str | None = None) -> List[Dict[str, Any]]:
        if not self.behavior_db:
            return []
        records = self.behavior_db.get_user_behaviors(user_id, action_type)
        flattened = []
        for record in records:
            data = record.get("action_data") or {}
            flattened.append({**data, **record} if isinstance(data, dict) else record)
        return flattened

    def _most_common(self, values: List[Any]) -> Any:
        values = [value for value in values if value not in (None, "")]
        return Counter(values).most_common(1)[0][0] if values else None

    def analyze_user_preferences(self, user_id: str = "default_user") -> Dict[str, Any]:
        try:
            records = self._records(user_id)
            if not records:
                return {}

            service = self._most_common(
                [r.get("service_type") or r.get("project") or r.get("favorite_service") for r in records]
            )
            preferred_time = self._most_common([r.get("preferred_time") for r in records])
            duration = self._most_common([r.get("duration") for r in records])
            technician = self._most_common([r.get("technician_id") for r in records])
            appointment_records = [
                r for r in records
                if r.get("action") in ("appointment", "appointment_request")
                or r.get("action_type") in ("appointment", "appointment_request")
            ]

            return {
                "preferred_service_type": service,
                "preferred_time": preferred_time,
                "favorite_service": service,
                "favorite_duration": duration,
                "favorite_technician_id": technician,
                "total_appointments": len(appointment_records),
                "last_appointment_date": records[0].get("created_at") if records else None,
            }
        except Exception as e:
            self.logger.error(f"Failed to analyze user preferences: {e}")
            return {}

    def identify_behavior_patterns(self, user_id: str = "default_user") -> Dict[str, Any]:
        records = self._records(user_id)
        appointment_count = sum(
            1 for r in records
            if r.get("action") in ("appointment", "appointment_request")
            or r.get("action_type") in ("appointment", "appointment_request")
        )
        cancel_count = sum(
            1 for r in records
            if r.get("action") in ("appointment_cancel", "cancel")
            or r.get("action_type") in ("appointment_cancel", "cancel")
        )
        total_relevant = appointment_count + cancel_count
        return {
            "appointment_frequency": appointment_count,
            "cancellation_rate": (cancel_count / total_relevant) if total_relevant else 0,
            "total_behaviors": len(records),
        }

    def should_send_return_reminder(self, user_id: str = "default_user", days_threshold: int = 30) -> bool:
        preferences = self.analyze_user_preferences(user_id)
        last_appointment = preferences.get("last_appointment_date")
        if not last_appointment:
            return False
        if isinstance(last_appointment, str):
            try:
                last_appointment = datetime.fromisoformat(last_appointment.replace("Z", "+00:00"))
            except ValueError:
                return False
        return (datetime.now() - last_appointment).days >= days_threshold

    def generate_return_message(self, user_id: str = "default_user") -> Optional[str]:
        preferences = self.analyze_user_preferences(user_id)
        service = preferences.get("favorite_service") or "按摩"
        return f"您好，好久不见了，要不要预约一次{service}放松一下？"
