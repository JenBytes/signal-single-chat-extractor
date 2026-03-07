# Signal single chat extractor
command-line tool to extract single chats from Signal exported chat history

## Usage
### list all chats (contacts + groups)
`python signal_extract.py /path/to/main.jsonl`

### list contacts
`python signal_extract.py /path/to/main.jsonl --list-contacts`

### list groups
`python signal_extract.py /path/to/main.jsonl --list-groups`


### directly extract one chat as json
`python signal_extract.py /path/to/main.jsonl --chat-id <id>  --format json`


## Requirements
- Python 3.7 or later
- exported chat history from Signal: `main.jsonl` export file


## Planned Features:
1. **Text Log Export:**
    - Option to export chats into a plain-text log format for easier readability.
    - Each line will represent one message in a format similar to:  
     ```
     [2022-05-15 14:32] Alice: Hey, how are you?
     [2022-05-15 14:33] Bella: All good, thanks!
     ```

2. **support multiple chats**
    - CLI option to accept multiple chat IDs and extract all the chats 

3. **export with full content**
    - export that exports not only the JSON (or text) of the message content, but also the media (pictures and videos) to a folder

4. **HTML Viewer:**
    - simple, offline HTML view of the extracted chats
    - The HTML page will mimic the Signal app's conversation display, including embedded media such as images
