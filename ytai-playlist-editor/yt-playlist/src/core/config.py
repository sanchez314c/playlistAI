#!/usr/bin/env python3
"""
Configuration and Path Management
Handles all file paths relative to project root, regardless of where script is run from.
"""

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


def get_project_paths() -> Dict[str, Path]:
    """
    Get all project paths relative to the project root.
    Works regardless of current working directory.
    """
    # Find project root (where src/ directory lives)
    current_file = Path(__file__).resolve()
    src_dir = current_file.parent.parent  # src/
    project_root = src_dir.parent  # yt-playlist/

    paths = {
        "root": project_root,
        "src": src_dir,
        "config": project_root / "config",
        "data": project_root / "data",
        "logs": project_root / "logs",
        "backups": project_root / "data" / "backups",
        "progress": project_root / "data" / "progress",
    }

    # Ensure all directories exist
    for name, path in paths.items():
        if name != "root":
            path.mkdir(parents=True, exist_ok=True)

    return paths


@dataclass
class CategoryConfig:
    """Configuration for a single category."""

    name: str
    keywords: List[str] = field(default_factory=list)
    exclude_keywords: List[str] = field(default_factory=list)
    channels: List[str] = field(default_factory=list)  # Channel-based categorization
    priority: int = 50  # Higher = checked first (0-100)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "keywords": self.keywords,
            "exclude_keywords": self.exclude_keywords,
            "channels": self.channels,
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CategoryConfig":
        return cls(
            name=data["name"],
            keywords=data.get("keywords", []),
            exclude_keywords=data.get("exclude_keywords", []),
            channels=data.get("channels", []),
            priority=data.get("priority", 50),
        )


