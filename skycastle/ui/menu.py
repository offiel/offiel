# ui/menu.py
# banner, help, version, console helpers

from __future__ import annotations

import os
import threading
from datetime import datetime

from config import VERSION, TOKEN_FILE, LOG_FILE
from art import print_art

try:
    from rich.console import Console

    RICH = True
    _console = Console()
except ImportError:
    RICH = False
    _console = None

_log_lock = threading.Lock()


def log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    with _log_lock:
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass


def cprint(msg: str, style: str = "") -> None:
    if RICH and _console and style:
        _console.print(msg, style=style)
    else:
        print(msg)


def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause(msg: str = "엔터...") -> None:
    try:
        input(msg)
    except EOFError:
        pass


def print_banner() -> None:
    clear()
    print_art()
    print()
    print(f"  SKYCASTLE / DISCORD BOT DM  v{VERSION}")
    print()
    print("[H] Help          [V] Version")
    print()
    print("[Discord]                              [Session]")
    print("[01] Send one direct message           [00] Exit")
    print("[02] Repeat concurrently with multiple bots")
    print("[03] Token check (validate all)")
    print("[04] Show loaded tokens (masked)")
    print()


def help_text() -> None:
    text = f"""
[도움말] SkyCastle v{VERSION}

  token.txt
    · 스크립트와 같은 폴더
    · 한 줄 = 토큰 하나
    · # 으로 시작하면 주석
    · 봇 토큰 / 유저 토큰 둘 다 가능
    · 봇 토큰은 앞에 'Bot ' 붙여도 되고 안 붙여도 자동 처리

  [01] Send one direct message
    · 로드된 토큰 중 첫 번째만 사용
    · 대상 유저 ID 하나에게 메시지 1회

  [02] Repeat concurrently with multiple bots
    · token.txt 전부 동시 가동
    · 같은 유저 ID에게 각자 N회 반복 전송
    · 입력 항목:
        받는 사람 유저 ID
        보낼 메시지
        첫 전송 전 대기 (초)
        각 봇의 반복 전송 간격 (초, 0보다 크게)
        봇당 반복 횟수
        메시지에 봇이름/번호 붙이기 (y/N)

  [03] Token check
    · 모든 토큰 /users/@me 호출해서 유효성 확인

  [04] Show loaded tokens
    · 마스킹해서 목록만 보여줌

  로그: {LOG_FILE}
  토큰 파일: {os.path.abspath(TOKEN_FILE)}
"""
    cprint(text)
    pause()


def show_version() -> None:
    cprint(f"SkyCastle  —  DISCORD BOT DM  v{VERSION}")
    cprint(f"rich: {'yes' if RICH else 'no (pip install rich)'}")
    cprint(f"token file: {os.path.abspath(TOKEN_FILE)}")
    pause()