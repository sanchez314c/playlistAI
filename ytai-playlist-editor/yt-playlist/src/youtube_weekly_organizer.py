#!/usr/bin/env python3
"""
YouTube Watch Later Weekly Organizer
Automatically categorizes and distributes Watch Later videos to appropriate playlists
Can be run via cron job weekly
"""

import json
import logging
import os
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# Import our existing functions
from youtube_playlist_manager import get_youtube_client

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("youtube_organizer.log"), logging.StreamHandler()],
)

# Playlist mapping - maps categories to playlist IDs (to be filled after creation)
PLAYLIST_MAPPING = {
    # This will be populated with actual playlist IDs after initial creation
    # Format: 'category_name': 'playlist_id'
}

# Category keywords for automatic sorting
CATEGORY_RULES = {
    "AI & Machine Learning": {
        "keywords": [
            "AI",
            "GPT",
            "Claude",
            "OpenAI",
            "machine learning",
            "neural",
            "LLM",
            "AGI",
            "artificial intelligence",
        ],
        "playlist_id": None,
    },
    "Programming & Development": {
        "keywords": [
            "programming",
            "coding",
            "developer",
            "software",
            "API",
            "javascript",
            "python",
            "github",
            "code",
        ],
        "playlist_id": None,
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
            "astronomy",
            "telescope",
        ],
        "playlist_id": None,
    },
    "UFO/UAP Disclosure": {
        "keywords": [
            "UFO",
            "UAP",
            "alien",
            "disclosure",
            "unidentified",
            "aerial",
            "extraterrestrial",
        ],
        "playlist_id": None,
    },
    "Quantum Physics": {
        "keywords": [
            "quantum",
            "physics",
            "particle",
            "wave",
            "relativity",
            "einstein",
            "theoretical",
        ],
        "playlist_id": None,
    },
    "Consciousness Studies": {
        "keywords": ["consciousness", "awareness", "mind", "cognitive", "perception", "sentient"],
        "playlist_id": None,
    },
    "Meditation & Mindfulness": {
        "keywords": ["meditation", "mindfulness", "zen", "buddhist", "relaxation", "calm"],
        "playlist_id": None,
    },
    "Alternative Healing": {
        "keywords": [
            "healing",
            "energy healing",
            "reiki",
            "chakra",
            "holistic",
            "alternative medicine",
        ],
        "playlist_id": None,
    },
    "Scalar Energy & Biogeometry": {
        "keywords": ["scalar", "biogeometry", "sacred geometry", "energy field", "torus"],
        "playlist_id": None,
    },
    "EES Technology": {
        "keywords": ["EES", "energy enhancement", "scalar wave", "Sandra Michael"],
        "playlist_id": None,
    },
    "Content Creation Tips": {
        "keywords": [
            "youtube tips",
            "content creation",
            "creator",
            "thumbnail",
            "algorithm",
            "views",
        ],
        "playlist_id": None,
    },
    "Automotive & Trucks": {
        "keywords": ["truck", "car", "vehicle", "automotive", "engine", "driving", "motor"],
        "playlist_id": None,
    },
    "Music & Audio": {
        "keywords": ["music", "song", "audio", "sound", "concert", "album", "artist"],
        "playlist_id": None,
    },
    "Quick Watch (Under 10min)": {
        "duration_max": 600,  # 10 minutes in seconds
        "playlist_id": None,
    },
    "Long Form (Over 1hr)": {
        "duration_min": 3600,  # 1 hour in seconds
        "playlist_id": None,
    },
    "LOOP CONTENT (No Audio Background)": {
        "keywords": [
            "loop",
            "ambient",
            "background",
            "visualization",
            "no audio",
            "silent",
            "visual",
        ],
        "playlist_id": None,
    },
}


