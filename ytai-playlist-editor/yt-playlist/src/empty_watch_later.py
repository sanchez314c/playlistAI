#!/usr/bin/env python3
"""
Watch Later Complete Redistribution Tool
Fetches all Watch Later videos, categorizes them, and moves them to themed playlists.
"""

import json
import time
from pathlib import Path

from youtube_playlist_manager import get_youtube_client

# Output goes to project data/ directory, not CWD
_DATA_DIR = Path(__file__).parent.parent / "data"


def get_all_videos_from_playlist(youtube, playlist_id, playlist_title):
    """Get ALL videos from a playlist, handling large playlists"""
    print(f"\nFetching all videos from '{playlist_title}'...")
    all_items = []
    next_page_token = None
    page_count = 0

    while True:
        try:
            request = youtube.playlistItems().list(
                part="snippet,contentDetails",
                playlistId=playlist_id,
                maxResults=50,
                pageToken=next_page_token,
            )
            response = request.execute()

            items = response.get("items", [])
            all_items.extend(items)
            page_count += 1

            print(f"  Fetched page {page_count} ({len(items)} videos, total: {len(all_items)})")

            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break

            # Small delay to avoid rate limits
            time.sleep(0.5)

        except Exception as e:
            print(f"Error fetching playlist items: {e}")
            break

    print(f"✅ Total videos fetched: {len(all_items)}")
    return all_items


