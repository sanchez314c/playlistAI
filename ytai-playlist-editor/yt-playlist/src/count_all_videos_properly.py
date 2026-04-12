#!/usr/bin/env python3
"""
COUNT ALL VIDEOS FROM ALL PLAYLISTS PROPERLY
"""

from youtube_playlist_manager import get_youtube_client


def count_all_videos():
    """Count every video in every playlist and display results."""
    youtube = get_youtube_client()

    print("COUNTING EVERY SINGLE VIDEO IN EVERY PLAYLIST:")
    print("=" * 60)

    # Get ALL playlists
    playlists = []
    request = youtube.playlists().list(
        part="snippet,contentDetails", mine=True, maxResults=50
    )

    while request:
        response = request.execute()
        playlists.extend(response.get("items", []))
        request = youtube.playlists().list_next(request, response)

    print(f"Found {len(playlists)} playlists total\n")

    grand_total = 0
    playlist_details = []

    # Count ACTUAL videos in each playlist
    for playlist in playlists:
        title = playlist["snippet"]["title"]
        playlist_id = playlist["id"]
        reported_count = int(playlist["contentDetails"]["itemCount"])

        # Actually count the videos by fetching them
        actual_count = 0
        request = youtube.playlistItems().list(part="id", playlistId=playlist_id, maxResults=50)

        while request:
            response = request.execute()
            actual_count += len(response.get("items", []))
            request = youtube.playlistItems().list_next(request, response)

        grand_total += actual_count

        # Show playlists with videos
        if actual_count > 0:
            playlist_details.append((title, actual_count, reported_count))
            print(f"{title}: {actual_count} videos (API reported: {reported_count})")

    print("\n" + "=" * 60)
    print(f"GRAND TOTAL VIDEOS: {grand_total}")
    print("=" * 60)

    # Show largest playlists
    print("\nTOP 10 LARGEST PLAYLISTS:")
    playlist_details.sort(key=lambda x: x[1], reverse=True)
    for i, (title, actual, _reported) in enumerate(playlist_details[:10]):
        print(f"{i + 1}. {title}: {actual} videos")


if __name__ == "__main__":
    count_all_videos()
