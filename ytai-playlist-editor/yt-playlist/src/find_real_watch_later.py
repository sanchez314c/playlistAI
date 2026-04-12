#!/usr/bin/env python3
"""
Find the REAL Watch Later playlist with thousands of videos
"""

from youtube_playlist_manager import get_youtube_client


def find_watch_later():
    """Search all playlists and attempt to access the special WL playlist."""
    youtube = get_youtube_client()

    # Get ALL playlists including system playlists
    request = youtube.playlists().list(
        part="snippet,contentDetails", mine=True, maxResults=50
    )

    print("SEARCHING FOR ALL PLAYLISTS INCLUDING WATCH LATER:")
    print("=" * 60)

    total_videos = 0

    while request:
        response = request.execute()

        for playlist in response.get("items", []):
            title = playlist["snippet"]["title"]
            playlist_id = playlist["id"]
            video_count = int(playlist["contentDetails"]["itemCount"])

            total_videos += video_count

            # Show ALL playlists especially Watch Later ones
            if video_count > 100 or "watch" in title.lower() or "later" in title.lower():
                print(f"{title}")
                print(f"  ID: {playlist_id}")
                print(f"  Videos: {video_count}")
                print()

        request = youtube.playlists().list_next(request, response)

    # Try to get the SPECIAL Watch Later playlist (WL)
    print("\nTRYING SPECIAL WATCH LATER PLAYLIST ID 'WL':")
    try:
        request = youtube.playlistItems().list(
            part="contentDetails", playlistId="WL", maxResults=1
        )
        response = request.execute()
        total_items = response.get("pageInfo", {}).get("totalResults", 0)
        print(f"FOUND WATCH LATER (WL): {total_items} videos!")
    except Exception as e:
        print(f"Error accessing WL: {e}")

    print(f"\nTOTAL VIDEOS ACROSS ALL PLAYLISTS: {total_videos}")


if __name__ == "__main__":
    find_watch_later()
