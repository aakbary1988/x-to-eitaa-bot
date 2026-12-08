"""ادغام فایل وضعیت محلی با نسخهٔ ریموت (برای اجراهای هم‌زمان).

اگر دو اجرا هم‌زمان وضعیت را تغییر دهند، این اسکریپت اجتماع شناسه‌ها و
رکورد پست‌ها را می‌سازد تا هیچ اجرایی پست‌های اجرای دیگر را دوباره منتشر
نکند و آمار بازدید از دست نرود. فرمت قدیمی (لیست سادهٔ شناسه‌ها) هم پشتیبانی
می‌شود.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

STATE_FILE = Path("sent_tweets.json")
MAX_IDS = 8000
MAX_POSTS = 300


def parse(text: str) -> dict:
    state: dict = {"ids": [], "posts": [], "streak": 0, "last_alert_streak": 0}
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return state
    if isinstance(data, list):  # فرمت قدیمی
        state["ids"] = [str(item) for item in data]
        return state
    if not isinstance(data, dict):
        return state

    if isinstance(data.get("ids"), list):
        state["ids"] = [str(item) for item in data["ids"]]
    if isinstance(data.get("posts"), list):
        state["posts"] = [
            item for item in data["posts"] if isinstance(item, dict) and item.get("id")
        ]
    for key in ("streak", "last_alert_streak"):
        try:
            state[key] = int(data.get(key) or 0)
        except (TypeError, ValueError):
            state[key] = 0
    return state


def read_remote(ref: str) -> dict:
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
        return parse("")
    return parse(result.stdout)


def latest_ts(posts: list[dict]) -> str:
    return max((str(item.get("ts") or "") for item in posts), default="")


def merge_posts(local_posts: list[dict], remote_posts: list[dict]) -> list[dict]:
    merged: dict[str, dict] = {}
    # محلی آخر اعمال می‌شود تا در حالت تساوی، نسخهٔ تازه‌تر محلی بماند
    for post in list(remote_posts) + list(local_posts):
        post_id = str(post.get("id") or "")
        if not post_id:
            continue
        existing = merged.get(post_id)
        if existing is None or (post.get("views") or 0) >= (existing.get("views") or 0):
            merged[post_id] = post
    ordered = sorted(merged.values(), key=lambda item: str(item.get("ts") or ""))
    return ordered[-MAX_POSTS:]


def merge_streak(local: dict, remote: dict) -> tuple[int, int]:
    """شمارندهٔ خاموشی از اجرایی می‌آید که آخرین پست را داشته (یا دیرتر شروع شده)."""
    local_ts = latest_ts(local["posts"])
    remote_ts = latest_ts(remote["posts"])
    if local_ts and remote_ts and local_ts != remote_ts:
        streak = local["streak"] if local_ts > remote_ts else remote["streak"]
    else:
        streak = max(local["streak"], remote["streak"])
    # هشدارهای ارسال‌شده هرگز عقب نمی‌روند (تا هشدار تکراری فرستاده نشود)
    last_alert = max(local["last_alert_streak"], remote["last_alert_streak"])
    return streak, last_alert


def main() -> int:
    local = (
        parse(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else parse("")
    )
    remote = read_remote(sys.argv[1] if len(sys.argv) > 1 else "origin/main")

    ids = list(dict.fromkeys(local["ids"] + remote["ids"]))[-MAX_IDS:]
    posts = merge_posts(local["posts"], remote["posts"])
    streak, last_alert = merge_streak(local, remote)
    merged = {
        "ids": ids,
        "posts": posts,
        "streak": streak,
        "last_alert_streak": last_alert,
    }
    STATE_FILE.write_bytes(
        (json.dumps(merged, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    print(
        f"✅ وضعیت ادغام شد: {len(ids)} شناسه، {len(posts)} پست، "
        f"شمارندهٔ خاموشی {streak}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