def categorize_all_videos(videos):
    """Categorize ALL videos into appropriate buckets"""

    # Comprehensive categorization system
    categories = {
        "AI & Technology": {
            "keywords": [
                "AI",
                "GPT",
                "Claude",
                "OpenAI",
                "machine learning",
                "neural",
                "algorithm",
                "programming",
                "code",
                "software",
                "tech",
                "computer",
                "data science",
                "python",
                "javascript",
                "API",
                "automation",
                "robot",
                "AGI",
                "LLM",
            ],
            "videos": [],
        },
        "Space & Astronomy": {
            "keywords": [
                "space",
                "NASA",
                "SpaceX",
                "planet",
                "star",
                "galaxy",
                "cosmos",
                "universe",
                "telescope",
                "astronomy",
                "astrophysics",
                "moon",
                "mars",
                "rocket",
                "satellite",
                "black hole",
                "nebula",
                "solar system",
            ],
            "videos": [],
        },
        "Science & Physics": {
            "keywords": [
                "quantum",
                "physics",
                "science",
                "experiment",
                "research",
                "study",
                "theory",
                "particle",
                "energy",
                "frequency",
                "wave",
                "atomic",
                "molecular",
                "chemistry",
                "biology",
                "mathematics",
                "equation",
            ],
            "videos": [],
        },
        "Health & Wellness": {
            "keywords": [
                "health",
                "medical",
                "medicine",
                "wellness",
                "meditation",
                "healing",
                "therapy",
                "nutrition",
                "fitness",
                "exercise",
                "mental health",
                "mindfulness",
                "yoga",
                "doctor",
                "treatment",
                "cure",
                "disease",
            ],
            "videos": [],
        },
        "Consciousness & Philosophy": {
            "keywords": [
                "consciousness",
                "philosophy",
                "mind",
                "awareness",
                "spiritual",
                "soul",
                "enlightenment",
                "awakening",
                "metaphysical",
                "existential",
                "reality",
                "perception",
                "thought",
                "being",
                "existence",
            ],
            "videos": [],
        },
        "Mystery & Unexplained": {
            "keywords": [
                "UFO",
                "UAP",
                "alien",
                "mystery",
                "unexplained",
                "paranormal",
                "phenomenon",
                "strange",
                "weird",
                "supernatural",
                "ghost",
                "cryptid",
                "conspiracy",
                "ancient aliens",
                "mysterious",
            ],
            "videos": [],
        },
        "History & Ancient Knowledge": {
            "keywords": [
                "history",
                "ancient",
                "civilization",
                "archaeology",
                "historical",
                "pyramid",
                "egypt",
                "rome",
                "greece",
                "artifact",
                "discovery",
                "past",
                "heritage",
                "culture",
                "tradition",
            ],
            "videos": [],
        },
        "Politics & Current Events": {
            "keywords": [
                "politics",
                "government",
                "election",
                "president",
                "congress",
                "law",
                "policy",
                "democracy",
                "news",
                "current events",
                "political",
                "senate",
                "court",
                "justice",
                "administration",
            ],
            "videos": [],
        },
        "Economics & Finance": {
            "keywords": [
                "economy",
                "finance",
                "money",
                "bitcoin",
                "crypto",
                "market",
                "stock",
                "investment",
                "trading",
                "business",
                "entrepreneur",
                "startup",
                "wealth",
                "financial",
                "banking",
            ],
            "videos": [],
        },
        "Education & Learning": {
            "keywords": [
                "learn",
                "tutorial",
                "how to",
                "guide",
                "course",
                "lesson",
                "teach",
                "education",
                "study",
                "tips",
                "tricks",
                "explained",
                "understanding",
                "masterclass",
                "workshop",
            ],
            "videos": [],
        },
        "Entertainment & Media": {
            "keywords": [
                "movie",
                "film",
                "music",
                "song",
                "game",
                "gaming",
                "entertainment",
                "comedy",
                "funny",
                "humor",
                "podcast",
                "interview",
                "show",
                "series",
                "documentary",
            ],
            "videos": [],
        },
        "Nature & Environment": {
            "keywords": [
                "nature",
                "environment",
                "climate",
                "earth",
                "ocean",
                "forest",
                "animal",
                "wildlife",
                "ecosystem",
                "conservation",
                "ecology",
                "green",
                "sustainable",
                "environmental",
            ],
            "videos": [],
        },
        "Technology Reviews & Gadgets": {
            "keywords": [
                "review",
                "unboxing",
                "gadget",
                "device",
                "smartphone",
                "laptop",
                "camera",
                "gear",
                "equipment",
                "comparison",
                "vs",
                "best",
                "top",
                "benchmark",
            ],
            "videos": [],
        },
        "Miscellaneous & General": {
            "keywords": [],  # Catch-all category
            "videos": [],
        },
    }

    print("\nCategorizing videos...")
    categorized_count = 0

    for i, item in enumerate(videos):
        try:
            snippet = item["snippet"]
            title = snippet.get("title", "")
            title_lower = title.lower()

            video_info = {
                "video_id": snippet["resourceId"]["videoId"],
                "title": title,
                "channel": snippet.get("channelTitle", "Unknown"),
                "playlist_item_id": item["id"],  # Important for deletion
            }

            # Try to categorize
            categorized = False
            for category, data in categories.items():
                if category == "Miscellaneous & General":
                    continue  # Skip catch-all for now

                for keyword in data["keywords"]:
                    if keyword.lower() in title_lower:
                        data["videos"].append(video_info)
                        categorized = True
                        categorized_count += 1
                        break

                if categorized:
                    break

            # If not categorized, put in Miscellaneous
            if not categorized:
                categories["Miscellaneous & General"]["videos"].append(video_info)

            # Progress update
            if (i + 1) % 100 == 0:
                print(f"  Processed {i + 1}/{len(videos)} videos...")

        except Exception as e:
            print(f"Error processing video: {e}")

    # Print categorization summary
    print("\n✅ Categorization complete!")
    print(f"   Categorized: {categorized_count}")
    print(f"   Miscellaneous: {len(categories['Miscellaneous & General']['videos'])}")
    print(f"   Total: {len(videos)}")

    return categories


def create_playlists_and_move_videos(youtube, categories, source_playlist_id):
    """Create new playlists and move ALL videos"""

    print("\n" + "=" * 70)
    print("CREATING PLAYLISTS AND MOVING VIDEOS")
    print("=" * 70)

    created_playlists = []
    total_moved = 0
    total_deleted = 0

    for category_name, data in categories.items():
        if not data["videos"]:
            continue

        print(f"\n📁 Processing: {category_name}")
        print(f"   Videos to move: {len(data['videos'])}")

        try:
            # Create the playlist
            request_body = {
                "snippet": {
                    "title": f"WL - {category_name}",  # WL prefix for Watch Later
                    "description": f"Videos from Watch Later - {category_name}",
                    "defaultLanguage": "en",
                },
                "status": {"privacyStatus": "private"},
            }

            response = (
                youtube.playlists().insert(part="snippet,status", body=request_body).execute()
            )

            playlist_id = response["id"]
            print(f"   ✅ Created playlist: {playlist_id}")
            created_playlists.append(
                {"name": category_name, "id": playlist_id, "video_count": len(data["videos"])}
            )

            # Add videos to new playlist
            added = 0
            for video in data["videos"]:
                try:
                    youtube.playlistItems().insert(
                        part="snippet",
                        body={
                            "snippet": {
                                "playlistId": playlist_id,
                                "resourceId": {
                                    "kind": "youtube#video",
                                    "videoId": video["video_id"],
                                },
                            }
                        },
                    ).execute()
                    added += 1

                    # Progress update
                    if added % 50 == 0:
                        print(f"   Added {added}/{len(data['videos'])} videos...")
                        time.sleep(1)  # Rate limiting

                except Exception as e:
                    print(f"   ⚠️ Error adding video '{video['title'][:50]}...': {e}")

            print(f"   ✅ Added {added} videos to new playlist")
            total_moved += added

            # Delete videos from Watch Later
            print(f"   Removing {len(data['videos'])} videos from Watch Later...")
            deleted = 0

            for video in data["videos"]:
                try:
                    youtube.playlistItems().delete(id=video["playlist_item_id"]).execute()
                    deleted += 1

                    # Progress update
                    if deleted % 50 == 0:
                        print(f"   Deleted {deleted}/{len(data['videos'])} from Watch Later...")
                        time.sleep(1)  # Rate limiting

                except Exception as e:
                    print(f"   ⚠️ Error deleting video: {e}")

            print(f"   ✅ Removed {deleted} videos from Watch Later")
            total_deleted += deleted

        except Exception as e:
            print(f"   ❌ Error processing category: {e}")

    return created_playlists, total_moved, total_deleted


