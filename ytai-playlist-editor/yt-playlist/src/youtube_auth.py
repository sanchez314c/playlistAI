#!/usr/bin/env python3
"""
Legacy YouTube Authentication Helper
Simple OAuth 2.0 authentication used by the original utility scripts.

Note: Newer code should use api/auth.py which handles paths properly.
Token and credentials are loaded from the current working directory.
"""

import os
import pickle

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube",
]


def authenticate():
    """
    Authenticate with YouTube API using OAuth 2.0.

    Looks for token.pickle and client_secret.json in the current working
    directory. Prefer api/auth.py for new code which uses project-relative
    paths and proper error handling.

    Returns:
        Authenticated YouTube API service client.

    Raises:
        FileNotFoundError: If client_secret.json is not found.
    """
    creds = None
    # Token file stores the user's access and refresh tokens
    if os.path.exists("token.pickle"):
        try:
            with open("token.pickle", "rb") as token:
                creds = pickle.load(token)  # nosec B301 — local user-owned file
        except (pickle.UnpicklingError, EOFError, AttributeError) as e:
            print(f"Warning: token.pickle is corrupt, re-authenticating: {e}")
            creds = None

    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None

        if not creds:
            if not os.path.exists("client_secret.json"):
                raise FileNotFoundError(
                    "client_secret.json not found in current directory. "
                    "Download it from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


if __name__ == "__main__":
    youtube = authenticate()
    print("Authentication successful! YouTube API client ready.")
