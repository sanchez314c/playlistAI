#!/usr/bin/env python3
"""
Auto reorganize YouTube playlists - non-interactive version
"""

import json
import os
from pathlib import Path

from youtube_playlist_manager import get_youtube_client

# The source playlist ID to read videos from.
# Override via environment variable WATCH_LATER_PLAYLIST_ID.
_DEFAULT_WATCH_LATER_ID = "PLabL2B6KdncKf7J6B44lqyqIuXXiaJHyU"
WATCH_LATER_PLAYLIST_ID: str = os.environ.get("WATCH_LATER_PLAYLIST_ID", _DEFAULT_WATCH_LATER_ID)


def load_reorganization_plan():
    """Load the existing reorganization plan.

    Looks in project data/ directory first, then current working directory
    for backwards compatibility.
    """
    _data_dir = Path(__file__).parent.parent / "data"
    candidate = _data_dir / "reorganization_plan.json"
    if not candidate.exists():
        candidate = Path("reorganization_plan.json")

    try:
        with open(candidate, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ No reorganization plan found!")
        return None


def get_or_create_playlist(youtube, title, description=""):
    """Get existing playlist or create new one"""
    # First check if playlist already exists
    playlists = []
    request = youtube.playlists().list(part="snippet", mine=True, maxResults=50)

    while request:
        response = request.execute()
        playlists.extend(response.get("items", []))
        request = youtube.playlists().list_next(request, response)

    # Look for existing playlist
    for playlist in playlists:
        if playlist["snippet"]["title"] == title:
            print(f"✅ Found existing playlist: {title}")
            return playlist["id"]

    # Create new playlist if not found
    print(f"🔨 Creating new playlist: {title}")
    request = youtube.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title, "description": description},
            "status": {"privacyStatus": "private"},
        },
    )
    response = request.execute()
    return response["id"]


def move_video_to_playlist(youtube, video_id, source_playlist_id, target_playlist_id):
    """Move a video from one playlist to another"""
    try:
        # Add to target playlist
        youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": target_playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": video_id},
                }
            },
        ).execute()

        # Find and remove from source playlist
        # Get playlist items from source
        request = youtube.playlistItems().list(
            part="id,snippet", playlistId=source_playlist_id, maxResults=50
        )

        while request:
            response = request.execute()
            for item in response.get("items", []):
                if item["snippet"]["resourceId"]["videoId"] == video_id:
                    # Remove from source playlist
                    youtube.playlistItems().delete(id=item["id"]).execute()
                    return True
            request = youtube.playlistItems().list_next(request, response)

        return True

    except Exception as e:
        print(f"❌ Error moving video {video_id}: {str(e)}")
        return False


def execute_reorganization():
    """Execute the reorganization plan automatically"""
    print("🚀 Starting automatic YouTube playlist reorganization...")
    print("=" * 70)

    # Load reorganization plan
    plan = load_reorganization_plan()
    if not plan:
        return

    # Get YouTube client
    youtube = get_youtube_client()

    # Get Watch Later 2 playlist ID
    watch_later_2_id = WATCH_LATER_PLAYLIST_ID

    total_moved = 0
    total_errors = 0

    # Process each new playlist in the plan
    for new_playlist in plan.get("new_playlists", []):
        title = new_playlist["title"]
        description = new_playlist.get("description", f"Collection of videos about {title.lower()}")
        videos = new_playlist.get("videos", [])

        print(f"\n📁 Processing playlist: {title} ({len(videos)} videos)")

        # Get or create the playlist
        playlist_id = get_or_create_playlist(youtube, title, description)

        # Move videos to this playlist
        moved_count = 0
        for video in videos:
            video_id = video["video_id"]
            video_title = video["title"]

            print(f"   Moving: {video_title[:50]}...")

            if move_video_to_playlist(youtube, video_id, watch_later_2_id, playlist_id):
                moved_count += 1
                total_moved += 1
                print("   ✅ Moved successfully")
            else:
                total_errors += 1
                print("   ❌ Failed to move")

        print(f"   📊 Moved {moved_count}/{len(videos)} videos to '{title}'")

    print("\n" + "=" * 70)
    print("🎉 REORGANIZATION COMPLETE!")
    print(f"✅ Total videos moved: {total_moved}")
    print(f"❌ Total errors: {total_errors}")
    total_ops = total_moved + total_errors
    success_pct = (total_moved / total_ops * 100) if total_ops > 0 else 0.0
    print(f"📈 Success rate: {success_pct:.1f}%")


if __name__ == "__main__":
    execute_reorganization()
