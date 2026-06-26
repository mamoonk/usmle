import uuid
import time
import hashlib
from collections import defaultdict
from datetime import datetime, timedelta


class ContentSecurityService:
    def __init__(self):
        self._rate_limit_store: dict[str, list[float]] = defaultdict(list)
        self._session_store: dict[str, set[str]] = defaultdict(set)

    def generate_watermark(self, user_id: uuid.UUID) -> str:
        raw = f"user:{user_id}:rendered:{datetime.utcnow().isoformat()}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def validate_request_rate(
        self, ip: str, user_id: uuid.UUID | None = None,
        max_requests: int = 100, window_seconds: int = 60,
    ) -> bool:
        key = f"{ip}:{user_id}" if user_id else ip
        now = time.time()
        window_start = now - window_seconds

        timestamps = self._rate_limit_store[key]
        self._rate_limit_store[key] = [t for t in timestamps if t > window_start]

        if len(self._rate_limit_store[key]) >= max_requests:
            return False

        self._rate_limit_store[key].append(now)
        return True

    def detect_scraping(self, request_pattern: list[dict]) -> bool:
        if len(request_pattern) < 10:
            return False

        intervals = []
        for i in range(1, len(request_pattern)):
            prev = request_pattern[i - 1].get("timestamp", 0)
            curr = request_pattern[i].get("timestamp", 0)
            intervals.append(curr - prev)

        if not intervals:
            return False

        avg_interval = sum(intervals) / len(intervals)
        if avg_interval < 0.5:
            return True

        endpoints = [r.get("endpoint", "") for r in request_pattern]
        unique_endpoints = len(set(endpoints))
        if unique_endpoints <= 2 and len(request_pattern) > 20:
            return True

        return False

    def check_account_sharing(self, session_data: dict) -> bool:
        user_id = session_data.get("user_id")
        ip = session_data.get("ip")
        if not user_id or not ip:
            return False

        self._session_store[str(user_id)].add(ip)

        unique_ips = len(self._session_store[str(user_id)])
        if unique_ips >= 4:
            return True

        return False
