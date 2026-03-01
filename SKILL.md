---
name: managing-git-workflows
description: >
  Enforces git best practices across conventional commits, branch naming, PR workflows,
  merge strategies, semantic versioning, git hooks, stash management, conflict resolution,
  and history repair. Use when user asks about "commit message format", "branch naming",
  "squash vs merge vs rebase", "how to undo a commit", "git flow vs trunk-based",
  "semantic versioning", "git hooks setup", ".gitignore", "recover a deleted branch",
  "resolve merge conflict", "interactive rebase", "PR review process", or mentions
  "conventional commits", "semver", "gitignore", or "code review checklist".
license: MIT
metadata:
  version: 1.0.0
  tags: [git, version-control, conventional-commits, branching, code-review]
compatibility: Python 3.8+ (scripts use only stdlib — no pip install required).
---

# Managing Git Workflows

## Quick navigation

| Topic | Summary | Reference |
|-------|---------|-----------|
| Conventional Commits | Types, scopes, breaking changes | [references/conventional-commits.md](references/conventional-commits.md) |
| Branching Strategies | Git Flow vs Trunk-Based, naming conventions | [references/branching-strategies.md](references/branching-strategies.md) |
| PR Workflow | Draft PRs, review cycle, merge strategies | [references/pr-workflow.md](references/pr-workflow.md) |
| Commit Strategies | Rebase, squash, amend, cherry-pick, reset | [references/commit-strategies.md](references/commit-strategies.md) |
| Git Hooks | pre-commit, commit-msg, pre-push examples | [references/git-hooks.md](references/git-hooks.md) |
| Versioning & Tags | Semver, annotated tags, semantic-release | [references/versioning-and-tags.md](references/versioning-and-tags.md) |
| Stash & Conflicts | Stash commands, conflict resolution workflow | [references/stash-and-conflicts.md](references/stash-and-conflicts.md) |
| Troubleshooting | Undo commits, recover branches, reflog | [references/troubleshooting.md](references/troubleshooting.md) |
| Anti-patterns | Red flags to detect and correct | [references/anti-patterns.md](references/anti-patterns.md) |

---

## Conventional commits

Format: `type(scope)!: description`

| Type | When to use |
|------|------------|
| `feat` | New feature visible to users |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting, no logic change |
| `refactor` | Restructure without behaviour change |
| `perf` | Performance improvement |
| `test` | Add or fix tests |
| `build` | Build system, dependencies |
| `ci` | CI configuration |
| `chore` | Maintenance tasks |
| `revert` | Revert a previous commit |

**Rules:**
- Subject line: imperative mood, no period, max 72 chars
- `!` after type/scope signals BREAKING CHANGE
- Body: blank line after subject, wrap at 72 chars
- Footer: `BREAKING CHANGE: description` or `Fixes #123`

**Examples:**
```
feat(auth): add OAuth2 login with Google

fix(api): prevent null pointer on empty response body

feat(payments)!: replace Stripe v2 with Stripe v3

BREAKING CHANGE: PaymentIntent replaces Charge object.
Migrate using the guide in docs/stripe-v3-migration.md.

Fixes #442
```

Validate messages: `python scripts/check_commit_msg.py "feat(auth): add login"`

For full spec with automation tips: [references/conventional-commits.md](references/conventional-commits.md)

---

## Branch naming

| Prefix | Purpose | Example |
|--------|---------|---------|
| `feature/` | New functionality | `feature/user-authentication` |
| `fix/` | Bug fixes | `fix/null-pointer-login` |
| `hotfix/` | Urgent production fix | `hotfix/payment-crash-v1.2.1` |
| `release/` | Release preparation | `release/1.3.0` |
| `chore/` | Maintenance, deps | `chore/upgrade-node-18` |
| `docs/` | Documentation only | `docs/update-api-reference` |
| `refactor/` | Code restructuring | `refactor/extract-auth-module` |
| `experiment/` | Exploratory, may be abandoned | `experiment/graphql-migration` |

**Rules:** lowercase, hyphens only, include ticket ID when applicable (`fix/PROJ-123-login-crash`).

Protected branches: `main`/`master`, `develop`, `release/*` — never commit directly.

For Git Flow vs Trunk-Based diagrams and decision matrix: [references/branching-strategies.md](references/branching-strategies.md)

---

## Merge strategy decision

| Strategy | History | When to use |
|----------|---------|------------|
| **Squash merge** | Linear, one commit per PR | Feature branches into main, noisy commit history |
| **Rebase merge** | Linear, preserves commits | Clean feature branches worth preserving |
| **Merge commit** | Non-linear, preserves topology | Release branches, long-lived integrations |

**Recommended defaults:**
- Feature → main: squash merge
- Release → main: merge commit
- Hotfix → main: merge commit + cherry-pick to develop

For full merge strategy comparison and branch-specific rules: [references/pr-workflow.md](references/pr-workflow.md)

---

## Git Flow vs Trunk-Based

| Criterion | Git Flow | Trunk-Based |
|-----------|---------|-------------|
| Release cadence | Weekly/monthly | Daily/continuous |
| Team size | Any | Any |
| CI/CD maturity | Low–Medium | High |
| Feature flags needed | No | Yes (recommended) |
| Parallel release support | Yes | Complex |
| Onboarding complexity | High | Low |

**Quick test:** If your team deploys more than once per week, Trunk-Based Development is the better fit.

For ASCII diagrams and 6-criteria decision matrix: [references/branching-strategies.md](references/branching-strategies.md)

---

## Semantic versioning

Format: `MAJOR.MINOR.PATCH[-prerelease][+build]`

