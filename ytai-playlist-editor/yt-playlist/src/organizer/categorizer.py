#!/usr/bin/env python3
"""
Intelligent Video Categorizer
Uses keyword matching, channel-based rules, and exclusion patterns
to accurately categorize videos.
"""

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent))
from api.client import Video
from core.config import CategoryConfig, Config
from core.logger import get_logger


@dataclass
class CategoryMatch:
    """Result of categorizing a video."""

    category_name: str
    confidence: float  # 0-100
    matched_keywords: List[str]
    matched_channel: bool
    excluded: bool = False
    exclusion_reason: str = ""


class VideoCategorizer:
    """
    Intelligent video categorizer with multiple matching strategies.

    Matching priority:
    1. Channel-based rules (if channel in category.channels)
    2. Exclusion rules (if excluded keyword in title)
    3. Keyword scoring with title weighting
    """

    # Title keyword weight multiplier
    TITLE_WEIGHT = 3.0

    # Multi-word keyword bonus
    MULTIWORD_BONUS = 2.0

    # Minimum confidence threshold
    MIN_CONFIDENCE = 15.0

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config.load()
        self.logger = get_logger("categorizer")

        # Pre-compile regex patterns for efficiency
        self._keyword_patterns: Dict[str, Dict[str, re.Pattern]] = {}
        self._compile_patterns()

    def _compile_patterns(self):
        """Pre-compile regex patterns for all keywords."""
        for cat_name, cat_config in self.config.categories.items():
            self._keyword_patterns[cat_name] = {"include": {}, "exclude": {}}

            # Include patterns
            for keyword in cat_config.keywords:
                pattern = re.compile(r"\b" + re.escape(keyword.lower()) + r"\b", re.IGNORECASE)
                self._keyword_patterns[cat_name]["include"][keyword] = pattern

            # Exclude patterns
            for keyword in cat_config.exclude_keywords:
                pattern = re.compile(r"\b" + re.escape(keyword.lower()) + r"\b", re.IGNORECASE)
                self._keyword_patterns[cat_name]["exclude"][keyword] = pattern

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for matching."""
        # Convert to lowercase
        text = text.lower()
        # Remove special characters but keep spaces
        text = re.sub(r"[^\w\s]", " ", text)
        # Normalize whitespace
        text = " ".join(text.split())
        return text

    def _score_category(
        self, video: Video, category: CategoryConfig
    ) -> Tuple[float, List[str], bool]:
        """
        Score a video against a category.

        Returns:
            Tuple of (score, matched_keywords, channel_matched)
        """
        title = self._clean_text(video.title)
        description = self._clean_text(video.description)
        channel = video.channel.lower()

        # Check channel-based rules first
        channel_matched = False
        if category.channels:
            for cat_channel in category.channels:
                if cat_channel.lower() in channel:
                    channel_matched = True
                    break

        # Check exclusion rules
        patterns = self._keyword_patterns.get(category.name, {})
        for _keyword, pattern in patterns.get("exclude", {}).items():
            if pattern.search(title):
                return -1.0, [], False  # Excluded

        # Score keywords
        score = 0.0
        matched_keywords = []

        for keyword, pattern in patterns.get("include", {}).items():
            # Title match (higher weight)
            if pattern.search(title):
                keyword_score = self.TITLE_WEIGHT

                # Multi-word bonus
                if " " in keyword:
                    keyword_score *= self.MULTIWORD_BONUS

                score += keyword_score
                matched_keywords.append(keyword)

            # Description match (lower weight)
            elif pattern.search(description):
                keyword_score = 1.0
                if " " in keyword:
                    keyword_score *= self.MULTIWORD_BONUS
                score += keyword_score
                matched_keywords.append(keyword)

        # Channel match bonus
        if channel_matched:
            score += 10.0

        # Apply priority weighting
        score *= category.priority / 100.0

        return score, matched_keywords, channel_matched

    def categorize(self, video: Video) -> Optional[CategoryMatch]:
        """
        Categorize a single video.

        Args:
            video: Video to categorize

        Returns:
            CategoryMatch if categorized, None if no suitable category
        """
        best_match: Optional[CategoryMatch] = None
        best_score = 0.0

        # Get categories sorted by priority
        sorted_categories = self.config.get_sorted_categories()

        for category in sorted_categories:
            score, keywords, channel_matched = self._score_category(video, category)

            # Excluded
            if score < 0:
                continue

            # Update best match
            if score > best_score:
                best_score = score

                # Convert score to confidence (0-100)
                confidence = min(100.0, score * 10)

                best_match = CategoryMatch(
                    category_name=category.name,
                    confidence=confidence,
                    matched_keywords=keywords,
                    matched_channel=channel_matched,
                )

        # Apply minimum confidence threshold
        if best_match and best_match.confidence >= self.MIN_CONFIDENCE:
            return best_match

        return None

    def categorize_batch(
        self, videos: List[Video], show_progress: bool = True
    ) -> Dict[str, List[Tuple[Video, CategoryMatch]]]:
        """
        Categorize multiple videos.

        Args:
            videos: List of videos to categorize
            show_progress: Whether to log progress

        Returns:
            Dictionary of category_name -> list of (video, match) tuples
        """
        results: Dict[str, List[Tuple[Video, CategoryMatch]]] = {}
        uncategorized: List[Video] = []

        for i, video in enumerate(videos):
            if show_progress and (i + 1) % 50 == 0:
                self.logger.info(f"Categorized {i + 1}/{len(videos)} videos...")

            match = self.categorize(video)

            if match:
                if match.category_name not in results:
                    results[match.category_name] = []
                results[match.category_name].append((video, match))
            else:
                uncategorized.append(video)

        # Log summary
        categorized_count = sum(len(v) for v in results.values())
        self.logger.info(
            f"Categorization complete: {categorized_count} categorized, "
            f"{len(uncategorized)} uncategorized"
        )

        return results

    def analyze_video(self, video: Video) -> Dict:
        """
        Get detailed analysis of how a video would be categorized.
        Useful for debugging and tuning.
        """
        analysis = {
            "video_id": video.video_id,
            "title": video.title,
            "channel": video.channel,
            "scores": {},
        }

        for category in self.config.get_sorted_categories():
            score, keywords, channel_matched = self._score_category(video, category)

            analysis["scores"][category.name] = {
                "score": score,
                "matched_keywords": keywords,
                "channel_matched": channel_matched,
                "excluded": score < 0,
                "priority": category.priority,
            }

        # Add final result
        match = self.categorize(video)
        analysis["result"] = match.category_name if match else None
        analysis["confidence"] = match.confidence if match else 0

        return analysis


if __name__ == "__main__":
    # Test categorizer
    from api.client import Video

    categorizer = VideoCategorizer()

    # Test videos
    test_videos = [
        Video(
            video_id="1",
            title="GPT-5 Release: Everything You Need to Know About OpenAI's Latest AI",
        ),
        Video(video_id="2", title="SpaceX Starship Launch: Mars Mission Update"),
        Video(video_id="3", title="Bitcoin Price Analysis: BTC to $100k?"),
        Video(video_id="4", title="UFO Disclosure: Pentagon Releases New UAP Footage"),
        Video(video_id="5", title="Meditation for Beginners: Consciousness Awakening"),
        Video(video_id="6", title="Random Video About Nothing Specific"),
    ]

    print("Testing Video Categorizer")
    print("=" * 60)

    for video in test_videos:
        match = categorizer.categorize(video)
        if match:
            print(f"✅ {video.title[:50]}...")
            print(f"   → {match.category_name} ({match.confidence:.1f}%)")
            print(f"   Keywords: {', '.join(match.matched_keywords[:3])}")
        else:
            print(f"❓ {video.title[:50]}...")
            print("   → No category matched")
        print()
