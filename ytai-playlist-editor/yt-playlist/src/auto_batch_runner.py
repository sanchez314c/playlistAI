#!/usr/bin/env python3
"""
Automated batch runner - continues organizing until Watch Later 2 is empty
"""

import os
import subprocess
import time

from youtube_playlist_manager import get_youtube_client

# The source playlist ID to monitor.
# Override via environment variable WATCH_LATER_PLAYLIST_ID.
_DEFAULT_WATCH_LATER_ID = "PLabL2B6KdncKf7J6B44lqyqIuXXiaJHyU"
WATCH_LATER_PLAYLIST_ID: str = os.environ.get("WATCH_LATER_PLAYLIST_ID", _DEFAULT_WATCH_LATER_ID)


def get_watch_later_count():
    """Get current count of videos in Watch Later 2"""
    try:
        youtube = get_youtube_client()
        watch_later_2_id = WATCH_LATER_PLAYLIST_ID

        request = youtube.playlists().list(part="contentDetails", id=watch_later_2_id)
        response = request.execute()

        if response["items"]:
            return int(response["items"][0]["contentDetails"]["itemCount"])
        return 0
    except Exception as e:
        print(f"❌ Error getting count: {e}")
        return 0


def run_auto_organizer():
    """Run automated batch organization"""
    print("🤖 AUTOMATED YOUTUBE PLAYLIST ORGANIZER")
    print("=" * 50)

    initial_count = get_watch_later_count()
    print(f"📊 Starting with {initial_count} videos in Watch Later 2")

    batch_number = 1
    total_moved = 0
    max_batches = 20  # Safety limit

    while batch_number <= max_batches:
        print(f"\n🔄 BATCH {batch_number}")
        print("-" * 30)

        # Run batch reorganization
        try:
            result = subprocess.run(
                ["python3", "batch_reorganize.py"], capture_output=True, text=True, timeout=60
            )

            # Parse output to see how many videos were moved
            output = result.stdout
            if "Moved" in output:
                # Extract moved count from output
                lines = output.split("\n")
                for line in lines:
                    if "Batch complete! Moved" in line:
                        moved = int(line.split("Moved ")[1].split("/")[0])
                        total_moved += moved
                        print(f"✅ Moved {moved} videos this batch")
                        break

        except subprocess.TimeoutExpired:
            print("⏰ Batch timed out, continuing...")
        except Exception as e:
            print(f"❌ Error in batch {batch_number}: {e}")

        # Check remaining count
        current_count = get_watch_later_count()
        print(f"📈 Remaining: {current_count} videos")

        # Break if no videos left or no progress made
        if current_count == 0:
            print("🎉 ALL VIDEOS ORGANIZED!")
            break

        if current_count == initial_count and batch_number > 1:
            print("⚠️ No progress made, stopping automation")
            break

        initial_count = current_count
        batch_number += 1

        # Wait between batches to avoid rate limiting
        print("⏳ Waiting 3 seconds...")
        time.sleep(3)

    print("\n" + "=" * 50)
    print("🎯 AUTOMATION COMPLETE")
    print(f"✅ Total videos moved: {total_moved}")
    print(f"📊 Final count in Watch Later 2: {get_watch_later_count()}")

    # Show final playlist status
    print("\n📋 Final organized playlist summary:")
    subprocess.run(["python3", "check_playlists_fixed.py"])


if __name__ == "__main__":
    run_auto_organizer()
