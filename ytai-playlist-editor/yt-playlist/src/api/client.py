#!/usr/bin/env python3
"""
YouTube API Client
High-level interface for YouTube API operations with error handling,
rate limiting, and quota management.
"""

import json
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Generator, Optional, Set

from googleapiclient.errors import HttpError

sys.path.insert(0, str(Path(__file__).parent.parent))
from core.config import Config, get_project_paths
from core.logger import OperationLogger, QuotaTracker, get_logger

from api.auth import authenticate


@dataclass
class Video:
    """Represents a YouTube video."""

    video_id: str
    title: str
    description: str = ""
    channel: str = ""
    channel_id: str = ""
    playlist_item_id: str = ""  # ID for playlist operations
    source_playlist_id: str = ""
    source_playlist_title: str = ""
    published_at: str = ""
    thumbnail_url: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "video_id": self.video_id,
            "title": self.title,
            "description": self.description,
            "channel": self.channel,
            "channel_id": self.channel_id,
            "playlist_item_id": self.playlist_item_id,
            "source_playlist_id": self.source_playlist_id,
            "source_playlist_title": self.source_playlist_title,
            "published_at": self.published_at,
            "thumbnail_url": self.thumbnail_url,
        }


@dataclass
class Playlist:
    """Represents a YouTube playlist."""

    playlist_id: str
    title: str
    description: str = ""
    video_count: int = 0
    privacy_status: str = "private"
    created_at: str = ""
    thumbnail_url: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "playlist_id": self.playlist_id,
            "title": self.title,
            "description": self.description,
            "video_count": self.video_count,
            "privacy_status": self.privacy_status,
            "created_at": self.created_at,
            "thumbnail_url": self.thumbnail_url,
        }


