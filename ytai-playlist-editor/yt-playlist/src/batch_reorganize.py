#!/usr/bin/env python3
"""
Batch Reorganization - Process videos in small chunks to stay under quota
"""

import json
import time

from youtube_playlist_manager import get_youtube_client


class BatchReorganizer:
    # Default analysis filename — can be overridden by passing a path to __init__.
    DEFAULT_ANALYSIS_FILE = "intelligent_analysis_20250926_190537.json"

    def __init__(self, analysis_file: str | None = None):
        self.youtube = get_youtube_client()
        self.batch_size = 10  # Process 10 videos at a time
        self.delay = 2  # 2 seconds between operations

        # Load the analysis
        filename = analysis_file or self.DEFAULT_ANALYSIS_FILE
        try:
            with open(filename) as f:
                self.analysis = json.load(f)
        except FileNotFoundError as e:
            raise FileNotFoundError(
                f"Analysis file not found: {filename}\n"
                "Run intelligent_video_analyzer.py first to generate the analysis."
            ) from e
        except json.JSONDecodeError as e:
            raise ValueError(f"Analysis file is not valid JSON ({filename}): {e}") from e

        # Target playlists (create if needed)
        self.target_playlists = {
            "AI & Technology": None,
            "Space & Astronomy": None,
            "Science & Physics": None,
            "Health & Medical": None,
            "Consciousness & Spirituality": None,
            "Business & Finance": None,
            "Cryptocurrency": None,
            "Education & Learning": None,
            "Entertainment & Media": None,
            "News & Politics": None,
            "Mysteries & Phenomena": None,
            "UFO & Aliens": None,
            "History & Culture": None,
            "Automotive & Vehicles": None,
            "Content Creation": None,
        }

    def get_or_create_playlist(self, name):
        """Get existing playlist or create new one"""
        # Check if exists
        request = self.youtube.playlists().list(part="snippet", mine=True, maxResults=50)

        while request:
            response = request.execute()
            for playlist in response.get("items", []):
                if playlist["snippet"]["title"] == name:
                    return playlist["id"]
            request = self.youtube.playlists().list_next(request, response)

        # Create new
        response = (
            self.youtube.playlists()
            .insert(
                part="snippet,status",
                body={
                    "snippet": {"title": name, "description": f"Organized {name.lower()} content"},
                    "status": {"privacyStatus": "private"},
                },
            )
            .execute()
        )
        return response["id"]

    def process_batch(self, category, videos, start_idx):
        """Process one batch of videos"""
        end_idx = min(start_idx + self.batch_size, len(videos))
        batch = videos[start_idx:end_idx]

        print(f"Processing {category}: videos {start_idx + 1}-{end_idx}")

        target_id = self.target_playlists[category]

        for video in batch:
            try:
                # Add to target playlist
                self.youtube.playlistItems().insert(
                    part="snippet",
                    body={
                        "snippet": {
                            "playlistId": target_id,
                            "resourceId": {"kind": "youtube#video", "videoId": video["video_id"]},
                        }
                    },
                ).execute()
                print(f"  ✅ Added: {video['title'][:50]}...")
                time.sleep(self.delay)

            except Exception as e:
                print(f"  ❌ Error: {e}")
                time.sleep(self.delay * 2)  # Longer delay on error

        return end_idx

    def run_reorganization(self):
        """Run the batch reorganization"""
        print("🚀 BATCH REORGANIZATION STARTED")
        print(f"Processing in batches of {self.batch_size} videos")
        print("=" * 50)

        # Setup target playlists
        for category in self.target_playlists:
            self.target_playlists[category] = self.get_or_create_playlist(category)
            print(f"✅ {category}: {self.target_playlists[category]}")

        # Process each category
        for category, videos in self.analysis["categorized_videos"].items():
            if category not in self.target_playlists:
                continue

            print(f"\n📂 {category}: {len(videos)} videos to process")

            idx = 0
            while idx < len(videos):
                idx = self.process_batch(category, videos, idx)

                # Check if we're approaching quota (rough estimate)
                if idx % 50 == 0 and idx > 0:
                    print("⏸️ Taking a break to avoid quota issues...")
                    time.sleep(30)  # 30 second break every 50 videos

        print("\n🎉 Batch reorganization complete!")
        print("Check your YouTube playlists - videos should be organized!")


if __name__ == "__main__":
    import sys

    analysis_path = sys.argv[1] if len(sys.argv) > 1 else None
    reorganizer = BatchReorganizer(analysis_file=analysis_path)
    reorganizer.run_reorganization()
