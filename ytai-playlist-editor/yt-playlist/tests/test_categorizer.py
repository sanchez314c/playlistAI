#!/usr/bin/env python3
"""
Tests for the video categorizer.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from api.client import Video
from core.config import Config
from organizer.categorizer import VideoCategorizer


class TestVideoCategorizer:
    """Test cases for VideoCategorizer."""

    def setup_method(self):
        """Set up test fixtures."""
        self.config = Config()  # Use default categories
        self.categorizer = VideoCategorizer(self.config)

    def test_ai_technology_categorization(self):
        """Test AI & Technology category."""
        video = Video(
            video_id="test1",
            title="GPT-5 Release: Everything You Need to Know About OpenAI's Latest AI",
        )

        match = self.categorizer.categorize(video)

        assert match is not None
        assert match.category_name == "AI & Technology"
        assert match.confidence > 0
        assert len(match.matched_keywords) > 0

    def test_space_categorization(self):
        """Test Space & Astronomy category."""
        video = Video(
            video_id="test2", title="SpaceX Starship Launch: Mars Mission Update from NASA"
        )

        match = self.categorizer.categorize(video)

        assert match is not None
        assert match.category_name == "Space & Astronomy"

    def test_crypto_categorization(self):
        """Test Cryptocurrency category."""
        video = Video(video_id="test3", title="Bitcoin Price Analysis: BTC Could Hit $100k in 2025")

        match = self.categorizer.categorize(video)

        assert match is not None
        assert match.category_name == "Cryptocurrency"

    def test_ufo_categorization(self):
        """Test UFO & Aliens category."""
        video = Video(video_id="test4", title="UFO Disclosure: Pentagon Releases New UAP Footage")

        match = self.categorizer.categorize(video)

        assert match is not None
        assert match.category_name == "UFO & Aliens"

    def test_consciousness_categorization(self):
        """Test Consciousness & Spirituality category."""
        video = Video(
            video_id="test5", title="Meditation for Beginners: Consciousness Awakening Guide"
        )

        match = self.categorizer.categorize(video)

        assert match is not None
        assert match.category_name == "Consciousness & Spirituality"

    def test_uncategorizable_video(self):
        """Test video that doesn't match any category."""
        video = Video(video_id="test6", title="Random Vlog Day 47")

        match = self.categorizer.categorize(video)

        # May or may not categorize - depends on minimum confidence
        # Just verify it doesn't crash
        assert match is None or match.confidence > 0

    def test_exclusion_rules(self):
        """Test that exclusion rules work correctly."""
        # "alien" should NOT categorize as AI & Technology
        video = Video(video_id="test7", title="AI Alien Technology: Ancient Discoveries")

        match = self.categorizer.categorize(video)

        # Should either be UFO & Aliens or History, but NOT AI & Technology
        if match:
            assert match.category_name != "AI & Technology" or "ufo" in match.matched_keywords

    def test_batch_categorization(self):
        """Test batch categorization."""
        videos = [
            Video(video_id="1", title="Python Programming Tutorial"),
            Video(video_id="2", title="NASA Mars Rover Update"),
            Video(video_id="3", title="Bitcoin Trading Strategy"),
        ]

        results = self.categorizer.categorize_batch(videos, show_progress=False)

        # Should have categorized at least some videos
        total_categorized = sum(len(v) for v in results.values())
        assert total_categorized > 0

    def test_analysis_output(self):
        """Test detailed analysis output."""
        video = Video(video_id="test8", title="Machine Learning Tutorial for Beginners")

        analysis = self.categorizer.analyze_video(video)

        assert "video_id" in analysis
        assert "title" in analysis
        assert "scores" in analysis
        assert "result" in analysis
        assert len(analysis["scores"]) > 0


def run_tests():
    """Run all tests manually."""
    print("Running categorizer tests...")
    print("=" * 60)

    # Test instances
    cat_tests = TestVideoCategorizer()

    # Run categorizer tests
    test_methods = [
        ("AI/Tech categorization", cat_tests.test_ai_technology_categorization),
        ("Space categorization", cat_tests.test_space_categorization),
        ("Crypto categorization", cat_tests.test_crypto_categorization),
        ("UFO categorization", cat_tests.test_ufo_categorization),
        ("Consciousness categorization", cat_tests.test_consciousness_categorization),
        ("Uncategorizable video", cat_tests.test_uncategorizable_video),
        ("Exclusion rules", cat_tests.test_exclusion_rules),
        ("Batch categorization", cat_tests.test_batch_categorization),
        ("Analysis output", cat_tests.test_analysis_output),
    ]

    passed = 0
    failed = 0

    for name, test_func in test_methods:
        try:
            cat_tests.setup_method()  # Reset state
            test_func()
            print(f"✅ {name}")
            passed += 1
        except AssertionError as e:
            print(f"❌ {name}: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ {name}: {type(e).__name__}: {e}")
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