def load_playlist_mapping():
    """Load saved playlist IDs from file"""
    if os.path.exists("playlist_mapping.json"):
        with open("playlist_mapping.json") as f:
            mapping = json.load(f)
            for category, playlist_id in mapping.items():
                if category in CATEGORY_RULES:
                    CATEGORY_RULES[category]["playlist_id"] = playlist_id
        logging.info(f"Loaded {len(mapping)} playlist mappings")
    else:
        logging.warning("No playlist mapping file found")


def save_playlist_mapping():
    """Save playlist IDs to file"""
    mapping = {}
    for category, data in CATEGORY_RULES.items():
        if data.get("playlist_id"):
            mapping[category] = data["playlist_id"]

    with open("playlist_mapping.json", "w") as f:
        json.dump(mapping, f, indent=2)
    logging.info(f"Saved {len(mapping)} playlist mappings")


def get_watch_later_playlist(youtube):
    """Find the Watch Later playlist"""
    playlists = []
    request = youtube.playlists().list(part="snippet,contentDetails", mine=True, maxResults=50)

    while request:
        response = request.execute()
        playlists.extend(response.get("items", []))
        request = youtube.playlists().list_next(request, response)

    # Look for Watch Later playlist (not Watch Later 2)
    for playlist in playlists:
        title = playlist["snippet"]["title"]
        # YouTube's default Watch Later playlist or any playlist with "watch later" in name
        if title == "Watch Later" or (title.lower() == "watch later" and "2" not in title):
            return playlist

    # If not found, look for the largest playlist that might be Watch Later
    logging.warning("Could not find 'Watch Later' playlist by name")
    return None


def get_playlist_videos(youtube, playlist_id):
    """Get all videos from a playlist"""
    videos = []
    request = youtube.playlistItems().list(
        part="snippet,contentDetails", playlistId=playlist_id, maxResults=50
    )

    while request:
        try:
            response = request.execute()
            videos.extend(response.get("items", []))
            request = youtube.playlistItems().list_next(request, response)
            time.sleep(0.2)  # Rate limiting
        except Exception as e:
            logging.error(f"Error fetching playlist items: {e}")
            break

    return videos


def categorize_video(video):
    """Determine which playlist(s) a video belongs to"""
    title = video["snippet"]["title"].lower()
    description = video["snippet"].get("description", "").lower()
    categories = []

    # Check each category's rules
    for category, rules in CATEGORY_RULES.items():
        # Skip if no playlist ID set
        if not rules.get("playlist_id"):
            continue

        # Check keywords
        if "keywords" in rules:
            for keyword in rules["keywords"]:
                if keyword.lower() in title or keyword.lower() in description:
                    categories.append(category)
                    break

        # Check duration rules (would need video duration from API)
        # This is a placeholder - actual implementation would need contentDetails

    # Default category if no match
    if not categories and CATEGORY_RULES.get("General Interests", {}).get("playlist_id"):
        categories.append("General Interests")

    return categories


def add_to_playlist(youtube, video_id, playlist_id):
    """Add a video to a playlist"""
    try:
        youtube.playlistItems().insert(
            part="snippet",
            body={
                "snippet": {
                    "playlistId": playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": video_id},
                }
            },
        ).execute()
        return True
    except Exception as e:
        logging.error(f"Error adding video to playlist: {e}")
        return False


def remove_from_playlist(youtube, playlist_item_id):
    """Remove a video from a playlist"""
    try:
        youtube.playlistItems().delete(id=playlist_item_id).execute()
        return True
    except Exception as e:
        logging.error(f"Error removing video from playlist: {e}")
        return False


