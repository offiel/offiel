# core/jobs.py
# concurrent worker jobs for mode 01 / 02

from __future__ import annotations

import random
import time
from typing import Dict, List

from core.worker import BotWorker


def job_single(worker: BotWorker, target_id: str, message: str) -> Dict:
    """[01] 한 토큰 → 한 번 전송."""
    if not worker.identify():
        return {
            "name": worker.name,
            "sent": 0,
            "fail": 1,
            "err": f"login:{worker.last_error}",
        }
    if not worker.open_dm(target_id):
        return {
            "name": worker.name,
            "sent": 0,
            "fail": 1,
            "err": f"open:{worker.last_error}",
        }
    ok = worker.send(message)
    return {
        "name": worker.name,
        "sent": worker.sent,
        "fail": worker.fail,
        "err": None if ok else worker.last_error,
    }


def job_flood(
    worker: BotWorker,
    target_id: str,
    message: str,
    count: int,
    first_wait: float,
    tag: bool,
) -> Dict:
    """[02] 한 토큰 → count회 반복."""
    if first_wait > 0:
        time.sleep(first_wait + random.uniform(0, 0.5))

    if not worker.identify():
        return {
            "name": worker.name,
            "sent": 0,
            "fail": count,
            "err": f"login:{worker.last_error}",
        }
    if not worker.open_dm(target_id):
        return {
            "name": worker.name,
            "sent": 0,
            "fail": count,
            "err": f"open:{worker.last_error}",
        }

    for i in range(1, count + 1):
        if not worker._alive:
            break
        body = f"{message} [{worker.name}:{i}]" if tag else message
        worker.send(body)
        if i % 20 == 0:
            time.sleep(random.uniform(2.0, 5.0))

    return {
        "name": worker.name,
        "sent": worker.sent,
        "fail": worker.fail,
        "err": None,
    }


def run_concurrent(
    workers: List[BotWorker],
    target_id: str,
    message: str,
    count: int,
    first_wait: float,
    tag: bool,
    max_workers: int = 40,
) -> List[Dict]:
    from concurrent.futures import ThreadPoolExecutor, as_completed

    results: List[Dict] = []
    with ThreadPoolExecutor(max_workers=min(len(workers), max_workers)) as ex:
        futs = [
            ex.submit(
                job_flood,
                w,
                target_id,
                message,
                count,
                first_wait,
                tag,
            )
            for w in workers
        ]
        for fut in as_completed(futs):
            try:
                results.append(fut.result())
            except Exception as e:
                results.append(
                    {"name": "?", "sent": 0, "fail": 0, "err": str(e)}
                )
    return results