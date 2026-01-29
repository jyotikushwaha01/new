from mcp.server.fastmcp import FastMCP
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.http import MediaIoBaseDownload
from starlette.responses import JSONResponse
from pathlib import Path
from typing import List, Dict, Optional
import io
import base64

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

mcp = FastMCP("google-drive-mcp")

def get_drive_service():
    """Build and return an authenticated Google Drive API service.

    Uses token caching at google-drive-mcp/token.json to avoid repeated OAuth prompts.
    Expects OAuth client secrets at google-drive-mcp/credentials.json.
    """
    cred_path = Path(__file__).parent / "credentials.json"
    token_path = Path(__file__).parent / "token.json"

    creds: Optional[Credentials] = None
    if token_path.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        except Exception:
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not cred_path.exists():
                raise FileNotFoundError(
                    "credentials.json not found. Place your OAuth client secrets in google-drive-mcp/credentials.json"
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(cred_path), SCOPES)
            creds = flow.run_local_server(port=0)
            # Cache the token for future runs
            try:
                token_path.write_text(creds.to_json())
            except Exception:
                pass

    return build("drive", "v3", credentials=creds)

@mcp.tool()
def list_files(page_size: int = 10):
    """List files in Google Drive"""
    service = get_drive_service()
    results = service.files().list(
        pageSize=page_size,
        fields="files(id, name, mimeType, size)"
    ).execute()
    return results.get("files", [])

@mcp.tool()
def search_files(query: str, page_size: int = 10) -> List[Dict]:
    """Search files by name or other Drive query.

    Example query: name contains 'report' and mimeType != 'application/vnd.google-apps.folder'
    See https://developers.google.com/drive/api/guides/search-files for query syntax.
    """
    service = get_drive_service()
    resp = service.files().list(
        q=query,
        pageSize=page_size,
        fields="files(id, name, mimeType, size)"
    ).execute()
    return resp.get("files", [])

@mcp.tool()
def get_file_metadata(file_id: str) -> Dict:
    """Get file metadata for a given fileId."""
    service = get_drive_service()
    return service.files().get(
        fileId=file_id,
        fields="id, name, mimeType, size, parents, createdTime, modifiedTime, webViewLink, webContentLink, owners"
    ).execute()

@mcp.tool()
def download_file_base64(file_id: str) -> Dict:
    """Download a file's raw bytes and return as base64 along with basic metadata.

    Note: For Google Docs/Sheets/Slides, use export APIs (not raw download). This tool is for binary/file
    content (e.g., PDFs, images, text files). Returns { id, name, mimeType, size, dataBase64 }.
    """
    service = get_drive_service()
    meta = service.files().get(
        fileId=file_id,
        fields="id, name, mimeType, size"
    ).execute()

    fh = io.BytesIO()
    request = service.files().get_media(fileId=file_id)
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        status, done = downloader.next_chunk()

    data_base64 = base64.b64encode(fh.getvalue()).decode("ascii")

    return {
        "id": meta.get("id"),
        "name": meta.get("name"),
        "mimeType": meta.get("mimeType"),
        "size": meta.get("size"),
        "dataBase64": data_base64,
    }

# Optional: root route so visiting http://127.0.0.1:8000 returns something
@mcp.custom_route("/", methods=["GET"])
async def root(_request):
    return JSONResponse({
        "status": "ok",
        "name": "google-drive-mcp",
        "endpoints": {
            "sse": "/sse",
            "messages": "/messages/"
        }
    })

if __name__ == "__main__":
    # Run FastMCP as an HTTP SSE server
    mcp.run(transport="sse")
