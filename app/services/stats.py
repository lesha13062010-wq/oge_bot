import json
import os
from aiogram import types

from app.config import STATS_FILE


def load_stats() -> dict:
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_stats(stats: dict):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)


user_stats = load_stats()


def update_user_stat(user: types.User, is_correct: bool):
    uid = str(user.id)
    if uid not in user_stats:
        user_stats[uid] = {"solved": 0, "correct": 0}
    user_stats[uid]["name"] = user.full_name
    user_stats[uid]["username"] = f"@{user.username}" if user.username else "нет юзернейма"
    user_stats[uid]["solved"] += 1
    if is_correct:
        user_stats[uid]["correct"] += 1
    save_stats(user_stats)
