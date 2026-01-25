import json
import argparse
from collections import OrderedDict


def collect_recipients(file_path):
    recipients = OrderedDict()

    with open(file_path, "r", encoding="utf-8") as infile:
        for line in infile:
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            recipient = obj.get("recipient")
            if not recipient:
                continue

            rid = recipient.get("id")
            if not rid or rid in recipients:
                continue

            if "contact" in recipient:
                contact = recipient["contact"]

                profile_name = contact.get("profileGivenName")
                system_name = contact.get("systemGivenName")
                system_family = contact.get("systemFamilyName")

                display_name = None

                if profile_name and system_name:
                    if system_family:
                        display_name = f"{profile_name} ({system_name} {system_family})"
                    else:
                        display_name = f"{profile_name} ({system_name})"
                else:
                    display_name = profile_name or system_name or "unknown"

                recipients[rid] = {
                    "type": "contact",
                    "name": display_name
                }

            elif "group" in recipient:
                group = recipient["group"]
                title = (
                    group.get("snapshot", {})
                    .get("title", {})
                    .get("title", "unnamed group")
                )

                recipients[rid] = {
                    "type": "group",
                    "name": title
                }

    return recipients


def list_recipients(recipients):
    print("\navailable chats:\n")

    for rid, info in recipients.items():
        print(f"[{info['type']}] {info['name'].ljust(35)} id: {rid}")

    print()


def extract_chat_json(file_path, chat_id, output_file):
    results = []

    with open(file_path, "r", encoding="utf-8") as infile:
        for line in infile:
            if f'"chatId":"{chat_id}"' not in line:
                continue

            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            chat_item = obj.get("chatItem")
            if not chat_item:
                continue

            if chat_item.get("chatId") == chat_id:
                results.append(chat_item)

    with open(output_file, "w", encoding="utf-8") as outfile:
        json.dump(results, outfile, ensure_ascii=False, indent=2)

    print(f"extracted {len(results)} messages into {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="extract chats from signal jsonl exports"
    )

    parser.add_argument(
        "file",
        help="path to main.jsonl file"
    )

    parser.add_argument(
        "--chat-id",
        help="chat id to extract"
    )

    parser.add_argument(
        "--format",
        choices=["json", "text"],
        default="json",
        help="output format (text is not implemented yet)"
    )

    args = parser.parse_args()

    recipients = collect_recipients(args.file)

    if not args.chat_id:
        list_recipients(recipients)
        print("run again with --chat-id <id> to extract a chat")
        return

    if args.format == "json":
        output_file = f"chat_{args.chat_id}.json"
        extract_chat_json(args.file, args.chat_id, output_file)
    else:
        print("text export is not implemented yet")


if __name__ == "__main__":
    main()
