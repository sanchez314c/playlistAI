#!/usr/bin/env python3
"""
Intelligent YouTube Video Organizer
Analyzes ALL videos and automatically categorizes them using keyword matching
"""

import os
import re
from collections import defaultdict

from youtube_playlist_manager import get_youtube_client

# The source playlist ID to read videos from.
# Override via environment variable WATCH_LATER_PLAYLIST_ID.
_DEFAULT_WATCH_LATER_ID = "PLabL2B6KdncKf7J6B44lqyqIuXXiaJHyU"
WATCH_LATER_PLAYLIST_ID: str = os.environ.get("WATCH_LATER_PLAYLIST_ID", _DEFAULT_WATCH_LATER_ID)


def get_all_organized_playlists(youtube):
    """Get all organized playlists (created Aug 2nd and Sept 26th)"""
    playlists = {}
    request = youtube.playlists().list(part="snippet", mine=True, maxResults=50)

    while request:
        response = request.execute()
        for playlist in response.get("items", []):
            title = playlist["snippet"]["title"]
            created = playlist["snippet"]["publishedAt"]

            # Include organized playlists from Aug 2nd and Sept 26th
            if ("2025-08-02" in created or "2025-09-26" in created) and title not in [
                "Watch Later 2"
            ]:
                playlists[title] = {
                    "id": playlist["id"],
                    "title": title,
                    "keywords": generate_keywords_for_playlist(title),
                }

    return playlists


