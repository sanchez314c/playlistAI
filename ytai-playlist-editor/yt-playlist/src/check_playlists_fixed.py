#!/usr/bin/env python3
"""
Check current YouTube playlists - Fixed version
"""

from datetime import datetime

from youtube_playlist_manager import get_youtube_client


def check_playlists():
    """Check and display all current YouTube playlists."""
    # Get YouTube client
    youtube = get_youtube_client()

    print("Checking current YouTube playlists...")
    print("=" * 80)

    # Get all playlists with status included
    playlists = []
    request = youtube.playlists().list(
        part="snippet,contentDetails,status", mine=True, maxResults=50
    )

    while request:
        response = request.execute()
        playlists.extend(response.get("items", []))
        request = youtube.playlists().list_next(request, response)

    print(f"\nTotal playlists found: {len(playlists)}")
    print("\nYour playlists:")
    print("-" * 80)

    # Sort by creation date (newest first)
    playlists.sort(key=lambda x: x["snippet"]["publishedAt"], reverse=True)

    for i, playlist in enumerate(playlists):
        title = playlist["snippet"]["title"]
        playlist_id = playlist["id"]
        created = playlist["snippet"]["publishedAt"]
        video_count = playlist["contentDetails"]["itemCount"]
        privacy = playlist.get("status", {}).get("privacyStatus", "Unknown")

        # Parse date
        created_date = datetime.fromisoformat(created.replace("Z", "+00:00"))
        date_str = created_date.strftime("%Y-%m-%d %H:%M")

        print(f"{i + 1}. {title}")
        print(f"   ID: {playlist_id}")
        print(f"   Videos: {video_count}")
        print(f"   Created: {date_str}")
        print(f"   Privacy: {privacy}")
        print()

    # Check for patterns in playlist names that might indicate organization issues
    disorganized_patterns = []
    for playlist in playlists:
        title = playlist["snippet"]["title"].lower()
        if any(pattern in title for pattern in ["untitled", "new playlist", "temp", "test"]):
            disorganized_patterns.append(playlist)

    if disorganized_patterns:
        print("=" * 80)
        print(f"PLAYLISTS THAT MIGHT NEED ORGANIZATION: {len(disorganized_patterns)}")
        print("=" * 80)
        for playlist in disorganized_patterns:
            p_title = playlist["snippet"]["title"]
            p_count = playlist["contentDetails"]["itemCount"]
            print(f"- {p_title} ({p_count} videos)")

    print("\n" + "=" * 80)
    print("SUMMARY:")
    print(f"Total playlists: {len(playlists)}")
    total_video_count = sum(int(p["contentDetails"]["itemCount"]) for p in playlists)
    print(f"Total videos across all playlists: {total_video_count}")
    print(f"Potentially disorganized playlists: {len(disorganized_patterns)}")


if __name__ == "__main__":
    check_playlists()
