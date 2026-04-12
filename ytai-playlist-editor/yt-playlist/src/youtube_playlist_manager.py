#!/usr/bin/env python3
import json
import os
import pickle
from collections import Counter, defaultdict

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube",
]


def get_youtube_client():
    """
    Authenticate and return a YouTube API service client.

    Reads token.pickle and client_secret.json from the current working directory.
    Handles corrupt token files by falling back to a fresh OAuth flow.

    Returns:
        Authenticated YouTube API service client.
    """
    creds = None
    if os.path.exists("token.pickle"):
        try:
            with open("token.pickle", "rb") as token:
                creds = pickle.load(token)  # nosec B301 — local user-owned file
        except (pickle.UnpicklingError, EOFError, AttributeError) as e:
            print(f"Warning: token.pickle is corrupt, re-authenticating: {e}")
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed: {e}")
                creds = None

        if not creds:
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


def get_all_playlists(youtube):
    playlists = []
    request = youtube.playlists().list(part="snippet,contentDetails", mine=True, maxResults=50)

    while request:
        response = request.execute()
        playlists.extend(response.get("items", []))
        request = youtube.playlists().list_next(request, response)

    return playlists


def get_playlist_items(youtube, playlist_id):
    items = []
    request = youtube.playlistItems().list(
        part="snippet,contentDetails", playlistId=playlist_id, maxResults=50
    )

    while request:
        try:
            response = request.execute()
            items.extend(response.get("items", []))
            request = youtube.playlistItems().list_next(request, response)
        except Exception as e:
            print(f"Error fetching items for playlist {playlist_id}: {e}")
            break

    return items


def analyze_playlists(youtube):
    print("Fetching all playlists...")
    playlists = get_all_playlists(youtube)
    print(f"Found {len(playlists)} playlists")

    all_data = {
        "playlists": [],
        "stats": {
            "total_playlists": len(playlists),
            "total_videos": 0,
            "channels": Counter(),
            "years": Counter(),
            "categories": defaultdict(list),
        },
    }

    for i, playlist in enumerate(playlists):
        playlist_id = playlist["id"]
        playlist_title = playlist["snippet"]["title"]
        print(f"\nAnalyzing playlist {i + 1}/{len(playlists)}: {playlist_title}")

        items = get_playlist_items(youtube, playlist_id)

        playlist_data = {
            "id": playlist_id,
            "title": playlist_title,
            "description": playlist["snippet"].get("description", ""),
            "item_count": playlist["contentDetails"]["itemCount"],
            "actual_items": len(items),
            "created": playlist["snippet"]["publishedAt"],
            "items": [],
        }

        for item in items:
            try:
                snippet = item["snippet"]
                video_data = {
                    "video_id": snippet["resourceId"]["videoId"],
                    "title": snippet["title"],
                    "channel": snippet["channelTitle"],
                    "published": snippet.get("publishedAt", ""),
                    "position": item["snippet"]["position"],
                }
                playlist_data["items"].append(video_data)

                # Update stats
                all_data["stats"]["channels"][snippet["channelTitle"]] += 1
                if snippet.get("publishedAt"):
                    year = snippet["publishedAt"][:4]
                    all_data["stats"]["years"][year] += 1

            except Exception as e:
                print(f"Error processing item: {e}")

        all_data["playlists"].append(playlist_data)
        all_data["stats"]["total_videos"] += len(items)

    return all_data


def save_analysis(data):
    with open("playlist_analysis.json", "w") as f:
        json.dump(data, f, indent=2)
    print("\nAnalysis saved to playlist_analysis.json")


def print_summary(data):
    print("\n" + "=" * 50)
    print("PLAYLIST SUMMARY")
    print("=" * 50)
    print(f"Total Playlists: {data['stats']['total_playlists']}")
    print(f"Total Videos: {data['stats']['total_videos']}")

    print("\nTop 10 Channels:")
    for channel, count in data["stats"]["channels"].most_common(10):
        print(f"  {channel}: {count} videos")

    print("\nVideos by Year:")
    for year in sorted(data["stats"]["years"].keys()):
        print(f"  {year}: {data['stats']['years'][year]} videos")

    print("\nPlaylist Sizes:")
    sizes = [(p["title"], p["actual_items"]) for p in data["playlists"]]
    sizes.sort(key=lambda x: x[1], reverse=True)
    for title, count in sizes[:10]:
        print(f"  {title}: {count} videos")


if __name__ == "__main__":
    youtube = get_youtube_client()
    data = analyze_playlists(youtube)
    save_analysis(data)
    print_summary(data)
