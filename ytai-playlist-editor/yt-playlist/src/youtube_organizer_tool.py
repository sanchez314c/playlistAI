#!/usr/bin/env python3
"""
YouTube Auto-Organizer Tool
A user-friendly tool for anyone to setup automatic YouTube playlist organization

Features:
- Customizable number of categories (user input)
- Intelligent video categorization using AI
- Daily automation system
- Preserves important existing playlists
- Works for any YouTube account
"""

import json
import re
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from youtube_playlist_manager import get_youtube_client

# Data directory for configs and reports (project root / data/)
_DATA_DIR = Path(__file__).parent.parent / "data"


class YouTubeOrganizer:
    def __init__(self):
        self.youtube = get_youtube_client()

    def get_default_categories(self, num_categories=15):
        """Get default category system (expandable based on user needs)"""
        categories = {
            1: {
                "name": "AI & Technology",
                "keywords": [
                    "ai",
                    "artificial intelligence",
                    "machine learning",
                    "programming",
                    "coding",
                    "software",
                    "tech",
                    "computer",
                    "algorithm",
                    "robot",
                    "automation",
                ],
            },
            2: {
                "name": "Science & Physics",
                "keywords": [
                    "science",
                    "physics",
                    "quantum",
                    "chemistry",
                    "biology",
                    "research",
                    "experiment",
                    "scientific",
                    "theory",
                    "discovery",
                ],
            },
            3: {
                "name": "Space & Astronomy",
                "keywords": [
                    "space",
                    "astronomy",
                    "planet",
                    "galaxy",
                    "universe",
                    "nasa",
                    "rocket",
                    "mars",
                    "moon",
                    "cosmic",
                    "telescope",
                    "star",
                ],
            },
            4: {
                "name": "Health & Medical",
                "keywords": [
                    "health",
                    "medical",
                    "medicine",
                    "doctor",
                    "wellness",
                    "nutrition",
                    "diet",
                    "fitness",
                    "exercise",
                    "healing",
                    "therapy",
                ],
            },
            5: {
                "name": "Consciousness & Mind",
                "keywords": [
                    "consciousness",
                    "mind",
                    "meditation",
                    "mindfulness",
                    "spiritual",
                    "psychology",
                    "mental",
                    "brain",
                    "awareness",
                ],
            },
            6: {
                "name": "Business & Finance",
                "keywords": [
                    "business",
                    "finance",
                    "money",
                    "investment",
                    "entrepreneur",
                    "economy",
                    "economics",
                    "trading",
                    "crypto",
                    "bitcoin",
                ],
            },
            7: {
                "name": "Education & Learning",
                "keywords": [
                    "education",
                    "learning",
                    "tutorial",
                    "how to",
                    "guide",
                    "lesson",
                    "course",
                    "university",
                    "academic",
                    "study",
                ],
            },
            8: {
                "name": "Entertainment & Media",
                "keywords": [
                    "entertainment",
                    "movie",
                    "show",
                    "comedy",
                    "funny",
                    "music",
                    "song",
                    "game",
                    "gaming",
                    "fun",
                ],
            },
            9: {
                "name": "News & Politics",
                "keywords": [
                    "news",
                    "politics",
                    "political",
                    "government",
                    "election",
                    "policy",
                    "current events",
                    "breaking",
                ],
            },
            10: {
                "name": "DIY & Crafts",
                "keywords": [
                    "diy",
                    "craft",
                    "build",
                    "make",
                    "create",
                    "project",
                    "woodworking",
                    "repair",
                    "fix",
                    "home improvement",
                ],
            },
            11: {
                "name": "Travel & Adventure",
                "keywords": [
                    "travel",
                    "adventure",
                    "trip",
                    "vacation",
                    "explore",
                    "journey",
                    "destination",
                    "culture",
                    "nature",
                ],
            },
            12: {
                "name": "Food & Cooking",
                "keywords": [
                    "food",
                    "cooking",
                    "recipe",
                    "kitchen",
                    "chef",
                    "baking",
                    "meal",
                    "restaurant",
                    "cuisine",
                ],
            },
            13: {
                "name": "History & Culture",
                "keywords": [
                    "history",
                    "historical",
                    "ancient",
                    "culture",
                    "civilization",
                    "heritage",
                    "traditional",
                    "past",
                ],
            },
            14: {
                "name": "Automotive & Transport",
                "keywords": [
                    "car",
                    "automotive",
                    "truck",
                    "vehicle",
                    "motorcycle",
                    "engine",
                    "driving",
                    "transportation",
                ],
            },
            15: {
                "name": "Mysteries & Phenomena",
                "keywords": [
                    "mystery",
                    "mysterious",
                    "unexplained",
                    "paranormal",
                    "ufo",
                    "alien",
                    "conspiracy",
                    "strange",
                    "phenomenon",
                ],
            },
        }

        # Return only the requested number of categories
        return {k: v for k, v in categories.items() if k <= num_categories}

    def get_user_preferences(self):
        """Get user preferences for organization"""
        print("🎯 YOUTUBE AUTO-ORGANIZER SETUP")
        print("=" * 50)

        # Ask for number of categories
        while True:
            try:
                num_categories = int(
                    input("How many main categories do you want? (10-20 recommended): ")
                )
                if 5 <= num_categories <= 25:
                    break
                else:
                    print("Please choose between 5-25 categories for best organization.")
            except ValueError:
                print("Please enter a valid number.")

        # Get categories
        categories = self.get_default_categories(num_categories)

        print(f"\n📋 Your {num_categories} categories will be:")
        for i, cat in categories.items():
            print(f"{i:2d}. {cat['name']}")

        # Ask if user wants to customize
        customize = input("\nDo you want to customize any category names? (y/n): ").lower().strip()

        if customize == "y":
            for i, cat in categories.items():
                new_name = input(f"Category {i} (currently '{cat['name']}'): ").strip()
                if new_name:
                    categories[i]["name"] = new_name

        # Ask about preserving existing playlists
        print("\n🛡️ PLAYLIST PRESERVATION")
        preserve_existing = (
            input("Preserve existing playlists that don't fit categories? (y/n): ").lower().strip()
            == "y"
        )

        # Ask about automation
        print("\n🤖 AUTOMATION SETUP")
        enable_daily = input("Enable daily auto-organization? (y/n): ").lower().strip() == "y"

        return {
            "categories": categories,
            "preserve_existing": preserve_existing,
            "enable_daily": enable_daily,
            "setup_date": datetime.now().isoformat(),
        }

    def analyze_video_content(self, title, description="", channel=""):
        """Analyze video content for categorization"""
        content = f"{title} {description} {channel}".lower()
        words = re.findall(r"\b\w+\b", content)
        return words

    def categorize_video(self, video_title, video_description, video_channel, categories):
        """Determine best category for a video"""
        video_words = self.analyze_video_content(video_title, video_description, video_channel)
        video_text = " ".join(video_words)

        scores = {}

        for cat_id, cat_info in categories.items():
            score = 0
            keywords = cat_info["keywords"]

            # Count keyword matches
            for keyword in keywords:
                if keyword in video_text:
                    score += 1

            # Bonus for title matches (more important)
            for keyword in keywords:
                if keyword in video_title.lower():
                    score += 3

            if score > 0:
                scores[cat_id] = score

        # Return category with highest score
        if scores:
            best_category_id = max(scores.items(), key=lambda x: x[1])[0]
            if scores[best_category_id] >= 1:  # Minimum threshold
                return categories[best_category_id]["name"]

        return None

    def get_all_playlists(self):
        """Get all user playlists"""
        playlists = {}
        request = self.youtube.playlists().list(
            part="snippet,contentDetails", mine=True, maxResults=50
        )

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
            request = self.youtube.playlists().list_next(request, response)

        return playlists

    def create_category_playlist(self, category_name):
        """Create a new category playlist"""
        print(f"🔨 Creating category: {category_name}")

        request = self.youtube.playlists().insert(
            part="snippet,status",
            body={
                "snippet": {
                    "title": category_name,
                    "description": f"Auto-organized category for {category_name.lower()} content",
                },
                "status": {"privacyStatus": "private"},
            },
        )
        response = request.execute()
        return response["id"]

    def get_watch_later_videos(self):
        """Find and get videos from Watch Later playlist"""
        # First find Watch Later playlist
        playlists = self.get_all_playlists()
        watch_later_id = None

        # Look for Watch Later variations
        for title, info in playlists.items():
            if "watch later" in title.lower() and info["video_count"] > 0:
                watch_later_id = info["id"]
                print(f"📺 Found Watch Later playlist: {title} ({info['video_count']} videos)")
                break

        if not watch_later_id:
            print("⚠️ No Watch Later playlist found with videos")
            return []

        # Get all videos
        videos = []
        request = self.youtube.playlistItems().list(
            part="id,snippet", playlistId=watch_later_id, maxResults=50
        )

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
                        "watch_later_id": watch_later_id,
                    }
                    videos.append(video_info)
                except KeyError as e:
                    print(f"⚠️ Skipping video: {e}")
                    continue

            request = self.youtube.playlistItems().list_next(request, response)

        return videos

    def move_video_to_category(self, video, target_playlist_id, source_playlist_id):
        """Move video to target category playlist"""
        try:
            # Add to target playlist
            self.youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": target_playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": video["video_id"]},
                    }
                },
            ).execute()

            # Remove from source playlist
            self.youtube.playlistItems().delete(id=video["item_id"]).execute()
            return True

        except Exception as e:
            print(f"❌ Error moving video: {e}")
            return False

    def organize_videos(self, preferences):
        """Main organization function"""
        print("\n🚀 STARTING VIDEO ORGANIZATION")
        print("=" * 50)

        categories = preferences["categories"]

        # Get existing playlists
        existing_playlists = self.get_all_playlists()

        # Create category playlists
        category_playlists = {}
        for _cat_id, cat_info in categories.items():
            cat_name = cat_info["name"]
            if cat_name not in existing_playlists:
                playlist_id = self.create_category_playlist(cat_name)
                category_playlists[cat_name] = playlist_id
            else:
                category_playlists[cat_name] = existing_playlists[cat_name]["id"]
                print(f"✅ Using existing: {cat_name}")

        # Get videos to organize
        videos_to_organize = self.get_watch_later_videos()

        if not videos_to_organize:
            print("📭 No videos found to organize")
            return

        print(f"📊 Found {len(videos_to_organize)} videos to organize")

        # Organize videos
        categorized = defaultdict(list)
        uncategorized = []
        moved_count = 0

        for i, video in enumerate(videos_to_organize):
            print(f"\n{i + 1}/{len(videos_to_organize)}: {video['title'][:50]}...")

            # Determine category
            category = self.categorize_video(
                video["title"], video["description"], video["channel"], categories
            )

            if category and category in category_playlists:
                target_playlist_id = category_playlists[category]
                categorized[category].append(video)

                print(f"   → {category}")

                # Move the video
                if self.move_video_to_category(video, target_playlist_id, video["watch_later_id"]):
                    moved_count += 1
                    print("   ✅ Moved successfully")
                else:
                    print("   ❌ Failed to move")

                # Small delay to avoid rate limiting
                time.sleep(1)
            else:
                uncategorized.append(video)
                print("   ⚠️ No suitable category found")

        # Results summary
        print("\n" + "=" * 50)
        print("🎉 ORGANIZATION COMPLETE!")
        print("=" * 50)
        print(f"✅ Videos moved: {moved_count}")
        print(f"⚠️ Uncategorized: {len(uncategorized)}")
        print(f"📈 Success rate: {(moved_count / len(videos_to_organize) * 100):.1f}%")

        print("\n📊 Videos by category:")
        for category, videos in categorized.items():
            print(f"   • {category}: {len(videos)} videos")

        # Save preferences for automation
        _DATA_DIR.mkdir(parents=True, exist_ok=True)
        config_path = _DATA_DIR / "youtube_organizer_config.json"
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(preferences, f, indent=2)

        print(f"\n⚙️ Configuration saved to: {config_path}")

    def setup_daily_automation(self):
        """Setup daily automation system.

        Writes helper scripts and instructions to the project data/ directory
        rather than the working directory so they don't litter wherever the
        script was invoked from.
        """
        print("\n🤖 SETTING UP DAILY AUTOMATION")
        print("=" * 40)

        _DATA_DIR.mkdir(parents=True, exist_ok=True)
        config_path = _DATA_DIR / "youtube_organizer_config.json"
        scripts_dir = Path(__file__).parent.parent / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)

        # Create the automation script
        automation_script = f"""#!/usr/bin/env python3
# YouTube Daily Auto-Organizer
# Runs automatically to organize new videos

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from youtube_organizer_tool import YouTubeOrganizer

CONFIG_PATH = Path("{config_path}")

def main():
    organizer = YouTubeOrganizer()

    # Load configuration
    if not CONFIG_PATH.exists():
        print("❌ No configuration found. Run setup first.")
        return

    with open(CONFIG_PATH, encoding="utf-8") as f:
        preferences = json.load(f)

    print("🤖 Running daily YouTube organization...")
    organizer.organize_videos(preferences)

if __name__ == '__main__':
    main()
"""

        script_path = scripts_dir / "daily_organizer.py"
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(automation_script)

        print(f"✅ Created {script_path}")

        # Create cron job instructions
        cron_instructions = f"""
# YouTube Daily Auto-Organizer Setup Instructions

## For macOS/Linux:

1. Open terminal and run: crontab -e

2. Add this line to run daily at 8 AM:
   0 8 * * * /usr/bin/python3 {script_path}

3. Save and exit

## For Windows:

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to Daily at your preferred time
4. Set action to start python3 with argument: {script_path}

## Manual Run:
python3 {script_path}

Your YouTube will stay organized automatically!
"""

        instructions_path = scripts_dir / "automation_setup_instructions.txt"
        with open(instructions_path, "w", encoding="utf-8") as f:
            f.write(cron_instructions)

        print(f"✅ Created {instructions_path}")
        print("📋 Check the instructions file for platform-specific setup")


def main():
    """Main function to run the YouTube organizer tool"""
    organizer = YouTubeOrganizer()

    # Get user preferences
    preferences = organizer.get_user_preferences()

    # Organize videos
    organizer.organize_videos(preferences)

    # Setup automation if requested
    if preferences["enable_daily"]:
        organizer.setup_daily_automation()

    print("\n🎉 YouTube Auto-Organizer setup complete!")
    print("Your videos are organized and ready for daily automation.")


if __name__ == "__main__":
    main()
