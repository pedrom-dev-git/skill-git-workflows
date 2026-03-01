# Conventional Commits Reference

## Contents
- [Commit types](#commit-types)
- [Scope syntax](#scope-syntax)
- [Subject rules](#subject-rules)
- [Body and footer format](#body-and-footer-format)
- [Breaking changes](#breaking-changes)
- [Complete examples](#complete-examples)
- [Automation and tooling](#automation-and-tooling)

---

## Commit types

| Type | Purpose | Triggers version bump |
|------|---------|----------------------|
| `feat` | New feature visible to users | MINOR |
| `fix` | Bug fix | PATCH |
| `docs` | Documentation changes only | none |
| `style` | Formatting, whitespace, missing semicolons (no logic) | none |
| `refactor` | Code restructured, no feature or bug change | none |
| `perf` | Performance improvement | PATCH |
| `test` | Add or correct tests | none |
| `build` | Build system, external dependencies | none |
| `ci` | CI configuration (GitHub Actions, GitLab CI, etc.) | none |
| `chore` | Routine maintenance not covered above | none |
| `revert` | Reverts a previous commit | depends on reverted commit |

**Extend with custom types** only when the above do not fit. Document custom types in `CONTRIBUTING.md`.

---

## Scope syntax

Scope is optional but strongly recommended. It names the part of the codebase affected.

```
feat(auth): ...          # authentication module
fix(api): ...            # API layer
docs(readme): ...        # README file
test(payments): ...      # payments test suite
build(docker): ...       # Docker configuration
```

**Scope rules:**
- Lowercase, no spaces — use hyphens if multi-word: `user-profile`, not `user profile`
- Match your project's domain vocabulary consistently
- Use `*` when a change spans multiple modules: `refactor(*): extract shared logger`
- Omit scope for truly global changes: `chore: upgrade all dependencies`

---

## Subject rules

The subject is the first line after `type(scope)!: `.

| Rule | Correct | Wrong |
|------|---------|-------|
| Imperative mood | `add login endpoint` | `added login endpoint` |
| Lowercase start | `fix null pointer in auth` | `Fix null pointer in auth` |
| No trailing period | `update README` | `update README.` |
| Max 72 characters | keep it short | don't write a sentence that describes everything |
| Present tense | `remove deprecated API` | `removes deprecated API` |

Think: "If applied, this commit will **[subject]**."

---

## Body and footer format

```
feat(auth): add OAuth2 login with Google

Implement the OAuth2 authorization code flow using the Google Identity
platform. Tokens are stored in httpOnly cookies with a 1-hour expiry.
Refresh tokens are persisted in the database with AES-256 encryption.

Co-authored-by: Jane Smith <jane@example.com>
Refs: PROJ-142
Fixes #88
```

**Body rules:**
- Separate from subject with a blank line
- Wrap at 72 characters
- Explain WHAT changed and WHY — the diff shows the how
- Use present tense in body as well

**Footer tokens:**
- `Fixes #NNN` / `Closes #NNN` — auto-close GitHub/GitLab issues
- `Refs #NNN` — reference without closing
- `Co-authored-by: Name <email>` — credit co-authors (pair programming)
- `Reviewed-by: Name <email>` — formal review attribution
- `BREAKING CHANGE: description` — document breaking changes

---

## Breaking changes

Two ways to mark a breaking change (use either or both):

**Method 1 — `!` in subject:**
```
feat(api)!: require authentication on all endpoints
```

**Method 2 — `BREAKING CHANGE:` footer:**
```
feat(api): require authentication on all endpoints

BREAKING CHANGE: All API endpoints now require a Bearer token.
Previously, GET endpoints were publicly accessible.
Migrate: add Authorization header to all requests.
```

**Both together (recommended for maximum visibility):**
```
feat(api)!: require authentication on all endpoints

BREAKING CHANGE: All API endpoints now require a Bearer token.
Previously, GET endpoints were publicly accessible.
Migrate: add Authorization header to all requests.

Fixes #200
```

Breaking changes trigger a MAJOR version bump in semantic-release tools.

---

## Complete examples

### Minimal valid commits

```
fix: prevent crash when user list is empty
docs: add installation instructions to README
chore: upgrade pytest from 7.3 to 8.0
test(auth): add unit tests for token expiry logic
ci: add caching for pip dependencies
```

### Feature with body

```
feat(search): add full-text search with Elasticsearch

Replace the existing SQL LIKE search with Elasticsearch to support
fuzzy matching, relevance scoring, and field boosting.

Performance: p99 latency drops from 800ms to 45ms on the product catalogue.

Refs: PROJ-301
```

### Breaking change with migration instructions

```
feat(db)!: migrate from PostgreSQL 13 to PostgreSQL 15

BREAKING CHANGE: The database schema uses pg_trgm extension which must
be enabled manually before migration:
  psql -d mydb -c "CREATE EXTENSION IF NOT EXISTS pg_trgm;"

Run the migration script before deploying:
  python scripts/migrate_pg15.py

Fixes #512
```

### Revert

```
revert: feat(auth): add OAuth2 login with Google

Reverts commit a3f4b2c.

Reason: Google OAuth credentials are not yet approved for production.
Will re-enable in v2.3.0 once credentials are provisioned.
```

---

## Automation and tooling

### Validate messages with the bundled script

```bash
# Interactive validation
python scripts/check_commit_msg.py "feat(auth): add login"

# As commit-msg hook
python scripts/check_commit_msg.py --file "$1" || exit 1
```

### commitlint (Node.js)

```bash
npm install --save-dev @commitlint/cli @commitlint/config-conventional
echo "module.exports = {extends: ['@commitlint/config-conventional']}" > commitlint.config.js
# With Husky:
npx husky add .husky/commit-msg 'npx --no -- commitlint --edit "$1"'
```

### Changelog generation

```bash
# conventional-changelog-cli
npx conventional-changelog-cli -p conventional -i CHANGELOG.md -s

# git-cliff (Rust, fast)
git cliff --output CHANGELOG.md
```

### semantic-release (automated version bumps + publishing)

```bash
npm install --save-dev semantic-release
# Reads conventional commits to determine version bump automatically
# Publishes to npm/GitHub Releases on merge to main
```

Conventional Commits feed directly into `semantic-release`, `git-cliff`, `release-please`, and similar tools to automate changelogs and version bumps without manual intervention.