def generate_keywords_for_playlist(title):
    """Generate keywords for each playlist category"""
    keyword_map = {
        "AI & Technology": [
            "ai",
            "artificial intelligence",
            "machine learning",
            "neural",
            "deep learning",
            "algorithm",
            "robot",
            "automation",
            "tech",
            "coding",
            "programming",
            "software",
            "computer",
            "digital",
            "cyber",
            "data",
            "python",
            "javascript",
            "github",
        ],
        "AI & Machine Learning": [
            "ai",
            "artificial intelligence",
            "machine learning",
            "neural",
            "deep learning",
            "algorithm",
            "robot",
            "automation",
            "tech",
            "coding",
            "programming",
            "software",
        ],
        "Space & Astronomy": [
            "space",
            "astronomy",
            "planet",
            "galaxy",
            "universe",
            "nasa",
            "rocket",
            "mars",
            "moon",
            "solar",
            "cosmic",
            "telescope",
            "star",
            "orbit",
            "satellite",
            "spacex",
        ],
        "Consciousness Studies": [
            "consciousness",
            "mind",
            "brain",
            "cognitive",
            "psychology",
            "neuroscience",
            "awareness",
            "meditation",
            "mindfulness",
            "mental",
            "thought",
            "perception",
        ],
        "Consciousness & Spirituality": [
            "consciousness",
            "spiritual",
            "meditation",
            "mindfulness",
            "enlightenment",
            "awakening",
            "soul",
            "spirit",
            "divine",
            "sacred",
            "transcendence",
        ],
        "Quantum Physics": [
            "quantum",
            "physics",
            "particle",
            "wave",
            "energy",
            "field",
            "dimension",
            "relativity",
            "theory",
            "mechanics",
            "entanglement",
            "superposition",
        ],
        "Energy & Physics": [
            "energy",
            "physics",
            "quantum",
            "scalar",
            "frequency",
            "vibration",
            "field",
            "electromagnetic",
            "particle",
            "wave",
            "resonance",
            "force",
        ],
        "UFO/UAP Disclosure": [
            "ufo",
            "uap",
            "alien",
            "extraterrestrial",
            "disclosure",
            "sighting",
            "encounter",
            "abduction",
            "government",
            "classified",
            "phenomena",
            "craft",
        ],
        "Unexplained Phenomena": [
            "paranormal",
            "mysterious",
            "unexplained",
            "strange",
            "phenomenon",
            "ghost",
            "supernatural",
            "anomaly",
            "bizarre",
            "weird",
            "mystery",
        ],
        "Ancient Mysteries": [
            "ancient",
            "history",
            "civilization",
            "archaeological",
            "pyramid",
            "atlantis",
            "sumerian",
            "egypt",
            "maya",
            "artifact",
            "ruins",
            "lost",
        ],
        "History & Ancient Knowledge": [
            "history",
            "ancient",
            "civilization",
            "archaeological",
            "historical",
            "knowledge",
            "wisdom",
            "tradition",
            "culture",
            "heritage",
        ],
        "Health & Wellness": [
            "health",
            "wellness",
            "nutrition",
            "diet",
            "exercise",
            "fitness",
            "healing",
            "medicine",
            "therapy",
            "treatment",
            "cure",
            "remedy",
            "healthy",
        ],
        "Medical & Health Science": [
            "medical",
            "health",
            "medicine",
            "disease",
            "treatment",
            "therapy",
            "clinical",
            "doctor",
            "hospital",
            "research",
            "study",
            "science",
        ],
        "Music & Audio": [
            "music",
            "song",
            "audio",
            "sound",
            "musical",
            "instrument",
            "band",
            "artist",
            "album",
            "concert",
            "performance",
            "melody",
            "rhythm",
        ],
        "Video Production": [
            "video",
            "film",
            "production",
            "editing",
            "camera",
            "cinematography",
            "director",
            "movie",
            "documentary",
            "footage",
            "recording",
        ],
        "Video & Media Production": [
            "video",
            "media",
            "production",
            "editing",
            "camera",
            "film",
            "content",
            "creator",
            "youtube",
            "streaming",
            "broadcast",
        ],
        "Programming & Development": [
            "programming",
            "coding",
            "development",
            "software",
            "developer",
            "code",
            "python",
            "javascript",
            "react",
            "node",
            "api",
            "github",
        ],
        "Economics & Finance": [
            "economics",
            "finance",
            "financial",
            "money",
            "market",
            "investment",
            "economy",
            "trading",
            "stock",
            "business",
            "economic",
        ],
        "Politics & Geopolitics": [
            "politics",
            "political",
            "government",
            "election",
            "policy",
            "geopolitics",
            "international",
            "democracy",
            "law",
            "congress",
            "president",
        ],
        "Cryptocurrency Markets": [
            "crypto",
            "cryptocurrency",
            "bitcoin",
            "ethereum",
            "blockchain",
            "trading",
            "market",
            "coin",
            "defi",
            "nft",
            "wallet",
        ],
        "Automotive & Trucks": [
            "truck",
            "car",
            "automotive",
            "vehicle",
            "engine",
            "mechanic",
            "repair",
            "driving",
            "motor",
            "transportation",
            "diesel",
            "maintenance",
        ],
        "General Entertainment": [
            "entertainment",
            "funny",
            "comedy",
            "humor",
            "fun",
            "amusing",
            "laugh",
            "entertaining",
            "show",
            "performance",
        ],
    }

    return keyword_map.get(title, [])


def analyze_video_content(video_title, video_description=""):
    """Analyze video content and return keywords found"""
    content = f"{video_title} {video_description}".lower()

    # Remove special characters and split into words
    words = re.findall(r"\b\w+\b", content)

    return words


def categorize_video(video_title, video_description, organized_playlists):
    """Determine the best playlist for a video based on content analysis"""
    video_words = analyze_video_content(video_title, video_description)

    scores = {}

    for playlist_name, playlist_info in organized_playlists.items():
        score = 0
        keywords = playlist_info["keywords"]

        # Count keyword matches
        for keyword in keywords:
            if keyword in " ".join(video_words):
                score += 1

        # Bonus for exact title matches
        for keyword in keywords:
            if keyword in video_title.lower():
                score += 2

        if score > 0:
            scores[playlist_name] = score

    # Return the playlist with highest score
    if scores:
        best_playlist = max(scores.items(), key=lambda x: x[1])
        if best_playlist[1] >= 1:  # Minimum score threshold
            return best_playlist[0]

    return None


