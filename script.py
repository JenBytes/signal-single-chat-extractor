import json

FOLDER_PATH = ""
INPUT_FILE = "main.jsonl"
OUTPUT_FILE = "chat_327.json"
TARGET_CHAT_ID = "327"

file_path = FOLDER_PATH + INPUT_FILE


results = []

with open(file_path, "r", encoding="utf-8") as infile:
    for line in infile:
        # avoids parsing unrelated data early to keep memory low
        if f'"chatId":"{TARGET_CHAT_ID}"' not in line:
            continue

        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            # skips malformed or partial json lines
            continue

        chat_item = obj.get("chatItem")
        if not chat_item:
            continue

        if chat_item.get("chatId") == TARGET_CHAT_ID:
            results.append(chat_item)

with open(OUTPUT_FILE, "w", encoding="utf-8") as outfile:
    json.dump(results, outfile, ensure_ascii=False, indent=2)

print(f"extracted {len(results)} messages into {OUTPUT_FILE}")
