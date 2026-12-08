#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SkyCastle — Discord multi-token concurrent DM tool
python 3.9+  |  pip install requests rich

실행:
  cd skycastle
  python main.py

token.txt  →  한 줄에 토큰 하나
"""

from __future__ import annotations

import sys
import time

from config import VERSION, TOKEN_FILE
from core.tokens import load_tokens, save_sample_token_file
from ui.menu import print_banner, help_text, show_version, cprint, pause
from ui.modes import mode_01, mode_02, mode_token_check, mode_show_tokens


def main() -> None:
    save_sample_token_file()

    while True:
        tokens = load_tokens()
        print_banner()

        if tokens:
            cprint(f"(token.txt 로드됨: {len(tokens)}개)", "dim")
        else:
            cprint(
                f"(token.txt 없음 — 같은 폴더에 token.txt 파일을 생성해 주세요.)",
                "yellow",
            )
        cprint("")

        try:
            choice = input("(skycastle@discord)\n$ ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            cprint("\nbye")
            break

        if choice in ("00", "0", "exit", "q"):
            cprint("bye")
            break
        if choice in ("h", "help"):
            help_text()
            continue
        if choice in ("v", "version"):
            show_version()
            continue
        if choice in ("01", "1"):
            mode_01(tokens)
            continue
        if choice in ("02", "2"):
            mode_02(tokens)
            continue
        if choice in ("03", "3"):
            mode_token_check(tokens)
            continue
        if choice in ("04", "4"):
            mode_show_tokens(tokens)
            continue

        cprint("[-] 01 / 02 / 03 / 04 / 00 / H / V 만")
        time.sleep(0.7)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nbye")
        sys.exit(0)