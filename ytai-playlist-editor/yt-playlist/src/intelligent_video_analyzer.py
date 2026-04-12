#!/usr/bin/env python3
"""
Intelligent Video Analyzer
Reads ALL videos from ALL playlists and intelligently categorizes based on actual content analysis
"""

import json
import re
from collections import defaultdict
from datetime import datetime

from youtube_playlist_manager import get_youtube_client


class IntelligentVideoAnalyzer:
    def __init__(self):
        self.youtube = get_youtube_client()

        # Playlists to preserve (user specified)
        self.preserve_playlists = [
            "LOOP CONTENT (0-15m)",
            "LOOP CONTENT (No Audio Background)",
            "BioGeometry | Scalar Energy",
            "TELESCOPES",
            "EES Technology - Energy Enhancemment of Charlotte",
        ]

        # 15 main categories with intelligent classification rules
        self.categories = {
            "AI & Technology": {
                "keywords": [
                    "artificial intelligence",
                    "machine learning",
                    "deep learning",
                    "neural network",
                    "algorithm",
                    "programming",
                    "coding",
                    "software",
                    "computer",
                    "tech review",
                    "app",
                    "robot",
                    "automation",
                    "digital",
                    "cyber",
                ],
                "exclude": ["alien", "ufo", "consciousness", "spiritual", "ancient", "mystery"],
            },
            "Science & Physics": {
                "keywords": [
                    "physics",
                    "chemistry",
                    "biology",
                    "scientific",
                    "research",
                    "experiment",
                    "discovery",
                    "theory",
                    "lab",
                    "study",
                    "science",
                ],
                "exclude": ["consciousness", "spiritual", "meditation", "alien"],
            },
            "Space & Astronomy": {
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
                    "solar system",
                    "cosmic",
                    "telescope",
                    "star",
                    "asteroid",
                    "satellite",
                    "spacex",
                ],
                "exclude": ["alien", "ufo", "consciousness"],
            },
            "Health & Medical": {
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
                    "hospital",
                    "treatment",
                    "therapy",
                    "cure",
                    "disease",
                ],
                "exclude": ["energy healing", "frequency", "spiritual", "consciousness"],
            },
            "Consciousness & Spirituality": {
                "keywords": [
                    "consciousness",
                    "spiritual",
                    "meditation",
                    "mindfulness",
                    "enlightenment",
                    "awakening",
                    "soul",
                    "divine",
                    "sacred",
                    "transcendence",
                    "awareness",
                    "mind",
                    "psychedelic",
                ],
                "exclude": [],
            },
            "Business & Finance": {
                "keywords": [
                    "business",
                    "finance",
                    "money",
                    "investment",
                    "entrepreneur",
                    "economy",
                    "economics",
                    "trading",
                    "market",
                    "startup",
                    "company",
                    "profit",
                ],
                "exclude": ["crypto", "bitcoin", "blockchain"],
            },
            "Cryptocurrency": {
                "keywords": [
                    "crypto",
                    "cryptocurrency",
                    "bitcoin",
                    "ethereum",
                    "blockchain",
                    "defi",
                    "nft",
                    "coin",
                    "wallet",
                    "mining",
                ],
                "exclude": [],
            },
            "Education & Learning": {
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
                    "teach",
                ],
                "exclude": [],
            },
            "Entertainment & Media": {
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
                    "humor",
                    "film",
                ],
                "exclude": [],
            },
            "News & Politics": {
                "keywords": [
                    "news",
                    "politics",
                    "political",
                    "government",
                    "election",
                    "policy",
                    "current events",
                    "breaking",
                    "president",
                    "congress",
                ],
                "exclude": [],
            },
            "Mysteries & Phenomena": {
                "keywords": [
                    "mystery",
                    "mysterious",
                    "unexplained",
                    "paranormal",
                    "strange",
                    "phenomenon",
                    "conspiracy",
                    "secret",
                    "hidden",
                    "ancient mystery",
                ],
                "exclude": ["ufo", "alien", "space"],
            },
            "UFO & Aliens": {
                "keywords": [
                    "ufo",
                    "uap",
                    "alien",
                    "extraterrestrial",
                    "disclosure",
                    "sighting",
                    "encounter",
                    "abduction",
                    "craft",
                    "beings",
                ],
                "exclude": [],
            },
            "History & Culture": {
                "keywords": [
                    "history",
                    "historical",
                    "ancient",
                    "civilization",
                    "culture",
                    "heritage",
                    "traditional",
                    "past",
                    "archaeological",
                ],
                "exclude": ["alien", "ufo", "mystery", "consciousness"],
            },
            "Automotive & Vehicles": {
                "keywords": [
                    "car",
                    "truck",
                    "automotive",
                    "vehicle",
                    "motorcycle",
                    "engine",
                    "driving",
                    "transportation",
                    "diesel",
                    "repair",
                ],
                "exclude": [],
            },
            "Content Creation": {
                "keywords": [
                    "youtube",
                    "content creation",
                    "video production",
                    "editing",
                    "creator",
                    "channel",
                    "vlog",
                    "streaming",
                    "podcast",
                ],
                "exclude": [],
            },
        }

    def get_all_videos_from_all_playlists(self):
        """Get every single video from every playlist"""
        print("📊 Reading ALL videos from ALL playlists...")
        print("=" * 60)

        all_videos = []
        playlist_stats = {}

        # Get all playlists
        playlists = []
        request = self.youtube.playlists().list(
            part="snippet,contentDetails", mine=True, maxResults=50
        )

        while request:
            response = request.execute()
            playlists.extend(response.get("items", []))
            request = self.youtube.playlists().list_next(request, response)

        # Process each playlist
        for playlist in playlists:
            playlist_title = playlist["snippet"]["title"]
            playlist_id = playlist["id"]
            video_count = int(playlist["contentDetails"]["itemCount"])

            print(f"\n📁 Reading: {playlist_title} ({video_count} videos)")

            playlist_stats[playlist_title] = {
                "id": playlist_id,
                "video_count": video_count,
                "videos": [],
            }

            if video_count == 0:
                continue

            # Get all videos in this playlist
            video_request = self.youtube.playlistItems().list(
                part="snippet", playlistId=playlist_id, maxResults=50
            )

            videos_read = 0
            while video_request:
                video_response = video_request.execute()

                for item in video_response.get("items", []):
                    try:
                        video_data = {
                            "video_id": item["snippet"]["resourceId"]["videoId"],
                            "title": item["snippet"]["title"],
                            "description": item["snippet"].get("description", ""),
                            "channel": item["snippet"].get("videoOwnerChannelTitle", ""),
                            "playlist_id": playlist_id,
                            "playlist_title": playlist_title,
                            "item_id": item["id"],
                            "position": item["snippet"]["position"],
                        }
                        all_videos.append(video_data)
                        playlist_stats[playlist_title]["videos"].append(video_data)
                        videos_read += 1

                        # Show progress for large playlists
                        if videos_read % 25 == 0:
                            print(f"   📖 Read {videos_read}/{video_count} videos...")

                    except KeyError as e:
                        print(f"   ⚠️ Skipping video: {e}")
                        continue

                video_request = self.youtube.playlistItems().list_next(
                    video_request, video_response
                )

            print(f"   ✅ Read {videos_read} videos")

        print(f"\n🎯 TOTAL: {len(all_videos)} videos from {len(playlists)} playlists")

        return all_videos, playlist_stats

    def analyze_video_content(self, video_title, video_description="", video_channel=""):
        """Intelligently analyze what a video is actually about"""

        # Combine all text and clean it
        full_text = f"{video_title} {video_description} {video_channel}".lower()

        # Remove special characters and normalize
        full_text = re.sub(r"[^\w\s]", " ", full_text)

        # Key phrases that override simple keyword matching
        title_lower = video_title.lower()

        # Special case analysis - UFO/Alien content
        ufo_indicators = [
            "ufo",
            "uap",
            "alien",
            "extraterrestrial",
            "disclosure",
            "encounter",
            "abduction",
            "craft",
            "beings",
            "et",
            "grey",
            "reptilian",
        ]
        if any(indicator in title_lower for indicator in ufo_indicators):
            return "UFO & Aliens", 100

        # Special case - Consciousness/Spiritual content
        consciousness_indicators = [
            "consciousness",
            "spiritual",
            "meditation",
            "mindfulness",
            "awakening",
            "enlightenment",
            "psychedelic",
            "dmt",
            "ayahuasca",
        ]
        if any(indicator in title_lower for indicator in consciousness_indicators):
            return "Consciousness & Spirituality", 95

        # Special case - Crypto content
        crypto_indicators = ["bitcoin", "crypto", "ethereum", "blockchain", "defi", "nft"]
        if any(indicator in title_lower for indicator in crypto_indicators):
            return "Cryptocurrency", 95

        # Special case - Content creation
        content_indicators = [
            "youtube",
            "content creator",
            "vlog",
            "channel",
            "editing",
            "video production",
        ]
        if any(indicator in title_lower for indicator in content_indicators):
            return "Content Creation", 90

        # Score each category
        category_scores = {}

        for category, rules in self.categories.items():
            score = 0

            # Check for excluded terms first
            exclude_found = False
            for exclude_term in rules["exclude"]:
                if exclude_term in title_lower:
                    exclude_found = True
                    break

            if exclude_found:
                continue

            # Count keyword matches
            for keyword in rules["keywords"]:
                if keyword in title_lower:
                    # Title matches are more important
                    if keyword in video_title.lower():
                        score += 10
                    else:
                        score += 5

                # Multi-word keyword bonus
                if len(keyword.split()) > 1 and keyword in full_text:
                    score += 15

            if score > 0:
                category_scores[category] = score

        # Return best match
        if category_scores:
            best_category = max(category_scores.items(), key=lambda x: x[1])
            return best_category[0], best_category[1]

        return None, 0

    def categorize_all_videos(self, all_videos):
        """Intelligently categorize every video"""
        print("\n🧠 INTELLIGENT VIDEO CATEGORIZATION")
        print("=" * 60)

        categorized_videos = defaultdict(list)
        uncategorized_videos = []
        preserved_videos = defaultdict(list)

        # Separate preserved playlist videos
        for video in all_videos:
            if video["playlist_title"] in self.preserve_playlists:
                preserved_videos[video["playlist_title"]].append(video)
            else:
                # Analyze and categorize
                category, confidence = self.analyze_video_content(
                    video["title"], video["description"], video["channel"]
                )

                if category and confidence >= 10:  # Minimum confidence threshold
                    categorized_videos[category].append(video)
                    # Show some examples
                    if len(categorized_videos[category]) <= 3:
                        print(f"✅ {category}: {video['title'][:60]}...")
                else:
                    uncategorized_videos.append(video)
                    if len(uncategorized_videos) <= 5:
                        print(f"❓ Uncategorized: {video['title'][:60]}...")

        return categorized_videos, uncategorized_videos, preserved_videos

    def show_analysis_results(self, categorized_videos, uncategorized_videos, preserved_videos):
        """Show detailed analysis results"""
        print("\n" + "=" * 60)
        print("📊 INTELLIGENT CATEGORIZATION RESULTS")
        print("=" * 60)

        total_videos = sum(len(videos) for videos in categorized_videos.values()) + len(
            uncategorized_videos
        )

        print("\n🎯 CATEGORIZED VIDEOS:")
        for category, videos in sorted(categorized_videos.items()):
            print(f"   • {category}: {len(videos)} videos")

        print("\n🛡️ PRESERVED PLAYLISTS:")
        for playlist, videos in preserved_videos.items():
            print(f"   • {playlist}: {len(videos)} videos")

        print(f"\n❓ UNCATEGORIZED: {len(uncategorized_videos)} videos")

        success_rate = (
            (total_videos - len(uncategorized_videos)) / total_videos * 100
            if total_videos > 0
            else 0.0
        )
        print(f"\n📈 SUCCESS RATE: {success_rate:.1f}%")

        return categorized_videos, uncategorized_videos, preserved_videos

    def save_analysis_results(self, categorized_videos, uncategorized_videos, preserved_videos):
        """Save detailed analysis for review.

        Writes output to the project data/ directory so it doesn't litter
        the working directory and is findable regardless of where the script
        is invoked from.
        """
        import sys
        from pathlib import Path

        sys.path.insert(0, str(Path(__file__).parent))
        from core.config import get_project_paths

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        analysis_data = {
            "timestamp": timestamp,
            "categorized_videos": {
                cat: [
                    {
                        "title": v["title"],
                        "video_id": v["video_id"],
                        "original_playlist": v["playlist_title"],
                    }
                    for v in videos
                ]
                for cat, videos in categorized_videos.items()
            },
            "uncategorized_videos": [
                {
                    "title": v["title"],
                    "video_id": v["video_id"],
                    "original_playlist": v["playlist_title"],
                }
                for v in uncategorized_videos
            ],
            "preserved_playlists": {
                playlist: [{"title": v["title"], "video_id": v["video_id"]} for v in videos]
                for playlist, videos in preserved_videos.items()
            },
        }

        paths = get_project_paths()
        filename = f"intelligent_analysis_{timestamp}.json"
        output_path = paths["data"] / filename
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(analysis_data, f, indent=2, ensure_ascii=False)

        print(f"💾 Analysis saved to: {output_path}")
        return str(output_path)


def main():
    """Run intelligent video analysis"""
    analyzer = IntelligentVideoAnalyzer()

    # Step 1: Read ALL videos
    all_videos, playlist_stats = analyzer.get_all_videos_from_all_playlists()

    # Step 2: Intelligently categorize
    categorized_videos, uncategorized_videos, preserved_videos = analyzer.categorize_all_videos(
        all_videos
    )

    # Step 3: Show results
    analyzer.show_analysis_results(categorized_videos, uncategorized_videos, preserved_videos)

    # Step 4: Save analysis
    filename = analyzer.save_analysis_results(
        categorized_videos, uncategorized_videos, preserved_videos
    )

    print("\n🎉 INTELLIGENT ANALYSIS COMPLETE!")
    print(f"📋 Review the analysis in: {filename}")
    print("🚀 Ready to reorganize based on intelligent categorization")


if __name__ == "__main__":
    main()
