#!/usr/bin/env python3
"""
YouTube Playlist Organizer - Main CLI
A comprehensive tool for automatically organizing YouTube playlists.

Features:
- Intelligent video categorization
- Multiple source playlist support (including Watch Later)
- Duplicate detection
- Progress tracking and resume capability
- Dry-run mode for previewing changes
- Undo/rollback from backups
- CLI arguments for automation

Usage:
    python main.py                    # Interactive mode
    python main.py --organize         # Run organization with saved config
    python main.py --dry-run          # Preview what would happen
    python main.py --resume           # Resume interrupted run
    python main.py --backup           # Create backup only
    python main.py --rollback <file>  # Rollback from backup
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from api.auth import check_auth_status
from api.client import Video, YouTubeClient
from core.config import CategoryConfig, Config
from core.logger import setup_logger
from organizer.categorizer import VideoCategorizer
from organizer.progress import (
    OperationStatus,
    OrganizationProgress,
    ProgressTracker,
    VideoOperation,
)


class YouTubePlaylistOrganizer:
    """
    Main orchestrator for YouTube playlist organization.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config.load()
        self.logger = setup_logger("organizer")

        self.client: Optional[YouTubeClient] = None
        self.categorizer: Optional[VideoCategorizer] = None
        self.progress_tracker = ProgressTracker()

        # Category -> Playlist ID mapping
        self.category_playlists: Dict[str, str] = {}

    def initialize(self) -> bool:
        """Initialize the organizer (authenticate, setup components)."""
        self.logger.info("Initializing YouTube Playlist Organizer...")

        # Check auth status
        auth_status = check_auth_status()
        if not auth_status["credentials_exist"]:
            self.logger.error("OAuth credentials not found!")
            print("\n❌ Setup Required:")
            print(f"   Please place client_secret.json in: {auth_status['credentials_path']}")
            print("\n   To get credentials:")
            print("   1. Go to https://console.cloud.google.com/")
            print("   2. Create/select a project")
            print("   3. Enable YouTube Data API v3")
            print("   4. Create OAuth 2.0 credentials (Desktop App)")
            print("   5. Download and save as 'client_secret.json'")
            return False

        # Initialize client
        try:
            self.client = YouTubeClient(self.config)
            self.categorizer = VideoCategorizer(self.config)
            self.logger.info("✅ Initialization complete")
            return True
        except Exception as e:
            self.logger.error(f"Initialization failed: {e}")
            return False

    def create_backup(self) -> Optional[Path]:
        """Create a complete backup before making changes."""
        if not self.client:
            self.logger.error("Client not initialized")
            return None

        self.logger.info("Creating backup of all playlists...")
        try:
            backup_path = self.client.create_backup()
            self.logger.info(f"✅ Backup created: {backup_path}")
            return backup_path
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return None

    def get_or_create_category_playlist(self, category_name: str) -> Optional[str]:
        """Get existing category playlist or create new one."""
        if not self.client:
            return None

        # Check cache first
        if category_name in self.category_playlists:
            return self.category_playlists[category_name]

        # Look for existing playlist
        playlists = self.client.get_all_playlists()
        for playlist in playlists.values():
            if playlist.title.lower() == category_name.lower():
                self.category_playlists[category_name] = playlist.playlist_id
                self.logger.info(f"✅ Using existing playlist: {category_name}")
                return playlist.playlist_id

        # Create new playlist
        if self.config.auto_create_playlists:
            playlist = self.client.create_playlist(
                title=category_name,
                description=f"Auto-organized: {category_name}",
                privacy_status="private",
            )
            if playlist:
                self.category_playlists[category_name] = playlist.playlist_id
                self.logger.info(f"🔨 Created playlist: {category_name}")
                return playlist.playlist_id

        return None

    def collect_source_videos(self) -> List[Video]:
        """Collect all videos from source playlists."""
        if not self.client:
            return []

        videos = []

        # If no specific source playlists, use Watch Later
        if not self.config.source_playlists:
            self.logger.info("Collecting videos from Watch Later...")
            for video in self.client.get_watch_later_videos():
                videos.append(video)
        else:
            # Collect from specified playlists
            for source in self.config.source_playlists:
                self.logger.info(f"Collecting videos from: {source}")
                playlist = self.client.get_playlist_by_name(source)
                if playlist:
                    for video in self.client.get_playlist_videos(
                        playlist.playlist_id, playlist.title
                    ):
                        videos.append(video)
                else:
                    self.logger.warning(f"Playlist not found: {source}")

        self.logger.info(f"📊 Collected {len(videos)} videos to organize")
        return videos

    def organize(
        self, dry_run: bool = False, resume_run_id: Optional[str] = None
    ) -> OrganizationProgress:
        """
        Main organization routine.

        Args:
            dry_run: If True, preview changes without executing
            resume_run_id: If provided, resume an interrupted run

        Returns:
            OrganizationProgress with results
        """
        if not self.client or not self.categorizer:
            raise RuntimeError("Organizer not initialized. Call initialize() first.")

        # Resume existing run or start new
        if resume_run_id:
            progress = self.progress_tracker.load_run(resume_run_id)
            if not progress:
                raise ValueError(f"Run not found: {resume_run_id}")
            self.logger.info(f"Resuming run {resume_run_id}")
        else:
            # Create backup first (unless dry run)
            if not dry_run:
                backup_path = self.create_backup()
                if not backup_path:
                    self.logger.warning("Proceeding without backup")

            # Start new run
            progress = self.progress_tracker.start_new_run(
                source_playlists=self.config.source_playlists or ["Watch Later"], dry_run=dry_run
            )

        try:
            # Collect videos (or use pending from resume)
            if resume_run_id:
                # Get pending operations — these already exist in the loaded progress object;
                # the loop below (pending_ops) will pick them up. No new collection needed.
                pending = progress.get_pending_operations()
                self.logger.info(f"Found {len(pending)} pending operations to resume")
            else:
                # Collect new
                all_videos = self.collect_source_videos()
                progress.total_videos = len(all_videos)
                self.progress_tracker.save()

                # Categorize
                self.logger.info("Categorizing videos...")
                categorization_results = self.categorizer.categorize_batch(all_videos)

                # Track uncategorized
                categorized_ids = set()
                for videos in categorization_results.values():
                    for video, _match in videos:
                        categorized_ids.add(video.video_id)

                uncategorized_count = len(all_videos) - len(categorized_ids)
                progress.uncategorized = uncategorized_count
                self.progress_tracker.save()

                # Create operations for all categorized videos
                for category_name, video_matches in categorization_results.items():
                    for video, _match in video_matches:
                        operation = VideoOperation(
                            video_id=video.video_id,
                            video_title=video.title,
                            source_playlist_id=video.source_playlist_id,
                            target_category=category_name,
                        )
                        self.progress_tracker.add_operation(operation)

                self.progress_tracker.save()

            # Process operations
            pending_ops = progress.get_pending_operations()
            self.logger.info(f"Processing {len(pending_ops)} videos...")

            for i, op in enumerate(pending_ops):
                if (i + 1) % 10 == 0:
                    self.logger.info(f"Progress: {i + 1}/{len(pending_ops)}")

                # Get or create target playlist
                playlist_id = self.get_or_create_category_playlist(op.target_category)

                if not playlist_id:
                    self.progress_tracker.update_operation(
                        op.video_id,
                        OperationStatus.FAILED,
                        error_message="Could not get/create target playlist",
                    )
                    continue

                # Record created playlist
                if op.target_category not in progress.created_playlists:
                    self.progress_tracker.record_created_playlist(op.target_category, playlist_id)

                if dry_run:
                    # Dry run - just log what would happen
                    print(f"  Would move: {op.video_title[:50]}... → {op.target_category}")
                    self.progress_tracker.update_operation(
                        op.video_id, OperationStatus.COMPLETED, target_playlist_id=playlist_id
                    )
                else:
                    # Actually move the video
                    # First check for duplicates
                    existing_videos = self.client.get_videos_in_playlist(playlist_id)
                    if op.video_id in existing_videos:
                        self.logger.debug(f"Skipping duplicate: {op.video_title[:30]}")
                        self.progress_tracker.update_operation(
                            op.video_id, OperationStatus.SKIPPED, target_playlist_id=playlist_id
                        )
                        continue

                    # Move the video
                    video = Video(
                        video_id=op.video_id,
                        title=op.video_title,
                        playlist_item_id="",  # We need to find this
                        source_playlist_id=op.source_playlist_id,
                    )

                    # Add to target
                    success = self.client.add_video_to_playlist(
                        op.video_id,
                        playlist_id,
                        check_duplicate=False,  # Already checked
                    )

                    if success:
                        self.progress_tracker.update_operation(
                            op.video_id, OperationStatus.COMPLETED, target_playlist_id=playlist_id
                        )
                    else:
                        self.progress_tracker.update_operation(
                            op.video_id,
                            OperationStatus.FAILED,
                            target_playlist_id=playlist_id,
                            error_message="Failed to add to playlist",
                        )

            # Complete the run
            self.progress_tracker.complete_run(success=True)

            # Print summary
            self._print_summary(progress)

            return progress

        except KeyboardInterrupt:
            self.logger.warning("Interrupted by user - progress saved")
            self.progress_tracker.save()
            raise
        except Exception as e:
            self.logger.error(f"Organization failed: {e}")
            self.progress_tracker.complete_run(success=False)
            raise

    def _print_summary(self, progress: OrganizationProgress):
        """Print organization summary."""
        print("\n" + "=" * 60)
        print("📊 ORGANIZATION SUMMARY")
        print("=" * 60)

        summary = progress.get_summary()

        print(f"Run ID:           {summary['run_id']}")
        print(f"Status:           {summary['status']}")
        print(f"Progress:         {summary['progress']}")
        print(f"Success Rate:     {summary['success_rate']}")
        print()
        print(f"✅ Successful:    {summary['successful_moves']}")
        print(f"❌ Failed:        {summary['failed_moves']}")
        print(f"⏭️  Skipped:       {summary['skipped_duplicates']}")
        print(f"❓ Uncategorized: {summary['uncategorized']}")
        print()
        print(f"📁 Playlists:     {summary['playlists_created']} created/used")

        if summary["dry_run"]:
            print("\n⚠️  DRY RUN - No changes were made")

        print("=" * 60)

    def rollback(self, backup_file: Path) -> bool:
        """
        Rollback to a previous backup state.

        This will:
        1. Read the backup file
        2. For each playlist in backup, ensure videos are in correct state

        Note: This is a best-effort operation and may not fully restore
        if playlists have been deleted.
        """
        if not self.client:
            self.logger.error("Client not initialized")
            return False

        if not backup_file.exists():
            self.logger.error(f"Backup file not found: {backup_file}")
            return False

        self.logger.info(f"Starting rollback from: {backup_file}")

        try:
            with open(backup_file, encoding="utf-8") as f:
                backup_data = json.load(f)

            self.logger.info(f"Backup contains {len(backup_data['playlists'])} playlists")

            # For each playlist in backup, add videos that are missing
            for playlist_data in backup_data["playlists"]:
                playlist_title = playlist_data["title"]
                backup_videos = playlist_data.get("videos", [])

                if not backup_videos:
                    continue

                self.logger.info(f"Checking: {playlist_title} ({len(backup_videos)} videos)")

                # Find the playlist
                playlist = self.client.get_playlist_by_name(playlist_title)
                if not playlist:
                    self.logger.warning(f"Playlist not found, creating: {playlist_title}")
                    playlist = self.client.create_playlist(playlist_title)
                    if not playlist:
                        self.logger.error(f"Failed to create: {playlist_title}")
                        continue

                # Get current videos in playlist
                current_videos = self.client.get_videos_in_playlist(playlist.playlist_id)

                # Add missing videos
                missing = [v for v in backup_videos if v["video_id"] not in current_videos]

                if missing:
                    self.logger.info(f"  Adding {len(missing)} missing videos")
                    for video_data in missing:
                        self.client.add_video_to_playlist(
                            video_data["video_id"], playlist.playlist_id, check_duplicate=False
                        )

            self.logger.info("✅ Rollback complete")
            return True

        except Exception as e:
            self.logger.error(f"Rollback failed: {e}")
            return False

    def interactive_setup(self):
        """Run interactive setup wizard."""
        print("\n🎯 YOUTUBE PLAYLIST ORGANIZER - SETUP")
        print("=" * 50)

        # Show current categories
        print(f"\n📋 Current categories ({len(self.config.categories)}):")
        for i, (name, _cat) in enumerate(self.config.categories.items(), 1):
            print(f"  {i:2d}. {name}")

        # Ask about customization
        customize = input("\nCustomize categories? (y/n): ").lower().strip()

        if customize == "y":
            print("\nOptions:")
            print("  1. Keep current categories")
            print("  2. Add new category")
            print("  3. Remove category")
            print("  4. Reset to defaults")

            choice = input("\nChoice (1-4): ").strip()

            if choice == "2":
                name = input("New category name: ").strip()
                keywords = input("Keywords (comma-separated): ").strip()
                if name and keywords:
                    self.config.categories[name] = CategoryConfig(
                        name=name, keywords=[k.strip() for k in keywords.split(",")]
                    )
                    print(f"✅ Added: {name}")

            elif choice == "3":
                name = input("Category to remove: ").strip()
                if name in self.config.categories:
                    del self.config.categories[name]
                    print(f"✅ Removed: {name}")

            elif choice == "4":
                self.config.categories = self.config._get_default_categories()
                print("✅ Reset to defaults")

        # Ask about automation
        print("\n🤖 AUTOMATION")
        enable_auto = input("Enable daily automation? (y/n): ").lower().strip() == "y"
        self.config.enable_daily_automation = enable_auto

        # Save config
        config_path = self.config.save()
        print(f"\n⚙️  Configuration saved to: {config_path}")

        # Ask to run now
        run_now = input("\nRun organization now? (y/n): ").lower().strip() == "y"

        if run_now:
            dry_run = input("Dry run (preview only)? (y/n): ").lower().strip() == "y"
            self.organize(dry_run=dry_run)


