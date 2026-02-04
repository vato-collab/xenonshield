import time
from collections import defaultdict
from typing import Dict, Tuple

from fastapi import HTTPException, Request, status

from .config import settings


class RateLimiter:
    def __init__(self, limit_per_minute: int) -> None:
        self.limit = limit_per_minute
        self.hits: Dict[Tuple[str, int], int] = defaultdict(int)

    def check(self, request: Request) -> None:
        now_bucket = int(time.time() // 60)
        key = (request.client.host if request.client else "unknown", now_bucket)
        self.hits[key] += 1
        if self.hits[key] > self.limit:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")


rate_limiter = RateLimiter(settings.rate_limit_per_minute)


class TenantRateLimiter:
    def __init__(self, limit_per_minute: int) -> None:
        self.limit = limit_per_minute
        self.hits: Dict[Tuple[str, str, int], int] = defaultdict(int)

    def check(self, request: Request, tenant_id: str) -> None:
        now_bucket = int(time.time() // 60)
        client = request.client.host if request.client else "unknown"
        key = (tenant_id, client, now_bucket)
        self.hits[key] += 1
        if self.hits[key] > self.limit:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Tenant rate limit exceeded")


tenant_rate_limiter = TenantRateLimiter(settings.tenant_rate_limit_per_minute)
