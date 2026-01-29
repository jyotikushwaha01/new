from mcp.server.fastmcp import FastMCP
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from starlette.responses import JSONResponse

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

mcp = FastMCP("google-drive-mcp")

def get_drive_service():
    flow = InstalledAppFlow.from_client_secrets_file(
        "credentials.json",
        SCOPES
    )
    creds = flow.run_local_server(port=0)
    return build("drive", "v3", credentials=creds)

@mcp.tool()
def list_files(page_size: int = 10):
    """List files in Google Drive"""
    service = get_drive_service()
    results = service.files().list(
        pageSize=page_size,
        fields="files(id, name)"
    ).execute()
    return results.get("files", [])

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