def main():
    """Main entry point with CLI argument handling."""
    parser = argparse.ArgumentParser(
        description="YouTube Playlist Organizer - Automatically organize your playlists",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    Interactive setup mode
  %(prog)s --organize         Run organization with saved config
  %(prog)s --dry-run          Preview changes without executing
  %(prog)s --resume           Resume an interrupted run
  %(prog)s --backup           Create backup only
  %(prog)s --status           Show current status and quota
  %(prog)s --rollback FILE    Rollback from backup file
        """,
    )

    parser.add_argument(
        "--organize", "-o", action="store_true", help="Run organization with saved configuration"
    )

    parser.add_argument(
        "--dry-run", "-d", action="store_true", help="Preview changes without executing"
    )

    parser.add_argument(
        "--resume", "-r", action="store_true", help="Resume most recent interrupted run"
    )

    parser.add_argument("--resume-id", type=str, help="Resume specific run by ID")

    parser.add_argument("--backup", "-b", action="store_true", help="Create backup only")

    parser.add_argument("--rollback", type=str, metavar="FILE", help="Rollback from backup file")

    parser.add_argument(
        "--status", "-s", action="store_true", help="Show current status and API quota"
    )

    parser.add_argument(
        "--list-runs", "-l", action="store_true", help="List recent organization runs"
    )

    parser.add_argument("--config", type=str, help="Path to configuration file")

    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    # Load config
    config = None
    if args.config:
        config = Config.load(Path(args.config))

    # Create organizer
    organizer = YouTubePlaylistOrganizer(config)

    try:
        # Handle different modes
        if args.status:
            if not organizer.initialize():
                sys.exit(1)

            print("\n📊 STATUS")
            print("=" * 40)

            # Auth status
            auth = check_auth_status()
            print(f"Auth: {'✅ Valid' if auth['token_valid'] else '❌ Invalid'}")

            # Quota
            quota = organizer.client.get_quota_status()
            print(f"Quota: {quota['used']}/{quota['daily_limit']} ({quota['percent_used']}%)")

            # Playlists
            playlists = organizer.client.get_all_playlists()
            print(f"Playlists: {len(playlists)}")

            # Categories
            print(f"Categories: {len(organizer.config.categories)}")

        elif args.list_runs:
            tracker = ProgressTracker()
            runs = tracker.list_runs(10)

            print("\n📋 RECENT RUNS")
            print("=" * 60)

            for run in runs:
                status_icon = (
                    "✅"
                    if run["status"] == "completed"
                    else "⏸️"
                    if run["status"] == "in_progress"
                    else "❌"
                )
                moved = run["successful_moves"]
                total = run["total_videos"]
                print(f"{status_icon} {run['run_id']}: {moved} moved / {total} total")

        elif args.backup:
            if not organizer.initialize():
                sys.exit(1)

            backup_path = organizer.create_backup()
            if backup_path:
                print(f"\n✅ Backup created: {backup_path}")
            else:
                print("\n❌ Backup failed")
                sys.exit(1)

        elif args.rollback:
            if not organizer.initialize():
                sys.exit(1)

            backup_path = Path(args.rollback)
            if organizer.rollback(backup_path):
                print("\n✅ Rollback complete")
            else:
                print("\n❌ Rollback failed")
                sys.exit(1)

        elif args.resume or args.resume_id:
            if not organizer.initialize():
                sys.exit(1)

            run_id = args.resume_id
            if not run_id:
                tracker = ProgressTracker()
                run_id = tracker.get_latest_incomplete_run()
                if not run_id:
                    print("\n❌ No incomplete runs found")
                    sys.exit(1)

            organizer.organize(dry_run=False, resume_run_id=run_id)

        elif args.organize or args.dry_run:
            if not organizer.initialize():
                sys.exit(1)

            organizer.organize(dry_run=args.dry_run)

        else:
            # Interactive mode
            if not organizer.initialize():
                sys.exit(1)

            organizer.interactive_setup()

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback

            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
