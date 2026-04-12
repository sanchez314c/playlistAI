#!/usr/bin/env python3
"""
YouTube Playlist Consolidation Tool
Merges 95 playlists into 13 clean categories.
"""

import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set

from api.client import Playlist, YouTubeClient
from core.config import get_project_paths
from core.logger import setup_logger

# ============================================================================
# CONSOLIDATION PLAN - 13 Categories
# ============================================================================

CONSOLIDATION_PLAN = {
    "AI & Technology": [
        "AI & Technology",
        "AI, ROBOTS, SPACE & TECH",
        "AI & Machine Learning",
        "Programming & Development",
        "TECH",
    ],
    "Space & Astronomy": [
        "Space & Astronomy",
        "TELESCOPES",
        "Telescopes & Equipment",
    ],
    "Consciousness & Spirituality": [
        "Consciousness Studies",
        "CONCIOUSNESS",
        "Consciousness & Spirituality",
        "Meditation & Mindfulness",
    ],
    "Energy & Alternative Science": [
        "BioGeometry | Scalar Energy",
        "EES Technology - Energy Enhancemment of Charlotte",
        "EES Technology",
        "Energy & Physics",
        "Alternative Healing",
        "HEALTH &V MEDITATION",
        "Quantum Physics",
    ],
    "UFO & Mysteries": [
        "PHENOMENA",
        "UFO/UAP Disclosure",
        "Unexplained Phenomena",
        "Paranormal Phenomena",
    ],
    "Conspiracy & Hidden Knowledge": [
        "Ancient Mysteries",
        "History & Ancient Knowledge",
        "FORGOTTEN KNOWLEDGE",
    ],
    "Politics & Economics": [
        "ECONOMICS, POLITICS & FINANCE",
        "Politics & Geopolitics",
        "Economics & Finance",
    ],
    "Health & Wellness": [
        "Medical & Health Science",
    ],
    "Music": [
        "MUSIC",
        "Music & Audio",
    ],
    "Content Creation": [
        "Video Production",
        "Content Creation Tips",
        "VIDEO TIPS",
    ],
    "Motorsports": [
        "Automotive & Trucks",
        "TRUCK STUFF",
    ],
    "Loop & Background Content": [
        "LOOP CONTENT (0-15m)",
        "LOOP CONTENT (No Audio Background)",
    ],
    "General": [
        "General Interests",
    ],
    "To Sort": [
        "Watch Later 2",
        "PocketTube - PlayList",
    ],
}


@dataclass
class ConsolidationResult:
    """Track results of consolidation."""

    videos_moved: int = 0
    videos_skipped: int = 0  # duplicates
    videos_failed: int = 0
    playlists_created: int = 0
    playlists_deleted: int = 0
    source_playlists_emptied: List[str] = None

    def __post_init__(self):
        if self.source_playlists_emptied is None:
            self.source_playlists_emptied = []


