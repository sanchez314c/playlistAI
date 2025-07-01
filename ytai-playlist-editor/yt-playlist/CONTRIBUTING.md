# 🤝 Contributing to YTPlaylist

## 🎯 Quick Start

1. **Fork** the repository
2. **Clone** your fork: `git clone https://github.com/yourusername/ytplaylist.git`
3. **Create** a feature branch: `git checkout -b feature/amazing-feature`
4. **Make** your changes
5. **Test** thoroughly
6. **Commit** your changes: `git commit -m 'Add amazing feature'`
7. **Push** to your branch: `git push origin feature/amazing-feature`
8. **Open** a Pull Request

## 🏗️ Development Setup

### Prerequisites
- Python 3.8+ (3.9+ recommended)
- pip (Python package manager)
- Google Cloud Console account (for YouTube API)

### Installation
```bash
# Clone the repository
git clone https://github.com/yourusername/ytplaylist.git
cd ytplaylist

# Install dependencies
pip install -r requirements.txt

# Set up YouTube API credentials
# Follow README.md setup instructions
```

### Testing
```bash
# Run basic functionality tests
python -m pytest tests/ -v

# Test YouTube API integration (requires credentials)
python src/youtube_auth.py

# Test playlist operations (dry run)
python src/youtube_playlist_manager.py --dry-run
```

## 📋 Development Guidelines

### Code Style
- **Python**: Follow PEP 8 style guide
- **Imports**: Organize imports properly (stdlib, third-party, local)
- **Documentation**: Use docstrings for all functions and classes
- **Error Handling**: Comprehensive error handling for API failures

### Commit Messages
```
type(scope): description

Types: feat, fix, docs, style, refactor, test, chore
Examples:
- feat: add support for private playlists
- fix: resolve rate limiting issues
- docs: update API setup instructions
- test: add tests for playlist categorization
```

### Branch Naming
- `feature/description`
- `fix/issue-description`
- `docs/update-readme`
- `refactor/component-name`

## 🧪 Testing

### Unit Tests
- Test individual functions in playlist management
- Test categorization algorithms
- Mock YouTube API calls
- Test error handling and edge cases

### Integration Tests
- Test full playlist organization workflow
- Test YouTube API authentication
- Test backup and restore operations

### Manual Testing
```bash
# Test with real YouTube account (use test account!)
python src/youtube_organizer_tool.py --test-mode

# Test backup functionality
python src/youtube_playlist_manager.py backup --test

# Verify categorization logic
python src/intelligent_video_analyzer.py --sample-data
```

## 🔧 Architecture

### Core Components
- **youtube_organizer_tool.py**: Main CLI interface and setup wizard
- **youtube_playlist_manager.py**: Core playlist operations
- **intelligent_video_analyzer.py**: AI-powered video categorization
- **youtube_auth.py**: OAuth authentication handling

### Data Flow
1. **Authentication** → YouTube API access
2. **Backup** → Complete playlist backup
3. **Analysis** → Video content analysis and categorization
4. **Organization** → Create/update categorized playlists
5. **Automation** → Set up daily organization

## 🚨 Important Notes

### YouTube API Considerations
- **Rate Limits**: Respect YouTube API quotas (10,000 units/day)
- **Authentication**: Use OAuth 2.0 properly
- **Data Privacy**: Never store sensitive user data
- **Error Handling**: Graceful handling of API failures

### Security Considerations
- **API Keys**: Never commit client_secret.json or token.pickle
- **User Data**: Handle playlist data responsibly
- **Rate Limiting**: Implement proper delays between API calls
- **Logging**: Don't log sensitive information

### Performance
- **Batch Operations**: Group API calls to minimize requests
- **Caching**: Cache video analysis results
- **Async Processing**: Handle long-running operations gracefully
- **Memory Management**: Process large playlists efficiently

## 🐛 Reporting Issues

### Bug Reports
Please include:
- **Python version**: `python --version`
- **Platform**: OS and version
- **YouTube API setup**: Confirm credentials are configured
- **Steps to reproduce**: Detailed steps
- **Expected behavior**: What should happen
- **Actual behavior**: What actually happens
- **Logs**: Any error messages (remove sensitive data)
- **Playlist size**: Number of videos/playlists affected

### Feature Requests
Please include:
- **Use case**: Why this feature would be useful
- **Implementation ideas**: How it might work
- **Alternatives considered**: Other solutions you've thought of

## 📚 Documentation

- **README.md**: Main project documentation
- **docs/**: Detailed guides and API docs
- **ARCHIVE**: Preserved legacy files

## 🎨 Customization

### Category Configuration
Edit categorization logic in `intelligent_video_analyzer.py`:
- Add new categories
- Modify keyword matching
- Adjust AI prompts for better categorization

### Automation Settings
Customize `youtube_organizer_config.json`:
- Change automation frequency
- Modify category names
- Adjust backup settings

## 🎉 Recognition

Contributors will be recognized in:
- README.md contributors section
- GitHub repository contributors
- Release notes

## 📞 Getting Help

- **Issues**: GitHub Issues for bugs/features
- **Discussions**: GitHub Discussions for questions
- **Documentation**: Check docs/ directory first

---

**Thank you for contributing to YTPlaylist! 📺**