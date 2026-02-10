#!/usr/bin/env python3
"""
YouTube API Authentication
Handles OAuth 2.0 authentication with proper path management.
"""

import pickle
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

sys.path.insert(0, str(Path(__file__).parent.parent))
from core.config import get_project_paths

# YouTube API Scopes
SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",  # Read playlists
    "https://www.googleapis.com/auth/youtube",  # Full access (create/modify)
]


def get_credentials_path() -> Path:
    """Get path to client_secret.json file."""
    paths = get_project_paths()
    return paths["config"] / "client_secret.json"


def get_token_path() -> Path:
    """Get path to token.pickle file."""
    paths = get_project_paths()
    return paths["config"] / "token.pickle"


def authenticate(force_reauth: bool = False):
    """
    Authenticate with YouTube API using OAuth 2.0.

    Args:
        force_reauth: Force re-authentication even if valid token exists

    Returns:
        Authenticated YouTube API client

    Raises:
        FileNotFoundError: If client_secret.json is not found
        Exception: If authentication fails
    """
    creds = None
    token_path = get_token_path()
    credentials_path = get_credentials_path()

    # Check for client_secret.json
    if not credentials_path.exists():
        raise FileNotFoundError(
            f"OAuth credentials not found at: {credentials_path}\n"
            "Please download client_secret.json from Google Cloud Console:\n"
            "1. Go to https://console.cloud.google.com/\n"
            "2. Create or select a project\n"
            "3. Enable YouTube Data API v3\n"
            "4. Create OAuth 2.0 credentials (Desktop App)\n"
            "5. Download and save as 'client_secret.json' in the config/ folder"
        )

    # Load existing token.
    # Security note: pickle.load() executes arbitrary Python bytecode. The token file
    # is stored in the project's config/ directory which is gitignored and should only
    # be writable by the authenticated user. Do not place this file in a world-writable
    # location, and never load a token.pickle from an untrusted source.
    if not force_reauth and token_path.exists():
        try:
            with open(token_path, "rb") as token:
                creds = pickle.load(token)  # nosec B301 — see note above
        except (pickle.UnpicklingError, EOFError, AttributeError, ImportError) as e:
            print(f"Warning: Token file is corrupt or unreadable, re-authenticating: {e}")
            creds = None
        except Exception as e:
            print(f"Warning: Could not load existing token: {e}")
            creds = None

    # Refresh or get new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None

        if not creds:
            # Run OAuth flow
            flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), SCOPES)
            creds = flow.run_local_server(
                port=0,
                prompt="consent",
                success_message="Authentication successful! You can close this window.",
            )

        # Save the credentials
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


def check_auth_status() -> dict:
    """
    Check current authentication status without modifying anything.

    Returns:
        Dictionary with auth status information
    """
    token_path = get_token_path()
    credentials_path = get_credentials_path()

    status = {
        "credentials_exist": credentials_path.exists(),
        "credentials_path": str(credentials_path),
        "token_exists": token_path.exists(),
        "token_path": str(token_path),
        "token_valid": False,
        "scopes": [],
    }

    if token_path.exists():
        try:
            with open(token_path, "rb") as token:
                creds = pickle.load(token)  # nosec B301 — see authenticate() note above
                status["token_valid"] = creds.valid
                status["scopes"] = creds.scopes if hasattr(creds, "scopes") else []
                if hasattr(creds, "expiry"):
                    status["token_expiry"] = str(creds.expiry)
        except (pickle.UnpicklingError, EOFError, AttributeError, ImportError) as e:
            status["token_error"] = f"Token file corrupt: {e}"
        except Exception as e:
            status["token_error"] = str(e)

    return status


if __name__ == "__main__":
    # Test authentication
    print("Checking authentication status...")
    status = check_auth_status()
    for key, value in status.items():
        print(f"  {key}: {value}")

    if status["credentials_exist"]:
        print("\nAttempting authentication...")
        try:
            youtube = authenticate()
            print("✅ Authentication successful!")

            # Quick test
            request = youtube.channels().list(part="snippet", mine=True)
            response = request.execute()
            if response.get("items"):
                channel = response["items"][0]["snippet"]["title"]
                print(f"✅ Connected to channel: {channel}")
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
    else:
        print("\n❌ Cannot authenticate: client_secret.json not found")
