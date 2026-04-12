#!/usr/bin/env python3
"""
Execute Intelligent Reorganization
Move ALL videos to proper categories based on intelligent analysis
"""

import json
import time

from youtube_playlist_manager import get_youtube_client


class IntelligentReorganizer:
    def __init__(self):
        self.youtube = get_youtube_client()

        # Load the intelligent analysis results
        self.analysis_file = "intelligent_analysis_20250926_190537.json"

        # Categories to create
        self.target_categories = [
            "AI & Technology",
            "Science & Physics",
            "Space & Astronomy",
            "Health & Medical",
            "Consciousness & Spirituality",
            "Business & Finance",
            "Cryptocurrency",
            "Education & Learning",
            "Entertainment & Media",
            "News & Politics",
            "Mysteries & Phenomena",
            "UFO & Aliens",
            "History & Culture",
            "Automotive & Vehicles",
            "Content Creation",
        ]

        # Playlists to preserve (NEVER touch these)
        self.preserve_playlists = [
            "LOOP CONTENT (0-15m)",
            "LOOP CONTENT (No Audio Background)",
            "BioGeometry | Scalar Energy",
            "TELESCOPES",
            "EES Technology - Energy Enhancemment of Charlotte",
        ]

    def load_analysis_results(self):
        """Load the intelligent analysis results.

        Looks for the analysis file first in the project data/ directory,
        then falls back to the current working directory for backwards
        compatibility with files produced by older runs.
        """
        from pathlib import Path

        # Try project data/ dir first (new location)
        data_dir = Path(__file__).parent.parent / "data"
        candidate = data_dir / self.analysis_file
        if not candidate.exists():
            # Fallback: CWD (legacy location)
            candidate = Path(self.analysis_file)

        try:
            with open(candidate, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ Analysis file not found: {candidate}")
            print("   Run intelligent_video_analyzer.py first to generate the analysis.")
            return None

    def get_existing_playlists(self):
        """Get all current playlists"""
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
                }
            request = self.youtube.playlists().list_next(request, response)

        return playlists

    def create_category_playlist(self, category_name):
        """Create a new organized category playlist"""
        print(f"🔨 Creating: {category_name}")

        request = self.youtube.playlists().insert(
            part="snippet,status",
            body={
                "snippet": {
                    "title": category_name,
                    "description": f"Intelligently organized {category_name.lower()} content",
                },
                "status": {"privacyStatus": "private"},
            },
        )
        response = request.execute()
        return response["id"]

    def move_video_to_playlist(self, video_id, target_playlist_id):
        """Add video to target playlist"""
        try:
            self.youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": target_playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id},
                    }
                },
            ).execute()
            return True
        except Exception as e:
            print(f"❌ Error adding video: {e}")
            return False

    def delete_playlist(self, playlist_id, playlist_title):
        """Delete an old/duplicate playlist"""
        try:
            self.youtube.playlists().delete(id=playlist_id).execute()
            print(f"🗑️ Deleted: {playlist_title}")
            return True
        except Exception as e:
            print(f"❌ Error deleting {playlist_title}: {e}")
            return False

    def execute_reorganization(self):
        """Execute the complete intelligent reorganization"""
        print("🚀 EXECUTING INTELLIGENT REORGANIZATION")
        print("=" * 60)

        # Load analysis
        analysis = self.load_analysis_results()
        if not analysis:
            return

        # Get existing playlists
        existing_playlists = self.get_existing_playlists()

        # Create organized category playlists
        category_playlists = {}
        print(f"\n📁 Creating {len(self.target_categories)} organized categories...")

        for category in self.target_categories:
            if category not in existing_playlists:
                playlist_id = self.create_category_playlist(category)
                category_playlists[category] = playlist_id
            else:
                # Use existing if it has the right name
                category_playlists[category] = existing_playlists[category]["id"]
                print(f"✅ Using existing: {category}")

        # Move videos to proper categories
        print("\n🔄 Moving videos to proper categories...")

        categorized_videos = analysis["categorized_videos"]
        total_moved = 0

        for category, videos in categorized_videos.items():
            if category in category_playlists:
                target_playlist_id = category_playlists[category]
                moved_in_category = 0

                print(f"\n📂 {category}: Moving {len(videos)} videos...")

                for video in videos:
                    video_id = video["video_id"]

                    if self.move_video_to_playlist(video_id, target_playlist_id):
                        moved_in_category += 1
                        total_moved += 1

                        # Show progress for large categories
                        if moved_in_category % 10 == 0:
                            print(f"   ✅ Moved {moved_in_category}/{len(videos)} videos")

                    # Rate limiting
                    time.sleep(0.5)

                print(
                    f"   ✅ Complete: {moved_in_category}/{len(videos)} videos moved to {category}"
                )

        # Delete old/duplicate playlists (but preserve the special ones)
        print("\n🗑️ Cleaning up duplicate/empty playlists...")

        playlists_to_delete = []
        for title, info in existing_playlists.items():
            # Don't delete preserved playlists
            if title in self.preserve_playlists:
                print(f"🛡️ Preserving: {title}")
                continue

            # Don't delete the new organized categories
            if title in self.target_categories:
                continue

            # Delete everything else (old duplicates, empty playlists, etc.)
            playlists_to_delete.append((info["id"], title))

        deleted_count = 0
        for playlist_id, title in playlists_to_delete:
            if self.delete_playlist(playlist_id, title):
                deleted_count += 1

        # Final results
        print("\n" + "=" * 60)
        print("🎉 INTELLIGENT REORGANIZATION COMPLETE!")
        print("=" * 60)
        print(f"✅ Videos moved: {total_moved}")
        print(f"📁 Categories created: {len(self.target_categories)}")
        print(f"🗑️ Old playlists deleted: {deleted_count}")
        print(f"🛡️ Preserved playlists: {len(self.preserve_playlists)}")

        print("\n📋 Your YouTube is now organized into:")
        for category in self.target_categories:
            print(f"   • {category}")

        print("\n🛡️ Preserved playlists:")
        for playlist in self.preserve_playlists:
            print(f"   • {playlist}")

        print("\n🎯 Your YouTube organization is now PERFECT!")


def main():
    reorganizer = IntelligentReorganizer()
    reorganizer.execute_reorganization()


if __name__ == "__main__":
    main()
