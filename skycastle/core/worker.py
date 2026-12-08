# core/worker.py
# BotWorker — one token, one session, open_dm + send loop

from __future__ import annotations

import random
import threading
import time
from typing import Optional

import requests

from config import API, UA, SUPER_PROPS, DEFAULT_INTERVAL


class RateLimit(Exception):
    def __init__(self, retry_after: float):
        self.retry_after = float(retry_after)


class BotWorker:
    """한 토큰 = 한 워커. 독립 Session + 독립 DM 채널."""

    def __init__(self, token: str, idx: int, delay: float = DEFAULT_INTERVAL):
        self.raw = token.strip()
        self.idx = idx
        self.delay = max(0.05, float(delay))
        self.s = requests.Session()

        auth = self.raw
        if not auth.lower().startswith("bot ") and len(auth) < 80:
            auth = f"Bot {auth}"

        self.s.headers.update(
            {
                "Authorization": auth,
                "User-Agent": UA,
                "Content-Type": "application/json",
                "X-Super-Properties": SUPER_PROPS,
            }
        )

        self.name = f"bot-{idx}"
        self.user_id: Optional[str] = None
        self.channel_id: Optional[str] = None
        self.sent = 0
        self.fail = 0
        self.last_error: Optional[str] = None
        self.lock = threading.Lock()
        self._alive = True

    def _handle(self, r: requests.Response) -> dict:
        if r.status_code == 429:
            data = {}
            try:
                data = r.json()
            except Exception:
                pass
            retry = float(
                data.get("retry_after")
                or r.headers.get("Retry-After")
                or 3
            )
            raise RateLimit(retry)

        if r.status_code in (401, 403):
            body = (r.text or "")[:160]
            raise RuntimeError(f"{r.status_code}:{body}")

        if r.status_code >= 500:
            raise RuntimeError(f"5xx:{r.status_code}")

        if r.status_code in (201, 204) or not r.content:
            return {}
        try:
            return r.json()
        except Exception:
            return {}

    def _req(self, method: str, path: str, **kwargs) -> dict:
        url = f"{API}{path}"
        tries = 0
        while self._alive and tries < 12:
            tries += 1
            try:
                r = self.s.request(method, url, timeout=20, **kwargs)
                out = self._handle(r)
                time.sleep(self.delay + random.uniform(0, self.delay * 0.35))
                return out
            except RateLimit as e:
                time.sleep(e.retry_after + 0.3)
            except requests.RequestException as e:
                self.last_error = str(e)
                time.sleep(2.0 + random.uniform(0, 1.0))
            except RuntimeError as e:
                self.last_error = str(e)
                raise
        raise RuntimeError(self.last_error or "max retries")

    def identify(self) -> bool:
        try:
            me = self._req("GET", "/users/@me")
            self.name = (me.get("username") or self.name)[:20]
            self.user_id = str(me.get("id", ""))
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def open_dm(self, target_id: str) -> bool:
        try:
            data = self._req(
                "POST",
                "/users/@me/channels",
                json={"recipient_id": str(target_id)},
            )
            self.channel_id = data.get("id")
            return bool(self.channel_id)
        except Exception as e:
            self.last_error = str(e)
            return False

    def send(self, content: str) -> bool:
        if not self.channel_id:
            return False
        try:
            self._req(
                "POST",
                f"/channels/{self.channel_id}/messages",
                json={"content": content},
            )
            with self.lock:
                self.sent += 1
            return True
        except Exception as e:
            self.last_error = str(e)
            with self.lock:
                self.fail += 1
            return False

    def stop(self) -> None:
        self._alive = False