def get_all_watch_later_videos(youtube, playlist_id):
    """Get ALL videos from Watch Later 2"""
    videos = []
    request = youtube.playlistItems().list(part="id,snippet", playlistId=playlist_id, maxResults=50)

    while request:
        response = request.execute()
        for item in response.get("items", []):
            try:
                video_info = {
                    "item_id": item["id"],
                    "video_id": item["snippet"]["resourceId"]["videoId"],
                    "title": item["snippet"]["title"],
                    "description": item["snippet"].get("description", ""),
                    "channel": item["snippet"].get("videoOwnerChannelTitle", ""),
                }
                videos.append(video_info)
            except KeyError as e:
                print(f"⚠️ Skipping video due to missing data: {e}")
                continue

        request = youtube.playlistItems().list_next(request, response)

    return videos


def move_video_to_category(youtube, video, target_playlist_id, watch_later_id):
    """Move video from Watch Later 2 to target playlist"""
    try:
        # Add to target playlist
        youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": target_playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": video["video_id"]},
                }
            },
        ).execute()

        # Remove from Watch Later 2
        youtube.playlistItems().delete(id=video["item_id"]).execute()
        return True

    except Exception as e:
        print(f"❌ Error moving video {video['title'][:30]}...: {str(e)}")
        return False


def organize_all_videos():
    """Main function to organize ALL videos in Watch Later 2"""
    print("🤖 INTELLIGENT VIDEO ORGANIZER")
    print("=" * 60)

    # Get YouTube client
    youtube = get_youtube_client()

    # Get all organized playlists
    organized_playlists = get_all_organized_playlists(youtube)
    print(f"📁 Found {len(organized_playlists)} organized playlists")

    # Watch Later 2 playlist ID
    watch_later_2_id = WATCH_LATER_PLAYLIST_ID

    # Get ALL videos from Watch Later 2
    all_videos = get_all_watch_later_videos(youtube, watch_later_2_id)
    print(f"📊 Found {len(all_videos)} videos to organize")

    # Categorize and move videos
    categorization_results = defaultdict(list)
    uncategorized = []
    moved_count = 0

    print("\n🔍 Analyzing and categorizing videos...")
    print("-" * 60)

    for i, video in enumerate(all_videos):
        video_title = video["title"]
        video_description = video.get("description", "")

        print(f"\n{i + 1}/{len(all_videos)}: {video_title[:50]}...")

        # Determine best category
        best_category = categorize_video(video_title, video_description, organized_playlists)

        if best_category:
            target_playlist_id = organized_playlists[best_category]["id"]
            categorization_results[best_category].append(video)

            print(f"   → {best_category}")

            # Move the video
            if move_video_to_category(youtube, video, target_playlist_id, watch_later_2_id):
                moved_count += 1
                print("   ✅ Moved successfully")
            else:
                print("   ❌ Failed to move")
        else:
            uncategorized.append(video)
            print("   ⚠️ No suitable category found")

    # Summary
    print("\n" + "=" * 60)
    print("🎉 ORGANIZATION COMPLETE!")
    print("=" * 60)
    print(f"✅ Videos moved: {moved_count}")
    print(f"⚠️ Uncategorized: {len(uncategorized)}")
    print(f"📈 Success rate: {(moved_count / len(all_videos) * 100):.1f}%")

    print("\n📊 Videos moved by category:")
    for category, videos in categorization_results.items():
        moved_in_category = sum(1 for v in videos if v not in uncategorized)
        print(f"   • {category}: {moved_in_category} videos")

    if uncategorized:
        print(f"\n⚠️ {len(uncategorized)} uncategorized videos remain in Watch Later 2:")
        for video in uncategorized[:10]:  # Show first 10
            print(f"   • {video['title'][:60]}...")
        if len(uncategorized) > 10:
            print(f"   ... and {len(uncategorized) - 10} more")


if __name__ == "__main__":
    organize_all_videos()