| Version part | Bump when |
|--------------|----------|
| `MAJOR` | Breaking change (`BREAKING CHANGE:` footer or `!`) |
| `MINOR` | New feature (`feat:`) |
| `PATCH` | Bug fix (`fix:`) |

**Tag commands:**
```bash
# Annotated tag (use for releases — stored as full git object)
git tag -a v1.3.0 -m "Release v1.3.0"
git push origin v1.3.0

# List tags with messages
git tag -n

# Delete a tag locally and remotely
git tag -d v1.3.0
git push origin --delete v1.3.0
```

For pre-release identifiers, build metadata, and semantic-release automation: [references/versioning-and-tags.md](references/versioning-and-tags.md)

---

## Anti-patterns — top 10 red flags

1. `git commit -m "fix"` — no context, no traceability
2. Committing secrets, `.env`, API keys, passwords
3. `git push --force` on shared branches without coordination
4. Committing directly to `main`/`master` in team projects
5. Giant PRs (+1000 lines) impossible to review meaningfully
6. Merge commits from main back into feature branches (use rebase instead)
7. Stale branches left open 30+ days after merge
8. Binary files (images, PDFs, executables) tracked in git without LFS
9. Broken CI committed with "will fix later"
10. `git add .` without reviewing what's staged

For detection strategies and corrective actions: [references/anti-patterns.md](references/anti-patterns.md)

---

## Stash quick reference

```bash
git stash push -m "WIP: auth refactor"   # Save with description
git stash list                            # Show all stashes
git stash pop                             # Apply and remove last stash
git stash apply stash@{2}                # Apply without removing
git stash drop stash@{0}                 # Delete specific stash
git stash push -p                        # Interactive: stash partial changes
```

**Conflict resolution — 3 steps:**
1. `git status` — identify conflicted files (both modified)
2. Open each file, resolve markers (`<<<`, `===`, `>>>`)
3. `git add <file>` → `git commit` (or `git rebase --continue`)

For stash branching, conflict marker explanation, and rebase conflict workflow: [references/stash-and-conflicts.md](references/stash-and-conflicts.md)

---

## Troubleshooting quick table

| Symptom | Command | Reference |
|---------|---------|-----------|
| Undo last commit, keep changes | `git reset --soft HEAD~1` | [troubleshooting.md](references/troubleshooting.md) |
| Undo last commit, discard changes | `git reset --hard HEAD~1` | [troubleshooting.md](references/troubleshooting.md) |
| Recover deleted branch | `git reflog` → `git checkout -b branch SHA` | [troubleshooting.md](references/troubleshooting.md) |
| Detached HEAD | `git switch -c new-branch` | [troubleshooting.md](references/troubleshooting.md) |
| Remove file from last commit | `git reset HEAD~ -- file` + amend | [troubleshooting.md](references/troubleshooting.md) |
| Find which commit broke something | `git bisect start` | [troubleshooting.md](references/troubleshooting.md) |
| Revert a pushed commit safely | `git revert SHA` | [troubleshooting.md](references/troubleshooting.md) |
| Clean untracked files (dry run first) | `git clean -nd` then `git clean -fd` | [troubleshooting.md](references/troubleshooting.md) |

---

## Feature branch workflow checklist

```
Feature Branch Workflow:
- [ ] Create branch from latest main: git switch -c feature/TICKET-description main
- [ ] Make atomic commits using Conventional Commits format
- [ ] Validate commit messages: python scripts/check_commit_msg.py --file .git/COMMIT_EDITMSG
- [ ] Keep branch up to date: git rebase origin/main (not merge)
- [ ] Self-review diff before opening PR: git diff origin/main...HEAD
- [ ] Open PR with description using assets/pr-description-template.md
- [ ] Ensure CI passes before requesting review
- [ ] Address review comments with fixup commits or new commits
- [ ] Squash merge into main when approved
- [ ] Delete remote branch after merge
- [ ] Tag release if this completes a version bump
```

For PR description template: [assets/pr-description-template.md](assets/pr-description-template.md)
For code review checklist: [assets/code-review-checklist.md](assets/code-review-checklist.md)

---

## Scripts usage

### check_commit_msg.py — validate Conventional Commits format

```bash
# Validate a message string directly
python scripts/check_commit_msg.py "feat(auth): add login"

# Validate from a file (use as git hook)
python scripts/check_commit_msg.py --file .git/COMMIT_EDITMSG

# Install as commit-msg hook
cp scripts/check_commit_msg.py .git/hooks/check_commit_msg.py
echo 'python .git/hooks/check_commit_msg.py --file "$1" || exit 1' > .git/hooks/commit-msg
chmod +x .git/hooks/commit-msg
```

Exit codes: `0` valid, `1` invalid, `2` wrong usage.

### generate_gitignore.py — build .gitignore offline

```bash
# List available stacks
python scripts/generate_gitignore.py --list

# Generate for Python project on macOS using VS Code
python scripts/generate_gitignore.py --stacks python macos vscode --output .gitignore

# Preview without writing (dry run)
python scripts/generate_gitignore.py --stacks node docker --dry-run

# Force overwrite existing .gitignore
python scripts/generate_gitignore.py --stacks python --output .gitignore --force
```

Available stacks: `python`, `node`, `java`, `go`, `rust`, `macos`, `windows`, `vscode`, `jetbrains`, `docker`, `terraform`, `secrets`

Exit codes: `0` success, `1` unknown stack or invalid path.

For hook setup examples and Husky/pre-commit framework: [references/git-hooks.md](references/git-hooks.md)
