# core/tokens.py
# token.txt load / sample / mask

from __future__ import annotations

import os
from typing import List

from config import TOKEN_FILE


def load_tokens(path: str = TOKEN_FILE) -> List[str]:
    if not os.path.isfile(path):
        return []
    out: List[str] = []
    seen = set()
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            t = line.strip()
            if not t or t.startswith("#"):
                continue
            if t not in seen:
                seen.add(t)
                out.append(t)
    return out


def save_sample_token_file(path: str = TOKEN_FILE) -> None:
    if os.path.isfile(path):
        return
    with open(path, "w", encoding="utf-8") as f:
        f.write("# SkyCastle token.txt\n")
        f.write("# 한 줄에 토큰 하나. # 으로 시작하면 주석\n")
        f.write("# 봇 토큰 예시: xxxxxx.yyyyyy.zzzzzz\n")
        f.write("# 유저 토큰도 그대로 넣으면 됨\n")


def mask_token(token: str) -> str:
    t = token.strip()
    if len(t) > 16:
        return t[:8] + "..." + t[-6:]
    if len(t) > 6:
        return t[:3] + "****" + t[-2:]
    return "****"