def organize_watch_later(dry_run=False):
    """Main function to organize Watch Later playlist"""
    logging.info("Starting YouTube Watch Later organization")

    # Load playlist mappings
    load_playlist_mapping()

    # Get YouTube client
    youtube = get_youtube_client()

    # Find Watch Later playlist
    watch_later = get_watch_later_playlist(youtube)
    if not watch_later:
        logging.error("Could not find Watch Later playlist")
        return

    watch_later_id = watch_later["id"]
    video_count = watch_later["contentDetails"]["itemCount"]

    logging.info(f"Found Watch Later playlist with {video_count} videos")

    if video_count == 0:
        logging.info("Watch Later is empty, nothing to organize")
        return

    # Get all videos
    videos = get_playlist_videos(youtube, watch_later_id)
    logging.info(f"Retrieved {len(videos)} videos from Watch Later")

    # Organize videos
    organized = defaultdict(list)
    failed = []

    for video in videos:
        video_id = video["snippet"]["resourceId"]["videoId"]
        video_title = video["snippet"]["title"]
        playlist_item_id = video["id"]

        # Categorize
        categories = categorize_video(video)

        if not categories:
            logging.warning(f"Could not categorize: {video_title}")
            failed.append(video)
            continue

        # Process each category
        for category in categories:
            playlist_id = CATEGORY_RULES[category]["playlist_id"]

            if not playlist_id:
                logging.warning(f"No playlist ID for category: {category}")
                continue

            if dry_run:
                logging.info(f"[DRY RUN] Would add '{video_title}' to {category}")
                organized[category].append(video_title)
            else:
                # Add to new playlist
                if add_to_playlist(youtube, video_id, playlist_id):
                    organized[category].append(video_title)
                    logging.info(f"Added '{video_title}' to {category}")
                else:
                    failed.append(video)

        # Remove from Watch Later (only if successfully added elsewhere)
        if not dry_run and categories and video_title in organized[categories[0]]:
            if remove_from_playlist(youtube, playlist_item_id):
                logging.info(f"Removed '{video_title}' from Watch Later")
            time.sleep(0.5)  # Rate limiting

    # Generate report
    report = {
        "date": datetime.now().isoformat(),
        "total_processed": len(videos),
        "organized": dict(organized),
        "failed": [v["snippet"]["title"] for v in failed],
        "summary": {cat: len(vids) for cat, vids in organized.items()},
    }

    # Save report to data/ directory relative to this script
    _data_dir = Path(__file__).parent.parent / "data"
    _data_dir.mkdir(parents=True, exist_ok=True)
    report_file = _data_dir / f"organization_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    logging.info(f"Organization complete! Report saved to {report_file}")

    # Print summary
    print("\n" + "=" * 60)
    print("ORGANIZATION SUMMARY")
    print("=" * 60)
    print(f"Total videos processed: {len(videos)}")
    print(f"Successfully organized: {sum(len(v) for v in organized.values())}")
    print(f"Failed to organize: {len(failed)}")
    print("\nVideos per category:")
    for cat, count in report["summary"].items():
        print(f"  {cat}: {count}")

    return report


def setup_cron():
    """Print cron job setup instructions"""
    print("\nTo set up weekly automation, add this to your crontab:")
    print("(Run 'crontab -e' to edit your crontab)")
    print("\n# Run YouTube organizer every Sunday at 2 AM")
    print(f"0 2 * * 0 cd {os.getcwd()} && /usr/bin/python3 {os.path.abspath(__file__)} --run")
    print("\n# Or run daily at 3 AM if you prefer")
    print(f"0 3 * * * cd {os.getcwd()} && /usr/bin/python3 {os.path.abspath(__file__)} --run")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "--run":
            # Run the organizer
            organize_watch_later(dry_run=False)
        elif sys.argv[1] == "--dry-run":
            # Dry run mode
            organize_watch_later(dry_run=True)
        elif sys.argv[1] == "--setup-cron":
            # Show cron setup
            setup_cron()
    else:
        print("YouTube Watch Later Organizer")
        print("\nUsage:")
        print("  python youtube_weekly_organizer.py --dry-run    # Test without making changes")
        print("  python youtube_weekly_organizer.py --run        # Run the organizer")
        print("  python youtube_weekly_organizer.py --setup-cron # Show cron setup instructions")
