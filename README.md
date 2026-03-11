# Signal single chat extractor
command-line tool to extract single chats from Signal exported chat history

## Usage
### list all chats (contacts + groups)
`python signal_extract.py /path/to/main.jsonl`

### list contacts
`python signal_extract.py /path/to/main.jsonl --list-contacts`

### list groups
`python signal_extract.py /path/to/main.jsonl --list-groups`


### extract one chat as json
`python signal_extract.py /path/to/main.jsonl --chat-id <id>  --format json`

### extract one chat as text file
`python signal_extract.py /path/to/main.jsonl --chat-id <id>  --format text`


## Requirements
- Python 3.7 or later
- exported chat history from Signal: `main.jsonl` export file


## Planned Features:
1. **support multiple chats**
    - CLI option to accept multiple chat IDs and extract all the chats 

2. **export with full content**
    - export that exports not only the JSON (or text) of the message content, but also the media (pictures and videos) to a folder

3. **HTML Viewer:**
    - simple, offline HTML view of the extracted chats
    - The HTML page will mimic the Signal app's conversation display, including embedded media such as images