class YouTubeClient:
    """
    High-level YouTube API client with error handling and rate limiting.
    """

    # Special playlist IDs
    WATCH_LATER_ID = "WL"  # YouTube's special Watch Later playlist
    LIKED_VIDEOS_ID = "LL"  # Liked videos playlist

    def __init__(
        self, config: Optional[Config] = None, api_delay: float = 1.0, max_retries: int = 3
    ):
        self.config = config or Config.load()
        self.api_delay = api_delay
        self.max_retries = max_retries

        self.logger = get_logger("youtube_client")
        self.quota = QuotaTracker()

        self._youtube = None
        self._playlists_cache: Dict[str, Playlist] = {}
        self._videos_in_playlists: Dict[str, Set[str]] = {}  # playlist_id -> set of video_ids

    @property
    def youtube(self):
        """Lazy-load YouTube API client."""
        if self._youtube is None:
            self._youtube = authenticate()
        return self._youtube

    def _api_call(self, operation: str, request, quota_cost: str = "list"):
        """
        Execute API call with error handling, retries, and rate limiting.
        """
        last_error: Exception = RuntimeError(
            f"API call '{operation}' failed after {self.max_retries} retries"
        )

        for attempt in range(self.max_retries):
            try:
                # Check quota
                if not self.quota.can_perform(quota_cost):
                    raise Exception(f"Quota limit reached ({self.quota.usage_percent:.1f}% used)")

                # Execute request
                response = request.execute()

                # Record quota usage
                self.quota.record(quota_cost)

                # Rate limiting
                time.sleep(self.api_delay)

                return response

            except HttpError as e:
                last_error = e
                error_reason = e.resp.status

                if error_reason == 403:
                    # Quota exceeded or forbidden
                    self.logger.error(f"API forbidden (403): {e}")
                    if "quotaExceeded" in str(e):
                        raise Exception("YouTube API quota exceeded. Try again tomorrow.") from e
                    raise

                elif error_reason == 404:
                    # Resource not found
                    self.logger.warning(f"Resource not found (404): {e}")
                    return None

                elif error_reason in [500, 503]:
                    # Server error - retry
                    self.logger.warning(
                        f"Server error ({error_reason}), retry {attempt + 1}/{self.max_retries}"
                    )
                    time.sleep(2**attempt)  # Exponential backoff
                    continue

                else:
                    raise

            except Exception as e:
                last_error = e
                self.logger.error(f"API error: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2**attempt)
                    continue
                raise

        raise last_error

    def get_all_playlists(self, force_refresh: bool = False) -> Dict[str, Playlist]:
        """
        Get all playlists for the authenticated user.

        Returns:
            Dictionary of playlist_id -> Playlist
        """
        if self._playlists_cache and not force_refresh:
            return self._playlists_cache

        with OperationLogger(self.logger, "Fetching all playlists") as op:
            playlists = {}

            request = self.youtube.playlists().list(
                part="snippet,contentDetails,status", mine=True, maxResults=50
            )

            while request:
                response = self._api_call("get_playlists", request)
                if not response:
                    break

                for item in response.get("items", []):
                    playlist = Playlist(
                        playlist_id=item["id"],
                        title=item["snippet"]["title"],
                        description=item["snippet"].get("description", ""),
                        video_count=int(item["contentDetails"]["itemCount"]),
                        privacy_status=item["status"]["privacyStatus"],
                        created_at=item["snippet"]["publishedAt"],
                        thumbnail_url=item["snippet"]
                        .get("thumbnails", {})
                        .get("default", {})
                        .get("url", ""),
                    )
                    playlists[playlist.playlist_id] = playlist

                request = self.youtube.playlists().list_next(request, response)

            self._playlists_cache = playlists
            op.add_detail("count", len(playlists))

        return playlists

    def get_playlist_by_name(self, name: str) -> Optional[Playlist]:
        """Find a playlist by name (case-insensitive partial match)."""
        playlists = self.get_all_playlists()
        name_lower = name.lower()

        for playlist in playlists.values():
            if name_lower in playlist.title.lower():
                return playlist

        return None

    def get_playlist_videos(
        self, playlist_id: str, playlist_title: str = "", max_results: Optional[int] = None
    ) -> Generator[Video, None, None]:
        """
        Get all videos from a playlist (generator for memory efficiency).

        Args:
            playlist_id: Playlist ID (or "WL" for Watch Later)
            playlist_title: Optional title for logging
            max_results: Maximum number of results (None = all)

        Yields:
            Video objects
        """
        count = 0

        request = self.youtube.playlistItems().list(
            part="snippet,contentDetails", playlistId=playlist_id, maxResults=50
        )

        while request:
            try:
                response = self._api_call("get_playlist_videos", request)
                if not response:
                    break

                for item in response.get("items", []):
                    try:
                        snippet = item["snippet"]
                        video = Video(
                            video_id=snippet["resourceId"]["videoId"],
                            title=snippet.get("title", "Unknown"),
                            description=snippet.get("description", ""),
                            channel=snippet.get("videoOwnerChannelTitle", ""),
                            channel_id=snippet.get("videoOwnerChannelId", ""),
                            playlist_item_id=item["id"],
                            source_playlist_id=playlist_id,
                            source_playlist_title=playlist_title,
                            published_at=snippet.get("publishedAt", ""),
                            thumbnail_url=snippet.get("thumbnails", {})
                            .get("default", {})
                            .get("url", ""),
                        )

                        yield video
                        count += 1

                        if max_results and count >= max_results:
                            return

                    except KeyError as e:
                        self.logger.warning(f"Skipping malformed video item: {e}")
                        continue

                request = self.youtube.playlistItems().list_next(request, response)

            except Exception as e:
                self.logger.error(f"Error fetching playlist items: {e}")
                break

        self.logger.debug(f"Retrieved {count} videos from playlist {playlist_id}")

    def get_watch_later_videos(
        self, max_results: Optional[int] = None
    ) -> Generator[Video, None, None]:
        """
        Get videos from the special Watch Later playlist.

        Note: YouTube's WL playlist may have access restrictions.
        Falls back to user-created "watch later" playlists if WL fails.
        """
        # First try the special WL playlist
        try:
            self.logger.info("Attempting to access Watch Later (WL) playlist...")

            # Test if WL is accessible
            request = self.youtube.playlistItems().list(
                part="snippet", playlistId=self.WATCH_LATER_ID, maxResults=1
            )
            response = self._api_call("test_watch_later", request)

            if response and response.get("items"):
                self.logger.info("✅ Watch Later (WL) playlist accessible")
                yield from self.get_playlist_videos(self.WATCH_LATER_ID, "Watch Later", max_results)
                return

        except Exception as e:
            self.logger.warning(f"Cannot access WL playlist: {e}")

        # Fallback: Find user-created "watch later" playlists
        self.logger.info("Searching for user-created Watch Later playlists...")
        playlists = self.get_all_playlists()

        for playlist in playlists.values():
            if "watch later" in playlist.title.lower() and playlist.video_count > 0:
                self.logger.info(f"Found: {playlist.title} ({playlist.video_count} videos)")
                yield from self.get_playlist_videos(
                    playlist.playlist_id, playlist.title, max_results
                )
                return

        self.logger.warning("No Watch Later playlist found")

    def get_videos_in_playlist(self, playlist_id: str) -> Set[str]:
        """
        Get set of video IDs in a playlist (for duplicate detection).
        Uses caching to avoid repeated API calls.
        """
        if playlist_id in self._videos_in_playlists:
            return self._videos_in_playlists[playlist_id]

        video_ids = set()
        for video in self.get_playlist_videos(playlist_id):
            video_ids.add(video.video_id)

        self._videos_in_playlists[playlist_id] = video_ids
        return video_ids

    def create_playlist(
        self, title: str, description: str = "", privacy_status: str = "private"
    ) -> Optional[Playlist]:
        """
        Create a new playlist.

        Returns:
            Created Playlist object or None if failed
        """
        with OperationLogger(self.logger, f"Creating playlist: {title}") as op:
            try:
                request = self.youtube.playlists().insert(
                    part="snippet,status",
                    body={
                        "snippet": {
                            "title": title,
                            "description": description or f"Auto-organized playlist for {title}",
                        },
                        "status": {"privacyStatus": privacy_status},
                    },
                )

                response = self._api_call("create_playlist", request, "insert")

                playlist = Playlist(
                    playlist_id=response["id"],
                    title=title,
                    description=description,
                    video_count=0,
                    privacy_status=privacy_status,
                    created_at=datetime.now().isoformat(),
                )

                # Update cache
                self._playlists_cache[playlist.playlist_id] = playlist
                self._videos_in_playlists[playlist.playlist_id] = set()

                op.add_detail("playlist_id", playlist.playlist_id)
                return playlist

            except Exception as e:
                self.logger.error(f"Failed to create playlist '{title}': {e}")
                return None

    def add_video_to_playlist(
        self, video_id: str, playlist_id: str, check_duplicate: bool = True
    ) -> bool:
        """
        Add a video to a playlist.

        Args:
            video_id: Video ID to add
            playlist_id: Target playlist ID
            check_duplicate: Check if video already in playlist

        Returns:
            True if added successfully
        """
        # Check for duplicates
        if check_duplicate:
            existing_videos = self.get_videos_in_playlist(playlist_id)
            if video_id in existing_videos:
                self.logger.debug(f"Video {video_id} already in playlist {playlist_id}")
                return True  # Already there, consider it success

        try:
            request = self.youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id},
                    }
                },
            )

            self._api_call("add_video", request, "insert")

            # Update cache
            if playlist_id in self._videos_in_playlists:
                self._videos_in_playlists[playlist_id].add(video_id)

            return True

        except Exception as e:
            self.logger.error(f"Failed to add video {video_id} to playlist: {e}")
            return False

    def remove_video_from_playlist(self, playlist_item_id: str) -> bool:
        """
        Remove a video from a playlist.

        Args:
            playlist_item_id: The playlist item ID (not video ID!)

        Returns:
            True if removed successfully
        """
        try:
            request = self.youtube.playlistItems().delete(id=playlist_item_id)
            self._api_call("remove_video", request, "delete")
            return True

        except Exception as e:
            self.logger.error(f"Failed to remove video {playlist_item_id}: {e}")
            return False

    def create_backup(self, filename: Optional[str] = None) -> Path:
        """
        Create a complete backup of all playlists.

        Returns:
            Path to backup file
        """
        with OperationLogger(self.logger, "Creating complete backup") as op:
            paths = get_project_paths()

            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"COMPLETE_BACKUP_{timestamp}.json"

            backup_path = paths["backups"] / filename

            backup_data = {"timestamp": datetime.now().isoformat(), "playlists": []}

            playlists = self.get_all_playlists(force_refresh=True)

            for playlist in playlists.values():
                playlist_data = playlist.to_dict()
                playlist_data["videos"] = []

                for video in self.get_playlist_videos(playlist.playlist_id, playlist.title):
                    playlist_data["videos"].append(video.to_dict())

                backup_data["playlists"].append(playlist_data)

            tmp_path = backup_path.with_suffix(".tmp")
            try:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(backup_data, f, indent=2, ensure_ascii=False)
                tmp_path.replace(backup_path)
            except OSError:
                if tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)
                raise

            total_videos = sum(len(p.get("videos", [])) for p in backup_data["playlists"])
            op.add_detail("playlists", len(backup_data["playlists"]))
            op.add_detail("videos", total_videos)
            op.add_detail("file", str(backup_path))

            return backup_path

    def get_quota_status(self) -> dict:
        """Get current quota usage status."""
        return self.quota.get_summary()


if __name__ == "__main__":
    # Test client
    client = YouTubeClient()

    print("Testing YouTube Client...")
    print("\n1. Getting all playlists:")
    playlists = client.get_all_playlists()
    for playlist in list(playlists.values())[:5]:
        print(f"   - {playlist.title}: {playlist.video_count} videos")
    print(f"   ... and {len(playlists) - 5} more" if len(playlists) > 5 else "")

    print("\n2. Testing Watch Later access:")
    wl_count = 0
    for video in client.get_watch_later_videos(max_results=3):
        print(f"   - {video.title[:50]}...")
        wl_count += 1
    print(f"   Found at least {wl_count} videos in Watch Later")

    print("\n3. Quota status:")
    status = client.get_quota_status()
    print(f"   Used: {status['used']} / {status['daily_limit']} ({status['percent_used']}%)")