@dataclass
class Config:
    """Main configuration for the YouTube Playlist Organizer."""

    # Categories
    categories: Dict[str, CategoryConfig] = field(default_factory=dict)

    # Source playlists to organize (empty = use Watch Later)
    source_playlists: List[str] = field(default_factory=list)

    # Playlists to never touch
    preserve_playlists: List[str] = field(default_factory=list)

    # Behavior settings
    dry_run: bool = False
    auto_create_playlists: bool = True
    remove_from_source: bool = True
    skip_duplicates: bool = True

    # Rate limiting
    api_delay_seconds: float = 1.0
    batch_size: int = 50

    # Automation
    enable_daily_automation: bool = False
    daily_run_hour: int = 8

    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    last_modified: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "2.0.0"

    def __post_init__(self):
        """Initialize with default categories if empty."""
        if not self.categories:
            self.categories = self._get_default_categories()

    def _get_default_categories(self) -> Dict[str, CategoryConfig]:
        """Get comprehensive default categories with smart keywords."""
        defaults = {
            "AI & Technology": CategoryConfig(
                name="AI & Technology",
                keywords=[
                    "ai",
                    "artificial intelligence",
                    "machine learning",
                    "deep learning",
                    "neural network",
                    "gpt",
                    "chatgpt",
                    "claude",
                    "openai",
                    "llm",
                    "programming",
                    "coding",
                    "software",
                    "algorithm",
                    "robot",
                    "automation",
                    "api",
                    "developer",
                    "python",
                    "javascript",
                ],
                exclude_keywords=["alien", "ufo", "consciousness", "spiritual"],
                priority=90,
            ),
            "Science & Physics": CategoryConfig(
                name="Science & Physics",
                keywords=[
                    "physics",
                    "quantum",
                    "chemistry",
                    "biology",
                    "scientific",
                    "research",
                    "experiment",
                    "discovery",
                    "theory",
                    "particle",
                    "molecule",
                    "atom",
                    "energy",
                    "wave",
                    "frequency",
                ],
                exclude_keywords=["consciousness", "spiritual", "alien"],
                priority=85,
            ),
            "Space & Astronomy": CategoryConfig(
                name="Space & Astronomy",
                keywords=[
                    "space",
                    "astronomy",
                    "planet",
                    "galaxy",
                    "universe",
                    "nasa",
                    "spacex",
                    "rocket",
                    "mars",
                    "moon",
                    "solar system",
                    "cosmic",
                    "telescope",
                    "star",
                    "asteroid",
                    "satellite",
                    "orbit",
                ],
                exclude_keywords=["alien", "ufo"],
                priority=85,
            ),
            "Health & Medical": CategoryConfig(
                name="Health & Medical",
                keywords=[
                    "health",
                    "medical",
                    "medicine",
                    "doctor",
                    "wellness",
                    "nutrition",
                    "diet",
                    "fitness",
                    "exercise",
                    "workout",
                    "hospital",
                    "treatment",
                    "therapy",
                    "disease",
                    "cure",
                ],
                exclude_keywords=["energy healing", "frequency healing", "spiritual"],
                priority=80,
            ),
            "Consciousness & Spirituality": CategoryConfig(
                name="Consciousness & Spirituality",
                keywords=[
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
                    "psychedelic",
                    "dmt",
                    "ayahuasca",
                    "near death",
                    "nde",
                    "out of body",
                ],
                exclude_keywords=[],
                priority=75,
            ),
            "Business & Finance": CategoryConfig(
                name="Business & Finance",
                keywords=[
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
                    "wealth",
                    "real estate",
                ],
                exclude_keywords=["crypto", "bitcoin", "blockchain"],
                priority=70,
            ),
            "Cryptocurrency": CategoryConfig(
                name="Cryptocurrency",
                keywords=[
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
                    "btc",
                    "eth",
                    "altcoin",
                    "web3",
                    "dao",
                ],
                exclude_keywords=[],
                priority=75,
            ),
            "UFO & Aliens": CategoryConfig(
                name="UFO & Aliens",
                keywords=[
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
                    "grey",
                    "reptilian",
                    "contact",
                    "roswell",
                ],
                exclude_keywords=[],
                priority=80,
            ),
            "Mysteries & Phenomena": CategoryConfig(
                name="Mysteries & Phenomena",
                keywords=[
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
                    "supernatural",
                    "ghost",
                    "cryptid",
                ],
                exclude_keywords=["ufo", "alien"],
                priority=65,
            ),
            "History & Culture": CategoryConfig(
                name="History & Culture",
                keywords=[
                    "history",
                    "historical",
                    "ancient",
                    "civilization",
                    "culture",
                    "heritage",
                    "traditional",
                    "archaeology",
                    "artifact",
                    "empire",
                    "war",
                    "dynasty",
                    "medieval",
                    "renaissance",
                ],
                exclude_keywords=["alien", "ufo", "mystery"],
                priority=60,
            ),
            "News & Politics": CategoryConfig(
                name="News & Politics",
                keywords=[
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
                    "senate",
                    "law",
                    "court",
                    "democracy",
                ],
                exclude_keywords=[],
                priority=70,
            ),
            "Education & Learning": CategoryConfig(
                name="Education & Learning",
                keywords=[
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
                    "explained",
                    "masterclass",
                    "workshop",
                ],
                exclude_keywords=[],
                priority=55,
            ),
            "Entertainment & Media": CategoryConfig(
                name="Entertainment & Media",
                keywords=[
                    "entertainment",
                    "movie",
                    "film",
                    "show",
                    "comedy",
                    "funny",
                    "music",
                    "song",
                    "game",
                    "gaming",
                    "fun",
                    "humor",
                    "podcast",
                    "interview",
                    "reaction",
                    "review",
                ],
                exclude_keywords=[],
                priority=50,
            ),
            "Automotive & Vehicles": CategoryConfig(
                name="Automotive & Vehicles",
                keywords=[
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
                    "mechanic",
                    "tesla",
                    "ev",
                    "electric vehicle",
                ],
                exclude_keywords=[],
                priority=60,
            ),
            "Content Creation": CategoryConfig(
                name="Content Creation",
                keywords=[
                    "youtube",
                    "content creation",
                    "video production",
                    "editing",
                    "creator",
                    "channel",
                    "vlog",
                    "streaming",
                    "podcast",
                    "thumbnail",
                    "algorithm",
                    "monetization",
                    "subscriber",
                ],
                exclude_keywords=[],
                priority=55,
            ),
        }
        return defaults

    def save(self, path: Optional[Path] = None) -> Path:
        """Save configuration to JSON file."""
        if path is None:
            paths = get_project_paths()
            path = paths["config"] / "organizer_config.json"

        self.last_modified = datetime.now().isoformat()

        data = {
            "categories": {name: cat.to_dict() for name, cat in self.categories.items()},
            "source_playlists": self.source_playlists,
            "preserve_playlists": self.preserve_playlists,
            "dry_run": self.dry_run,
            "auto_create_playlists": self.auto_create_playlists,
            "remove_from_source": self.remove_from_source,
            "skip_duplicates": self.skip_duplicates,
            "api_delay_seconds": self.api_delay_seconds,
            "batch_size": self.batch_size,
            "enable_daily_automation": self.enable_daily_automation,
            "daily_run_hour": self.daily_run_hour,
            "created_at": self.created_at,
            "last_modified": self.last_modified,
            "version": self.version,
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return path

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Config":
        """Load configuration from JSON file."""
        if path is None:
            paths = get_project_paths()
            path = paths["config"] / "organizer_config.json"

        if not path.exists():
            # Return default config
            return cls()

        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        categories = {}
        for name, cat_data in data.get("categories", {}).items():
            categories[name] = CategoryConfig.from_dict(cat_data)

        return cls(
            categories=categories if categories else None,
            source_playlists=data.get("source_playlists", []),
            preserve_playlists=data.get("preserve_playlists", []),
            dry_run=data.get("dry_run", False),
            auto_create_playlists=data.get("auto_create_playlists", True),
            remove_from_source=data.get("remove_from_source", True),
            skip_duplicates=data.get("skip_duplicates", True),
            api_delay_seconds=data.get("api_delay_seconds", 1.0),
            batch_size=data.get("batch_size", 50),
            enable_daily_automation=data.get("enable_daily_automation", False),
            daily_run_hour=data.get("daily_run_hour", 8),
            created_at=data.get("created_at", datetime.now().isoformat()),
            last_modified=data.get("last_modified", datetime.now().isoformat()),
            version=data.get("version", "2.0.0"),
        )

    def get_sorted_categories(self) -> List[CategoryConfig]:
        """Get categories sorted by priority (highest first)."""
        return sorted(self.categories.values(), key=lambda c: c.priority, reverse=True)


if __name__ == "__main__":
    # Test configuration
    paths = get_project_paths()
    print("Project Paths:")
    for name, path in paths.items():
        print(f"  {name}: {path}")

    config = Config()
    saved_path = config.save()
    print(f"\nSaved config to: {saved_path}")

    loaded = Config.load()
    print(f"Loaded {len(loaded.categories)} categories")
