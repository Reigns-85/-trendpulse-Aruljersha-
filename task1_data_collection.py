import requests
import json
import os
from datetime import datetime

TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"

headers = {"User-Agent": "TrendPulse/1.0"}

categories = {
    "technology": ["ai", "software", "tech", "code", "computer", "data", "cloud", "api", "gpu", "llm"],
    "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
    "sports": ["nfl", "nba", "fifa", "sport", "team", "player", "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology", "discovery", "nasa", "genome"],
    "entertainment": ["movie", "film", "music", "netflix", "game", "book", "show", "award", "streaming"]
}

def get_category(title):
    title = title.lower()
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in title:
                return category
    return None

print("Fetching story IDs...")

try:
    response = requests.get(TOP_STORIES_URL, headers=headers, timeout=5)
    story_ids = response.json()[:400]
except:
    print("Error fetching top stories")
    story_ids = []

collected_data = []
category_count = {cat: 0 for cat in categories}

print("Fetching stories...")

for i, story_id in enumerate(story_ids):
    try:
        url = ITEM_URL.format(story_id)
        res = requests.get(url, headers=headers, timeout=5)
        story = res.json()

        if story is None or "title" not in story:
            continue

        title = story["title"]
        category = get_category(title)

        if category and category_count[category] < 25:
            collected_data.append({
                "post_id": story.get("id"),
                "title": title,
                "category": category,
                "score": story.get("score", 0),
                "num_comments": story.get("descendants", 0),
                "author": story.get("by", "unknown"),
                "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            category_count[category] += 1
            print(f"Collected {len(collected_data)} stories...")

        # stop early
        if all(count >= 15 for count in category_count.values()):
            break

    except:
        print("Skipped slow story:", story_id)

# create folder
if not os.path.exists("data"):
    os.makedirs("data")

filename = f"data/trends_{datetime.now().strftime('%Y%m%d')}.json"

with open(filename, "w", encoding="utf-8") as f:
    json.dump(collected_data, f, indent=4)

print(f"\nDONE ✅ Collected {len(collected_data)} stories.")
print(f"Saved to {filename}")