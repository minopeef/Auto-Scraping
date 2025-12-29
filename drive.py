from pathlib import Path

import pandas
from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive

# Lazy initialization for Google Drive
_drive = None
_gauth = None


def _get_drive():
    """Get or initialize Google Drive instance."""
    global _drive, _gauth
    if _drive is None:
        _gauth = GoogleAuth()
        # Try to load saved client credentials
        _gauth.LoadCredentialsFile("credentials")
        if _gauth.credentials is None:
            # Authenticate if they're not there
            _gauth.LocalWebserverAuth()
        elif _gauth.access_token_expired:
            # Refresh them if expired
            _gauth.Refresh()
        else:
            # Initialize the saved creds
            _gauth.Authorize()
        # Save the current credentials to a file
        _gauth.SaveCredentialsFile("credentials")
        _drive = GoogleDrive(_gauth)
    return _drive


root_name = "自動化"
sites = [
    "なんJ PRIDE",
    "なんJ（まとめては）いかんのか？",
    "なんじぇいスタジアム＠なんJまとめ",
    "MLB NEWS@まとめ",
    "日刊やきう速報",
]


def create_driver_directory(directory_name: str, parent_id="root"):
    """Create a directory in Google Drive."""
    file_metadata = {
        "title": directory_name,
        "mimeType": "application/vnd.google-apps.folder",
    }
    if parent_id != "root":
        file_metadata["parents"] = [{"id": parent_id}]
    try:
        drive = _get_drive()
        folder = drive.CreateFile(file_metadata)
        folder.Upload()
        return folder["id"]
    except Exception as e:
        print(f"Failed to create directory {directory_name}: {e}")
        raise


# Create local paths and Google Drive structure
if __name__ == "__main__":
    try:
        root_id = create_driver_directory(root_name)
        result = {"name": [], "id": []}
        for site in sites:
            Path(f"{root_name}/{site}").mkdir(parents=True, exist_ok=True)
            site_id = create_driver_directory(site, root_id)
            result["id"].append(site_id)
            result["name"].append(site)
        df = pandas.DataFrame(result)
        df.to_csv("drive_info.csv", mode="w", header=True, index=False, encoding="utf-8")
        print("Drive structure initialized successfully")
    except Exception as e:
        print(f"Error initializing drive structure: {e}")
