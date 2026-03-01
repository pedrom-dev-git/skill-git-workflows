# Versioning and Tags Reference

## Contents
- [Semantic versioning rules](#semantic-versioning-rules)
- [Version bump mapping](#version-bump-mapping)
- [Pre-release versions](#pre-release-versions)
- [Annotated vs lightweight tags](#annotated-vs-lightweight-tags)
- [Tag commands](#tag-commands)
- [Automated versioning](#automated-versioning)

---

## Semantic versioning rules

Format: `MAJOR.MINOR.PATCH[-prerelease][+build]`

Examples: `1.0.0`, `2.3.1`, `1.0.0-alpha.1`, `1.0.0+20231115`

| Component | Meaning | Bump when |
|-----------|---------|----------|
| `MAJOR` | Breaking change | Public API is incompatible with previous version |
| `MINOR` | New feature | Backwards-compatible new functionality |
| `PATCH` | Bug fix | Backwards-compatible bug fix |

**Core rules (Semver 2.0.0):**
1. Once released, a version must not be modified — release a new version
2. Major version zero (`0.x.y`) is for initial development — anything may change
3. `1.0.0` marks the public API definition
4. PATCH increments when backwards-compatible bug fixes are introduced
5. MINOR increments when new backwards-compatible functionality is added; PATCH resets to 0
6. MAJOR increments when incompatible changes are made; MINOR and PATCH reset to 0
7. Pre-release versions have lower precedence: `1.0.0-alpha` < `1.0.0`

**Precedence comparison:**
```
1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-alpha.beta < 1.0.0-beta < 1.0.0-beta.2 < 1.0.0-rc.1 < 1.0.0
```

---

## Version bump mapping

How Conventional Commits map to semver bumps:

| Commit type | Version bump | Example |
|-------------|-------------|---------|
| `BREAKING CHANGE:` footer or `!` | MAJOR | `feat(api)!: remove /v1 endpoints` |
| `feat` | MINOR | `feat(search): add full-text search` |
| `fix` | PATCH | `fix(auth): prevent session expiry crash` |
| `perf` | PATCH | `perf(db): add index on user.email` |
| `refactor`, `docs`, `style`, `test`, `build`, `ci`, `chore` | none | — |

**Multiple commits in a release — highest bump wins:**
```
fix: correct typo         → PATCH
feat: add dark mode       → MINOR (overrides PATCH)
feat(api)!: remove /v1   → MAJOR (overrides MINOR)
```

Result: MAJOR bump even if there were many fix commits.

---

## Pre-release versions

Pre-release identifiers come after the PATCH version, separated by a hyphen.

**Common identifiers:**
```
1.0.0-alpha          # First alpha, not stable
1.0.0-alpha.1        # Second alpha
1.0.0-beta.1         # Beta (feature-complete, may have bugs)
1.0.0-rc.1           # Release candidate (ready, pending final validation)
1.0.0                # Stable release
```

**Build metadata** (informational only, ignored in precedence):
```
1.0.0+20231115       # Build date
1.0.0+sha.a3f4b2c    # Git SHA
1.0.0-rc.1+20231115  # Combined
```

**Tagging pre-releases:**
```bash
git tag -a v2.0.0-rc.1 -m "Release candidate 1 for v2.0.0"
git push origin v2.0.0-rc.1
```

**Distributing pre-releases:**
- npm: `npm publish --tag next` (not `latest`)
- PyPI: `pip install mypackage==2.0.0rc1` (PEP 440 uses `rc` not `rc.`)
- GitHub Releases: check "This is a pre-release" checkbox

---

## Annotated vs lightweight tags

| Feature | Annotated | Lightweight |
|---------|----------|-------------|
| Git object type | Full tag object | Simple reference |
| Tagger name/email | Yes | No |
| Date | Yes | Uses commit date |
| Message | Yes | No |
| GPG signing | Yes | No |
| `git describe` output | Used | Ignored (by default) |
| Appropriate for | Releases | Personal bookmarks, temporary markers |

**Always use annotated tags for releases.** Lightweight tags are pointers, not objects — they lack provenance and are excluded from `git describe` by default.

---

## Tag commands

### Creating tags

```bash
# Annotated tag (use for releases)
git tag -a v1.3.0 -m "Release v1.3.0"

# Annotated tag on a specific commit
git tag -a v1.2.1 a1b2c3 -m "Patch release v1.2.1"

# Lightweight tag (avoid for releases)
git tag v1.3.0-test

# GPG-signed annotated tag
git tag -s v1.3.0 -m "Release v1.3.0"
```

### Listing and inspecting tags

```bash
# List all tags
git tag

# List with annotation messages
git tag -n

# List matching a pattern
git tag -l "v1.*"

# Show tag details (tagger, date, message, commit)
git show v1.3.0

# Sort tags by version (semver-aware)
git tag --sort=version:refname
```

### Pushing tags

```bash
# Push a specific tag
git push origin v1.3.0

# Push all tags (use with care)
git push origin --tags

# Push all annotated tags only
git push origin --follow-tags
```

### Deleting tags

```bash
# Delete locally
git tag -d v1.3.0

# Delete from remote
git push origin --delete v1.3.0
# Or:
git push origin :refs/tags/v1.3.0
```

### Checking out a tag (read-only — creates detached HEAD)

```bash
git checkout v1.3.0
# To work from this point:
git switch -c release/1.3.0-hotfix
```

### describe — nearest tag + commit distance

```bash
git describe                        # e.g. v1.3.0-14-ga3f4b2c
git describe --tags                 # include lightweight tags
git describe --exact-match HEAD     # fails if HEAD is not tagged
```

---

## Automated versioning

### semantic-release (Node.js ecosystem, any language)

```bash
npm install --save-dev semantic-release @semantic-release/git @semantic-release/changelog

# .releaserc.json
{
  "branches": ["main"],
  "plugins": [
    "@semantic-release/commit-analyzer",
    "@semantic-release/release-notes-generator",
    "@semantic-release/changelog",
    "@semantic-release/npm",
    "@semantic-release/git"
  ]
}
```

`semantic-release` reads conventional commits on merge to `main`, determines the version bump, updates `CHANGELOG.md`, creates a GitHub Release, and publishes to npm — fully automated.

### release-please (Google, GitHub Actions)

```yaml
# .github/workflows/release-please.yml
name: Release Please
on:
  push:
    branches: [main]
jobs:
  release-please:
    runs-on: ubuntu-latest
    steps:
      - uses: googleapis/release-please-action@v4
        with:
          release-type: python  # or: node, go, rust, java, simple...
```

Creates a release PR automatically. Merge it to publish the release and tag.

### git-cliff (Rust, fast, flexible)

```bash
pip install git-cliff  # or: cargo install git-cliff

# Generate CHANGELOG.md from all commits
git cliff --output CHANGELOG.md

# Generate for a specific range
git cliff v1.2.0..HEAD --output CHANGELOG.md

# Bump version and tag automatically
git cliff --bump --tag
```

### manual version bump workflow

```bash
# 1. Update version in files
sed -i 's/version = "1.2.0"/version = "1.3.0"/' pyproject.toml

# 2. Commit the version bump
git commit -am "chore(release): bump version to 1.3.0"

# 3. Tag
git tag -a v1.3.0 -m "Release v1.3.0"

# 4. Push commit and tag
git push origin main
git push origin v1.3.0
```
