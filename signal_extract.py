import json
import argparse
from collections import OrderedDict
from datetime import datetime, timezone


def collect_recipients(file_path):
    recipients = OrderedDict()
    account_name = None

    with open(file_path, "r", encoding="utf-8") as infile:
        for line in infile:
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            account = obj.get("account")
            if account:
                account_name = account.get("givenName")

            recipient = obj.get("recipient")
            if not recipient:
                continue

            recipient_id = recipient.get("id")
            if not recipient_id or recipient_id in recipients:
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

                recipients[recipient_id] = {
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

                recipients[recipient_id] = {
                    "type": "group",
                    "name": title
                }

            elif "self" in recipient:
                recipients[recipient_id] = {
                    "type": "self",
                    "name": account_name
                }
                

    return recipients


def list_recipients(recipients, chat_type = None):
    print("\navailable chats:\n")

    for recipient_id, info in recipients.items():
        if info['type'] == "contact" and chat_type == "contacts":
            print(f"{info['name'].ljust(35)} id: {recipient_id}")
        if info['type'] == "group" and chat_type == "groups":
            print(f"{info['name'].ljust(35)} id: {recipient_id}")
        
        if not chat_type: 
            print(f"[{info['type']}] {info['name'].ljust(35)} id: {recipient_id}")

    print()


def extract_chat_json(file_path, chat_id, output_file):
    results = []

    with open(file_path, "r", encoding="utf-8") as input_file:
        for line in input_file:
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

    with open(output_file, "w", encoding="utf-8") as extracted_output_file:
        json.dump(results, extracted_output_file, ensure_ascii=False, indent=2)

    print(f"extracted {len(results)} messages into {output_file}")


def extract_chat_text(file_path, chat_id, output_file, recipients):
    results = []

    with open(file_path, "r", encoding="utf-8") as input_file:
        line_number = 0
        for line in input_file:
            
            line_number += 1
            message_line = None 

            
            if f'"chatId":"{chat_id}"' not in line:
                continue
                        
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"There was an error decoding line {line_number}")
                print(e)
                continue

            chat_item = obj.get("chatItem")

            if not chat_item: 
                continue

            if chat_item.get("chatId") == chat_id:
                author = chat_item.get("authorId")
                author_name = get_author_name(author, recipients)
                raw_timestamp = int(chat_item.get("dateSent")) / 1000
                timestamp = datetime.fromtimestamp(raw_timestamp, tz=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M") # formatted & local timezone
                
                try:
                    if "standardMessage" in chat_item:
                        
                        content = chat_item["standardMessage"]["text"].get("body")

                        if "quote" in chat_item["standardMessage"]:
                            quote = chat_item["standardMessage"]["quote"]
                            quote_author = get_author_name(quote.get("authorId", "UnknownAuthor"), recipients)
                            quote_body = quote.get("text", {}).get("body", "Quoted message not found")
                            quoted_message = f"(Quoted from {quote_author}: \n>{quote_body}\n)"
                            message_line = f"[{timestamp}] {author_name}: {quoted_message} {content}"

                        elif "stickerMessage" in chat_item:
                            content = chat_item["stickerMessage"]["sticker"].get("emoji", "🖼")
                            message_line = f"[{timestamp}] {author_name} sent a sticker {content}"
                    
                        elif "updateMessage" in chat_item:
                            update_type = chat_item["updateMessage"]["simpleUpdate"].get("type", "UnknownUpdate")
                            
                            if update_type == "MESSAGE_REQUEST_ACCEPTED": 
                                message_line = f"[{timestamp}] {author_name} has accepted your message request"
                            else: 
                                message_line = f"[{timestamp}] {author_name}: =={update_type}=="
                        
                        else:
                            message_line = f"[{timestamp}] {author_name}: {content}"
                
                except:
                    #Ignore when there's no text
                    continue

            if message_line:
                results.append(message_line + "\n")

    with open(output_file, "w", encoding="utf-8") as extracted_output_file:
        extracted_output_file.writelines(results)
    print(f"extracted {len(results)} messages into {output_file}")


def get_author_name(author_id, recipients):
    recipient = recipients.get(author_id)
    if recipient and "name" in recipient:
        return recipient["name"]
    else:
         print(recipient)
    return author_id # if unknown
    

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
        help="output format"
    )

    parser.add_argument(
        "--list-contacts",
        action="store_true",
        help="only lists contact ids to extract"
    )

    parser.add_argument(
        "--list-groups",
        action="store_true",
        help="only lists group ids to extract"
    )

    args = parser.parse_args()

    recipients = collect_recipients(args.file)

    if args.list_contacts:
        list_recipients(recipients, "contacts")
        print("run again with --chat-id <id> to extract a chat")
        return

    if args.list_groups:
        list_recipients(recipients, "groups")
        print("run again with --chat-id <id> to extract a chat")
        return

    if not args.chat_id:
        list_recipients(recipients)
        print("run again with --chat-id <id> to extract a chat")
        return

    if args.format == "json":
        output_file = f"chat_{args.chat_id}.json"
        extract_chat_json(args.file, args.chat_id, output_file)
    if args.format == "text":
        output_file = f"chat_{args.chat_id}.txt"
        extract_chat_text(args.file, args.chat_id, output_file, recipients)


if __name__ == "__main__":
    main()