class PlaylistConsolidator:
    """Handles the consolidation of multiple playlists into categories."""

    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.logger = setup_logger("consolidator")
        self.client = YouTubeClient()
        self.paths = get_project_paths()

        # Cache
        self._all_playlists: Dict[str, Playlist] = {}
        self._playlist_name_to_id: Dict[str, str] = {}
        self._target_playlist_ids: Dict[str, str] = {}  # category -> playlist_id
        self._videos_in_target: Dict[str, Set[str]] = {}  # playlist_id -> video_ids

    def create_backup(self) -> Path:
        """Create full backup before any changes."""
        self.logger.info("Creating backup before consolidation...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.client.create_backup(f"PRE_CONSOLIDATION_BACKUP_{timestamp}.json")
        self.logger.info(f"✅ Backup saved: {backup_path}")
        return backup_path

    def load_playlists(self):
        """Load all playlists and build lookup maps."""
        self.logger.info("Loading all playlists...")
        self._all_playlists = self.client.get_all_playlists(force_refresh=True)

        for playlist in self._all_playlists.values():
            self._playlist_name_to_id[playlist.title] = playlist.playlist_id

        self.logger.info(f"Loaded {len(self._all_playlists)} playlists")

    def get_or_create_target_playlist(self, category_name: str) -> str:
        """Get existing category playlist or create new one."""
        # Check cache
        if category_name in self._target_playlist_ids:
            return self._target_playlist_ids[category_name]

        # Check if exists
        if category_name in self._playlist_name_to_id:
            playlist_id = self._playlist_name_to_id[category_name]
            self._target_playlist_ids[category_name] = playlist_id
            self.logger.info(f"Using existing playlist: {category_name}")
            return playlist_id

        # Create new
        if self.dry_run:
            self.logger.info(f"[DRY-RUN] Would create playlist: {category_name}")
            # Use a fake ID for dry-run
            fake_id = f"DRY_RUN_{category_name}"
            self._target_playlist_ids[category_name] = fake_id
            return fake_id

        playlist = self.client.create_playlist(
            title=category_name,
            description=f"Consolidated playlist for {category_name}",
            privacy_status="private",
        )

        if playlist:
            self._target_playlist_ids[category_name] = playlist.playlist_id
            self._playlist_name_to_id[category_name] = playlist.playlist_id
            return playlist.playlist_id

        raise RuntimeError(f"Failed to create playlist: {category_name}")

    def get_videos_in_target(self, playlist_id: str) -> Set[str]:
        """Get set of video IDs already in target playlist."""
        if playlist_id.startswith("DRY_RUN_"):
            return set()

        if playlist_id not in self._videos_in_target:
            video_ids = set()
            for video in self.client.get_playlist_videos(playlist_id):
                video_ids.add(video.video_id)
            self._videos_in_target[playlist_id] = video_ids

        return self._videos_in_target[playlist_id]

    def consolidate_category(
        self, category_name: str, source_playlist_names: List[str], result: ConsolidationResult
    ):
        """Consolidate multiple source playlists into one category."""
        self.logger.info(f"\n{'=' * 60}")
        self.logger.info(f"Processing: {category_name}")
        self.logger.info(f"{'=' * 60}")

        # Get or create target playlist
        target_id = self.get_or_create_target_playlist(category_name)
        existing_videos = self.get_videos_in_target(target_id)

        for source_name in source_playlist_names:
            # Skip if source is the target (same name)
            if source_name == category_name:
                self.logger.info(f"  Skipping {source_name} (is the target)")
                continue

            # Find source playlist
            if source_name not in self._playlist_name_to_id:
                self.logger.warning(f"  Source not found: {source_name}")
                continue

            source_id = self._playlist_name_to_id[source_name]
            source_playlist = self._all_playlists.get(source_id)

            if not source_playlist or source_playlist.video_count == 0:
                self.logger.info(f"  Skipping {source_name} (empty)")
                continue

            self.logger.info(f"\n  📁 {source_name} ({source_playlist.video_count} videos)")

            # Get videos from source
            videos_to_move = list(self.client.get_playlist_videos(source_id, source_name))
            moved = 0
            skipped = 0
            failed = 0

            for video in videos_to_move:
                # Check for duplicate
                if video.video_id in existing_videos:
                    skipped += 1
                    continue

                if self.dry_run:
                    self.logger.debug(f"    [DRY-RUN] Would move: {video.title[:40]}...")
                    moved += 1
                    existing_videos.add(video.video_id)
                else:
                    # Actually move the video
                    success = self.client.add_video_to_playlist(
                        video.video_id, target_id, check_duplicate=False
                    )

                    if success:
                        moved += 1
                        existing_videos.add(video.video_id)

                        # Remove from source (optional - keeps source intact for safety)
                        # self.client.remove_video_from_playlist(video.playlist_item_id)
                    else:
                        failed += 1

            result.videos_moved += moved
            result.videos_skipped += skipped
            result.videos_failed += failed

            status = "[DRY-RUN] " if self.dry_run else ""
            self.logger.info(
                f"    {status}Moved: {moved}, Skipped (dupe): {skipped}, Failed: {failed}"
            )

            if moved > 0:
                result.source_playlists_emptied.append(source_name)

    def get_empty_playlists(self) -> List[Playlist]:
        """Get list of empty playlists that can be deleted."""
        empty = []

        # Playlists that are part of our consolidation plan (as targets)
        target_names = set(CONSOLIDATION_PLAN.keys())

        # All source playlists
        source_names = set()
        for sources in CONSOLIDATION_PLAN.values():
            source_names.update(sources)

        for playlist in self._all_playlists.values():
            if playlist.video_count == 0:
                # Don't delete if it's a target category
                if playlist.title in target_names:
                    continue
                # Don't delete if it's a source that might have videos
                if playlist.title in source_names:
                    continue
                empty.append(playlist)

        return empty

    def delete_empty_playlists(self, result: ConsolidationResult):
        """Delete empty playlists to clean up."""
        empty_playlists = self.get_empty_playlists()

        self.logger.info(f"\n{'=' * 60}")
        self.logger.info(f"Cleaning up {len(empty_playlists)} empty playlists")
        self.logger.info(f"{'=' * 60}")

        for playlist in empty_playlists:
            if self.dry_run:
                self.logger.info(f"  [DRY-RUN] Would delete: {playlist.title}")
                result.playlists_deleted += 1
            else:
                try:
                    self.client.youtube.playlists().delete(id=playlist.playlist_id).execute()
                    self.logger.info(f"  ✅ Deleted: {playlist.title}")
                    result.playlists_deleted += 1
                    time.sleep(0.5)
                except Exception as e:
                    self.logger.error(f"  ❌ Failed to delete {playlist.title}: {e}")

    def run(self, delete_empty: bool = True) -> ConsolidationResult:
        """Run the full consolidation process."""
        result = ConsolidationResult()

        mode = "DRY-RUN" if self.dry_run else "LIVE"
        self.logger.info(f"\n{'#' * 60}")
        self.logger.info(f"PLAYLIST CONSOLIDATION - {mode} MODE")
        self.logger.info(f"{'#' * 60}")

        # Backup first (only in live mode)
        if not self.dry_run:
            self.create_backup()

        # Load playlists
        self.load_playlists()

        # Process each category
        for category_name, source_names in CONSOLIDATION_PLAN.items():
            self.consolidate_category(category_name, source_names, result)

        # Delete empty playlists
        if delete_empty:
            self.delete_empty_playlists(result)

        # Summary
        self.logger.info(f"\n{'#' * 60}")
        self.logger.info(f"CONSOLIDATION {'PREVIEW' if self.dry_run else 'COMPLETE'}")
        self.logger.info(f"{'#' * 60}")
        self.logger.info(f"  Videos moved:    {result.videos_moved}")
        self.logger.info(f"  Duplicates skip: {result.videos_skipped}")
        self.logger.info(f"  Failed:          {result.videos_failed}")
        self.logger.info(f"  Empty deleted:   {result.playlists_deleted}")

        if self.dry_run:
            self.logger.info("\n⚠️  This was a DRY-RUN. No changes were made.")
            self.logger.info("   Run with --live to execute for real.")

        return result


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Consolidate YouTube playlists")
    parser.add_argument("--live", action="store_true", help="Actually execute (default is dry-run)")
    parser.add_argument("--no-delete", action="store_true", help="Do not delete empty playlists")
    args = parser.parse_args()

    consolidator = PlaylistConsolidator(dry_run=not args.live)
    result = consolidator.run(delete_empty=not args.no_delete)

    return 0 if result.videos_failed == 0 else 1


if __name__ == "__main__":
    exit(main())