def main():
    print("WATCH LATER COMPLETE REDISTRIBUTION TOOL")
    print("=" * 70)
    print("\nThis will:")
    print("1. Fetch ALL videos from your Watch Later playlist")
    print("2. Categorize them into themed playlists")
    print("3. Create new playlists for each category")
    print("4. Move ALL videos to their new homes")
    print("5. Empty your Watch Later playlist completely")

    confirm = input("\nThis is a major operation. Continue? (yes/no): ").lower()
    if confirm != "yes":
        print("Operation cancelled.")
        return

    youtube = get_youtube_client()

    # Find Watch Later playlist
    print("\nFinding Watch Later playlist...")
    request = youtube.playlists().list(part="snippet,contentDetails", mine=True, maxResults=50)

    watch_later_id = None
    watch_later_title = None

    while request:
        response = request.execute()
        for playlist in response.get("items", []):
            if "watch later" in playlist["snippet"]["title"].lower():
                watch_later_id = playlist["id"]
                watch_later_title = playlist["snippet"]["title"]
                print(f"✅ Found: {watch_later_title} (ID: {watch_later_id})")
                print(f"   Current video count: {playlist['contentDetails']['itemCount']}")
                break

        if watch_later_id:
            break

        request = youtube.playlists().list_next(request, response)

    if not watch_later_id:
        print("❌ Could not find Watch Later playlist")
        return

    # Get ALL videos
    all_videos = get_all_videos_from_playlist(youtube, watch_later_id, watch_later_title)

    if not all_videos:
        print("No videos found in Watch Later playlist")
        return

    # Categorize all videos
    categories = categorize_all_videos(all_videos)

    # Show categorization summary
    print("\n" + "=" * 70)
    print("CATEGORIZATION SUMMARY")
    print("=" * 70)
    for category, data in categories.items():
        if data["videos"]:
            print(f"{category}: {len(data['videos'])} videos")

    # Final confirmation
    print(f"\nReady to create {sum(1 for c in categories.values() if c['videos'])} playlists")
    print(f"and redistribute {len(all_videos)} videos")

    final_confirm = input("\nProceed with redistribution? (yes/no): ").lower()
    if final_confirm != "yes":
        print("Operation cancelled.")
        return

    # Execute the redistribution
    created, moved, deleted = create_playlists_and_move_videos(youtube, categories, watch_later_id)

    # Final summary
    print("\n" + "=" * 70)
    print("REDISTRIBUTION COMPLETE!")
    print("=" * 70)
    print(f"✅ Created {len(created)} new playlists")
    print(f"✅ Moved {moved} videos to new playlists")
    print(f"✅ Removed {deleted} videos from Watch Later")
    print("\nYour Watch Later playlist is now empty and ready for new videos!")

    # Save summary
    summary = {
        "original_video_count": len(all_videos),
        "playlists_created": created,
        "videos_moved": moved,
        "videos_deleted": deleted,
        "categories": {k: len(v["videos"]) for k, v in categories.items() if v["videos"]},
    }

    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    summary_path = _DATA_DIR / "watch_later_redistribution_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"\n📄 Summary saved to {summary_path}")


if __name__ == "__main__":
    main()
