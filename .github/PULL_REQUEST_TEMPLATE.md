# Pull Request

## What this changes

Describe what this PR does and why. Link any related issues.

Fixes #

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Refactor
- [ ] Documentation
- [ ] Tests
- [ ] Other (describe):

## Testing done

- [ ] `python -m pytest tests/ -v` passes
- [ ] `python src/main.py --dry-run` runs without error
- [ ] If categorization logic changed: `python tests/test_categorizer.py` passes

Describe any manual testing:

## Checklist

- [ ] No credentials or tokens in any changed file
- [ ] No hardcoded paths (using `get_project_paths()`)
- [ ] API calls inside loops account for quota costs
- [ ] Docstrings on any new public functions/classes
- [ ] `CHANGELOG.md` updated if this is a functional change
- [ ] `docs/API.md` updated if any CLI flags or config keys changed

## Notes for reviewer

Anything specific to look at, any known trade-offs, or follow-up work needed.
