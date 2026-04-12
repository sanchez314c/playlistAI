#!/usr/bin/env python3
"""
Consolidate YouTube playlists into 10-20 main categories
Merge similar playlists and eliminate redundancy
"""

import time

from youtube_playlist_manager import get_youtube_client


def get_consolidation_plan():
    """Define how to consolidate playlists into main categories"""
    return {
        "AI & Technology": [
            "AI & Technology",
            "AI & Machine Learning",
            "Programming & Development",
            "General Tech Reviews",
            "Blockchain & Crypto Tech",
            "Cybersecurity & Privacy",
            "TECH",
            "AI, ROBOTS, SPACE & TECH",
        ],
        "Science & Space": [
            "Space & Astronomy",
            "Quantum Physics",
            "General Science",
            "Mathematics & Theory",
            "Experimental Science",
            "Telescopes & Equipment",
            "TELESCOPES",
        ],
        "Health & Wellness": [
            "Health & Wellness",
            "Medical & Health Science",
            "Mental Health",
            "Nutrition & Diet",
            "Fitness & Exercise",
            "Alternative Healing",
            "Energy Medicine",
            "Frequency Healing",
            "EES Technology",
            "Scalar Energy & Biogeometry",
            "HEALTH &V MEDITATION",
        ],
        "Consciousness & Spirituality": [
            "Consciousness & Spirituality",
            "Consciousness Studies",
            "Philosophy & Mind",
            "Spiritual Practices",
            "Meditation & Mindfulness",
            "Psychedelics Research",
            "CONCIOUSNESS",
        ],
        "Mysteries & Phenomena": [
            "Unexplained Phenomena",
            "Ancient Mysteries",
            "UFO/UAP Disclosure",
            "General Mysteries",
            "Conspiracy Analysis",
            "Paranormal Phenomena",
            "PHENOMENA",
            "FORGOTTEN KNOWLEDGE",
        ],
        "Business & Finance": [
            "Business & Entrepreneurship",
            "Economics & Finance",
            "Cryptocurrency Markets",
            "Politics & Geopolitics",
            "Social Issues",
            "ECONOMICS, POLITICS & FINANCE",
        ],
        "Entertainment & Media": [
            "General Entertainment",
            "Comedy & Humor",
            "Gaming",
            "Movies & Shows",
            "Music & Audio",
            "MUSIC",
        ],
        "Education & Content": [
            "Video Production",
            "Video & Media Production",
            "Content Creation Tips",
            "YouTube Strategy",
            "Podcasts & Interviews",
            "Documentary",
            "VIDEO TIPS",
        ],
        "Personal & Lifestyle": [
            "Personal Development",
            "Travel & Adventure",
            "Nature & Environment",
            "General Interests",
            "Automotive & Trucks",
            "TRUCK STUFF",
        ],
        "Special Collections": [
            "Favorites & Best Of",
            "To Share",
            "Watch Later Priority",
            "LOOP CONTENT (No Audio Background)",
            "LOOP CONTENT (0-15m)",
            "PocketTube - PlayList",
        ],
    }


def get_all_my_playlists(youtube):
    """Get all user's playlists"""
    playlists = {}
    request = youtube.playlists().list(part="snippet,contentDetails", mine=True, maxResults=50)

    while request:
        response = request.execute()
        for playlist in response.get("items", []):
            title = playlist["snippet"]["title"]
            playlists[title] = {
                "id": playlist["id"],
                "title": title,
                "video_count": int(playlist["contentDetails"]["itemCount"]),
                "created": playlist["snippet"]["publishedAt"],
            }
        request = youtube.playlists().list_next(request, response)

    return playlists


def create_main_category_playlist(youtube, category_name):
    """Create a main category playlist"""
    print(f"🔨 Creating main category: {category_name}")

    request = youtube.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": category_name,
                "description": f"Consolidated category for {category_name.lower()} content",
            },
            "status": {"privacyStatus": "private"},
        },
    )
    response = request.execute()
    return response["id"]


def move_all_videos_between_playlists(
    youtube, source_playlist_id, target_playlist_id, source_title
):
    """Move all videos from source playlist to target playlist"""
    moved_count = 0

    # Get all videos from source playlist
    request = youtube.playlistItems().list(
        part="id,snippet", playlistId=source_playlist_id, maxResults=50
    )

    while request:
        response = request.execute()
        items = response.get("items", [])

        for item in items:
            try:
                video_id = item["snippet"]["resourceId"]["videoId"]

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

                # Remove from source playlist
                youtube.playlistItems().delete(id=item["id"]).execute()
                moved_count += 1

                # Small delay to avoid rate limits
                time.sleep(0.5)

            except Exception as e:
                print(f"   ❌ Error moving video: {e}")
                continue

        request = youtube.playlistItems().list_next(request, response)

    return moved_count


def delete_empty_playlist(youtube, playlist_id, title):
    """Delete an empty playlist"""
    try:
        youtube.playlists().delete(id=playlist_id).execute()
        print(f"   🗑️ Deleted empty playlist: {title}")
        return True
    except Exception as e:
        print(f"   ❌ Error deleting {title}: {e}")
        return False


def consolidate_playlists():
    """Main consolidation function"""
    print("🏗️ YOUTUBE PLAYLIST CONSOLIDATION")
    print("=" * 50)

    youtube = get_youtube_client()
    consolidation_plan = get_consolidation_plan()
    all_playlists = get_all_my_playlists(youtube)

    print(f"📊 Found {len(all_playlists)} total playlists")
    print(f"🎯 Consolidating into {len(consolidation_plan)} main categories")

    # Create main category playlists
    main_categories = {}
    for category_name in consolidation_plan:
        if category_name not in all_playlists:
            playlist_id = create_main_category_playlist(youtube, category_name)
            main_categories[category_name] = playlist_id
        else:
            main_categories[category_name] = all_playlists[category_name]["id"]
            print(f"✅ Using existing: {category_name}")

    # Consolidate playlists
    total_moved = 0
    total_deleted = 0

    for main_category, sub_playlists in consolidation_plan.items():
        print(f"\n📁 Consolidating: {main_category}")
        target_playlist_id = main_categories[main_category]

        for sub_playlist_name in sub_playlists:
            if sub_playlist_name in all_playlists and sub_playlist_name != main_category:
                source_info = all_playlists[sub_playlist_name]
                video_count = source_info["video_count"]

                if video_count > 0:
                    print(f"   🔄 Moving {video_count} videos from: {sub_playlist_name}")
                    moved = move_all_videos_between_playlists(
                        youtube, source_info["id"], target_playlist_id, sub_playlist_name
                    )
                    total_moved += moved
                    print(f"   ✅ Moved {moved} videos")

                # Delete the now-empty source playlist
                if delete_empty_playlist(youtube, source_info["id"], sub_playlist_name):
                    total_deleted += 1

    print("\n" + "=" * 50)
    print("🎉 CONSOLIDATION COMPLETE!")
    print(f"✅ Videos moved: {total_moved}")
    print(f"🗑️ Playlists deleted: {total_deleted}")
    print(f"📁 Main categories: {len(main_categories)}")

    # Show final playlist count
    final_playlists = get_all_my_playlists(youtube)
    print(f"📊 Final playlist count: {len(final_playlists)}")

    print("\n📋 Main categories created:")
    for category in main_categories:
        print(f"   • {category}")


if __name__ == "__main__":
    consolidate_playlists()
