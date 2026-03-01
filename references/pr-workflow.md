# Pull Request Workflow Reference

## Contents
- [PR size guidelines](#pr-size-guidelines)
- [Draft PRs](#draft-prs)
- [PR description template](#pr-description-template)
- [Review cycle](#review-cycle)
- [Merge strategies by branch type](#merge-strategies-by-branch-type)
- [GitHub CLI commands](#github-cli-commands)
- [GitLab CLI commands](#gitlab-cli-commands)

---

## PR size guidelines

| Size | Lines changed | Review time | Approval rate |
|------|--------------|-------------|---------------|
| XS | 1–50 | Minutes | Very high |
| S | 51–200 | 30 min | High |
| M | 201–500 | 1–2 hours | Moderate |
| L | 501–1000 | Half day | Low — consider splitting |
| XL | 1000+ | Full day+ | Very low — split required |

**Target size: Small (S) to Medium (M).**

Signs a PR is too large:
- Reviewer asks "can you split this?"
- Description needs multiple paragraphs per section
- Diff spans more than 10 files of business logic
- PR is open for more than 3 days without merging

How to split a large PR:
1. Extract pure refactoring into a preparatory PR
2. Add feature behind a feature flag in a smaller PR
3. Split by layer: data layer PR, service layer PR, API PR

---

## Draft PRs

Open a PR as Draft when:
- Work is not ready for review but you want CI feedback
- You want early architectural feedback
- You're unblocked on part of the work but not all of it
- You need to collaborate asynchronously on a WIP branch

```bash
# GitHub CLI
gh pr create --draft --title "feat(auth): add OAuth2 login" --body "WIP: OAuth flow working, tests pending"

# Convert to ready when done
gh pr ready
```

**Draft PR conventions:**
- Prefix title with `[WIP]` or `Draft:` if your tool doesn't support draft state
- Never request reviews on a draft
- Run CI on drafts — it catches issues early at zero review cost
- Convert to ready-for-review only when all checklist items pass

---

## PR description template

Use `assets/pr-description-template.md` as your starting point. Key sections:

**Summary:** 2–3 sentences explaining what changed and why (not how).

**Type of change:** checkbox list: `[ ] Bug fix`, `[ ] New feature`, `[ ] Breaking change`, `[ ] Refactoring`, `[ ] Documentation`

**Related issues:** `Fixes #123`, `Refs #456`

**How to test:** step-by-step reproduction or test commands:
```
1. Run: python -m pytest tests/test_auth.py -v
2. Start server: uvicorn app:app --reload
3. Navigate to /login and verify Google OAuth button appears
```

**Checklist:**
```
- [ ] Tests added or updated
- [ ] Documentation updated if API changed
- [ ] No secrets committed (run: git diff --name-only | xargs grep -l 'password\|secret\|token')
- [ ] CI passes
- [ ] Self-reviewed the diff
```

---

## Review cycle

### For authors

1. **Self-review first** — `git diff origin/main...HEAD` before opening PR
2. **Open PR** — use the description template, link related issues
3. **CI must pass** before requesting review — don't waste reviewers' time on red CI
4. **Respond to comments** within 24 hours in async teams
5. **Mark resolved** — don't leave reviewer comments dangling after addressing them
6. **Don't force-push** after review has started — use new commits instead
7. **Squash only at merge** — keep fixup commits visible during review

### For reviewers

**Review within:** 4 hours for S/XS, 1 day for M, 2 days for L.

**Review levels (leave your level explicit):**
- `nit:` — cosmetic, author's discretion
- `suggestion:` — improvement, not blocking
- `question:` — clarifying, not blocking
- `blocking:` — must be resolved before merge

**Review checklist:** see `assets/code-review-checklist.md`

**Approve only when:**
- All blocking comments are resolved
- CI passes
- You understand the change well enough to debug it in production

---

## Merge strategies by branch type

| Branch type | Target | Strategy | Why |
|------------|--------|---------|-----|
| `feature/*` → `main` | main | Squash merge | Clean linear history; PR = one commit |
| `feature/*` → `develop` | develop | Squash merge | Same rationale |
| `fix/*` → `main` | main | Squash merge | Atomic fix |
| `release/*` → `main` | main | Merge commit | Preserve release topology for auditing |
| `hotfix/*` → `main` | main | Merge commit | Preserve emergency fix lineage |
| `hotfix/*` → `develop` | develop | Cherry-pick | Apply same fix without merge commit noise |

**Squash merge via GitHub CLI:**
```bash
gh pr merge --squash --delete-branch
```

**Merge commit via GitHub CLI:**
```bash
gh pr merge --merge --delete-branch
```

**Rebase merge** (linear history, preserves individual commits):
```bash
gh pr merge --rebase --delete-branch
```

Use rebase merge when: the feature branch has clean, atomic commits that add value individually to the history, and the team wants to preserve them without a merge commit bubble.

---

## GitHub CLI commands

```bash
# Create PR
gh pr create --title "feat(auth): add login" --body "$(cat assets/pr-description-template.md)"

# Create draft PR
gh pr create --draft --title "WIP: feat(auth): add login"

# List open PRs
gh pr list

# View PR details
gh pr view 42

# Check PR status / CI
gh pr checks 42

# Request review
gh pr edit 42 --add-reviewer username1,username2

# Approve a PR
gh pr review 42 --approve

# Request changes
gh pr review 42 --request-changes --body "Please add tests for the error case."

# Merge with squash
gh pr merge 42 --squash --delete-branch

# Close without merging
gh pr close 42
```

---

## GitLab CLI commands

```bash
# Create MR
glab mr create --title "feat(auth): add login" --description "$(cat assets/pr-description-template.md)"

# Create draft MR
glab mr create --draft --title "Draft: feat(auth): add login"

# List open MRs
glab mr list

# View MR details
glab mr view 42

# Approve an MR
glab mr approve 42

# Merge
glab mr merge 42 --squash --remove-source-branch

# Check CI pipeline status
glab ci status
```
