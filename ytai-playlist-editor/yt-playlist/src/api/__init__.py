# YouTube Playlist Organizer - API Module
"""YouTube API client with authentication, error handling, and quota management."""

from .auth import authenticate, get_credentials_path, get_token_path
from .client import YouTubeClient

__all__ = ["YouTubeClient", "authenticate", "get_credentials_path", "get_token_path"]
