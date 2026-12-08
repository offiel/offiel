# ui/modes.py
# menu actions 01 02 03 04

from __future__ import annotations

from typing import List

from config import DEFAULT_INTERVAL, DEFAULT_COUNT, DEFAULT_FIRST_WAIT, MAX_WORKERS
from core.worker import BotWorker
from core.tokens import mask_token
from core.jobs import job_single, run_concurrent
from ui.menu import cprint, pause, log


def mode_01(tokens: List[str]) -> None:
    if not tokens:
        cprint("[-] token.txt 가 비어 있거나 없습니다.")
        pause()
        return

    cprint(f"[+] token.txt에서 봇 토큰 {len(tokens)}개를 불러왔습니다.")
    uid = input("받는 사람 유저 ID: ").strip()
    if not uid.isdigit():
        cprint("[-] 유저 ID는 숫자만")
        pause()
        return

    msg = input("보낼 메시지: ").strip()
    if not msg:
        cprint("[-] 메시지 없음")
        pause()
        return

    w = BotWorker(tokens[0], 0, delay=0.8)
    cprint(f"[*] {w.name} 로그인 시도...")
    result = job_single(w, uid, msg)
    if result.get("err"):
        cprint(f"[-] 실패: {result['err']}")
        log(f"mode01 fail {result}")
    else:
        cprint(f"[+] 전송 완료  sent={result['sent']}")
        log(f"mode01 ok {result}")
    pause()


def mode_02(tokens: List[str]) -> None:
    if not tokens:
        cprint("[-] token.txt 가 비어 있거나 없습니다.")
        pause()
        return

    cprint(f"[+] token.txt에서 봇 토큰 {len(tokens)}개를 불러왔습니다.")
    uid = input("받는 사람 유저 ID: ").strip()
    if not uid.isdigit():
        cprint("[-] 유저 ID는 숫자만")
        pause()
        return

    msg = input("보낼 메시지: ").strip()
    if not msg:
        cprint("[-] 메시지 없음")
        pause()
        return

    try:
        first_wait = float(
            input("첫 전송 전 대기 (초): ").strip() or str(DEFAULT_FIRST_WAIT)
        )
    except ValueError:
        first_wait = DEFAULT_FIRST_WAIT

    try:
        interval = float(
            input("각 봇의 반복 전송 간격 (초, 0보다 크게): ").strip()
            or str(DEFAULT_INTERVAL)
        )
        if interval <= 0:
            interval = DEFAULT_INTERVAL
    except ValueError:
        interval = DEFAULT_INTERVAL

    try:
        count = int(
            input(f"봇당 반복 횟수 (기본 {DEFAULT_COUNT}): ").strip()
            or str(DEFAULT_COUNT)
        )
    except ValueError:
        count = DEFAULT_COUNT

    tag = input("메시지에 봇이름/번호 붙이기? [y/N]: ").strip().lower() == "y"

    workers = [BotWorker(t, i, delay=interval) for i, t in enumerate(tokens)]
    cprint(f"\n[+] {len(workers)}개 워커 동시 가동 → {uid}")
    cprint(f"[*] 간격 {interval}s | 봇당 {count}회 | 첫 대기 {first_wait}s")
    cprint("[*] 진행 중... (Ctrl+C 중단 가능)\n")
    log(f"mode02 start tokens={len(workers)} target={uid} count={count}")

    try:
        results = run_concurrent(
            workers,
            uid,
            msg,
            count,
            first_wait,
            tag,
            max_workers=MAX_WORKERS,
        )
    except KeyboardInterrupt:
        cprint("\n[!] 중단 — 이미 보낸 메시지는 유지")
        for w in workers:
            w.stop()
        results = []

    total_s = sum(r.get("sent", 0) for r in results)
    total_f = sum(r.get("fail", 0) for r in results)
    for r in results:
        err = r.get("err")
        line = err if err else f"sent={r['sent']} fail={r['fail']}"
        cprint(f"  [{r['name']}] {line}")

    cprint(f"\n[done] 전체 성공 {total_s}  |  실패 {total_f}")
    log(f"mode02 done sent={total_s} fail={total_f}")
    pause()


def mode_token_check(tokens: List[str]) -> None:
    if not tokens:
        cprint("[-] token.txt 비어 있음")
        pause()
        return

    cprint(f"[+] {len(tokens)}개 검사 시작\n")
    ok, bad = 0, 0
    for i, t in enumerate(tokens):
        w = BotWorker(t, i, delay=0.4)
        if w.identify():
            cprint(f"  [OK] {w.name} ({w.user_id})")
            ok += 1
        else:
            cprint(f"  [BAD] bot-{i}  {w.last_error}")
            bad += 1
    cprint(f"\n[done] OK {ok}  BAD {bad}")
    log(f"token_check ok={ok} bad={bad}")
    pause()


def mode_show_tokens(tokens: List[str]) -> None:
    if not tokens:
        cprint("[-] 토큰 없음")
        pause()
        return
    cprint(f"[+] {len(tokens)}개 로드됨\n")
    for i, t in enumerate(tokens, 1):
        cprint(f"  {i:02d}. {mask_token(t)}")
    pause()