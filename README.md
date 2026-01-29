# Google Drive MCP Server

A minimal MCP server that exposes Google Drive tools (list, search, metadata, download) over HTTP SSE via FastMCP.

## Prerequisites
- Python 3.9+
- A Google Cloud OAuth client (Desktop app) JSON: place at `google-drive-mcp/credentials.json`
- Git and a GitHub repo (optional, for PR flow)

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install mcp google-api-python-client google-auth-oauthlib starlette uvicorn
```

## Run
```bash
# Start the MCP SSE server
python google-drive-mcp/server.py
# First run will open a browser for Google OAuth; token is cached at google-drive-mcp/token.json
```

## Tools
- `list_files(page_size=10)`: Returns basic info: id, name, mimeType, size
- `search_files(query, page_size=10)`: Drive query syntax (e.g., `name contains 'report' and mimeType!='application/vnd.google-apps.folder'`)
- `get_file_metadata(file_id)`: Rich metadata including links and timestamps
- `download_file_base64(file_id)`: Raw bytes as base64 for non-Google Docs files

## Security
- `google-drive-mcp/token.json` is ignored by git.
- Do not commit `google-drive-mcp/credentials.json`. Rotate credentials if they were previously committed.

## PR Workflow (summary)
1. Create a branch (e.g., `feature/ini`) and commit changes.
2. Push: `git push -u origin feature/ini`
3. Open PR: https://github.com/<owner>/<repo>/compare/main...feature/ini
