"""ادغام فایل وضعیت محلی با نسخهٔ ریموت (برای اجراهای هم‌زمان).

اگر دو اجرا هم‌زمان وضعیت را تغییر دهند، این اسکریپت اجتماع شناسه‌ها را می‌سازد
تا هیچ اجرایی پست‌های اجرای دیگر را دوباره منتشر نکند.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

STATE_FILE = Path("sent_tweets.json")
MAX_IDS = 8000


def parse(text: str) -> list[str]:
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return []
    if not isinstance(data, list):
        return []
    return [str(item) for item in data]


def read_remote(ref: str) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "show", f"{ref}:sent_tweets.json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
    except (subprocess.CalledProcessError, OSError) as exc:
        print(f"⚠️ خواندن وضعیت ریموت ناموفق ({ref}): {exc}")
        return []
    return parse(result.stdout)


def main() -> int:
    local = parse(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else []
    merged = list(dict.fromkeys(local))
    for tid in read_remote(sys.argv[1] if len(sys.argv) > 1 else "origin/main"):
        if tid not in merged:
            merged.append(tid)
    merged = merged[-MAX_IDS:]
    STATE_FILE.write_bytes(
        (json.dumps(merged, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(f"✅ وضعیت ادغام شد: {len(merged)} شناسه")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
