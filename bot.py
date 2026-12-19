import json
import os
import time
import requests

WEBHOOK_URL = os.environ["LOLKA_WEBHOOK"]
API_URL = "https://www.gamerpower.com/api/giveaways"
STATE_FILE = "sent_giveaways.json"


def load_sent():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_sent(sent_ids):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(sent_ids)), f)


def main():
    sent_ids = load_sent()
    is_first_run = not os.path.exists(STATE_FILE)

    resp = requests.get(API_URL, timeout=15)
    resp.raise_for_status()
    giveaways = resp.json()

    # При первом запуске отправляем только 3 свежие раздачи, остальные помечаем как прочитанные
    if is_first_run:
        for item in giveaways[3:]:
            sent_ids.add(item["id"])
        giveaways = giveaways[:3]

    for item in reversed(giveaways):
        gid = item["id"]
        if gid in sent_ids:
            continue

        worth = item.get("worth", "N/A")
        worth_text = f"~~{worth}~~ **Бесплатно**" if worth != "N/A" else "**Бесплатно**"

        payload = {
            "username": "FreeStuff",
            "embeds": [
                {
                    "title": item["title"],
                    "url": item["open_giveaway_url"],
                    "description": item["description"][:250] + ("..." if len(item["description"]) > 250 else ""),
                    "color": 3066993,
                    "fields": [
                        {"name": "Цена", "value": worth_text, "inline": True},
                        {"name": "Платформа", "value": item.get("platforms", "PC"), "inline": True},
                        {"name": "Доступно до", "value": item.get("end_date", "Не указано"), "inline": True},
                    ],
                    "image": {"url": item.get("image", "")},
                    "footer": {"text": "Раздача игр • Бесплатно"}
                }
            ]
        }

        wh_resp = requests.post(WEBHOOK_URL, json=payload, timeout=15)
        wh_resp.raise_for_status()
        sent_ids.add(gid)
        print(f"Отправлено: {item['title']}")
        time.sleep(2)

    save_sent(sent_ids)


if __name__ == "__main__":
    main()
