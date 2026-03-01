# Branching Strategies Reference

## Contents
- [Branch naming conventions](#branch-naming-conventions)
- [Protected branches](#protected-branches)
- [Git Flow](#git-flow)
- [Trunk-Based Development](#trunk-based-development)
- [Decision matrix](#decision-matrix)

---

## Branch naming conventions

| Prefix | Purpose | Lifetime | Example |
|--------|---------|----------|---------|
| `feature/` | New functionality | Short-lived | `feature/user-auth` |
| `fix/` | Bug fixes (non-urgent) | Short-lived | `fix/PROJ-42-null-login` |
| `hotfix/` | Urgent production fixes | Very short | `hotfix/payment-crash-v1.2.1` |
| `release/` | Release preparation | Medium | `release/2.1.0` |
| `chore/` | Maintenance, deps, config | Short-lived | `chore/upgrade-node-20` |
| `docs/` | Documentation only | Short-lived | `docs/update-api-reference` |
| `refactor/` | Code restructuring | Short-lived | `refactor/extract-auth-module` |
| `experiment/` | Exploratory, may be discarded | Variable | `experiment/graphql-migration` |
| `ci/` | CI/CD pipeline changes | Short-lived | `ci/add-docker-build-cache` |

**Naming rules:**
- All lowercase — never `Feature/UserAuth` or `FEATURE_USER_AUTH`
- Hyphens only — no underscores, no spaces, no dots
- Include ticket ID when your team uses one: `fix/PROJ-123-login-crash`
- Keep names descriptive but concise (4–6 words max)
- Never use personal names: `fix/johns-branch` obscures purpose

---

## Protected branches

Configure these branches as protected in GitHub/GitLab to prevent accidental direct commits and force-pushes:

| Branch | Protection rules |
|--------|----------------|
| `main` / `master` | Require PR, require CI pass, no direct push, no force push |
| `develop` | Require PR, require CI pass |
| `release/*` | Require PR, restrict who can push |

**GitHub branch protection via CLI:**
```bash
gh api repos/{owner}/{repo}/branches/main/protection \
  --method PUT \
  --field required_status_checks='{"strict":true,"contexts":["ci/test"]}' \
  --field enforce_admins=true \
  --field required_pull_request_reviews='{"required_approving_review_count":1}' \
  --field restrictions=null
```

---

## Git Flow

Git Flow uses multiple long-lived branches to manage parallel release cycles.

```
main ─────────────────────────────────────────────────────── (production)
  │                        │                    │
  │   tag v1.0.0           │   tag v1.1.0       │   tag v1.2.0
  │                        │                    │
develop ──────────────────────────────────────────────────── (integration)
  │           │      │           │
  │           │      └─ fix/bug ─┘
  │           │
  └─ feature/A ──────┘
  └─ feature/B ─────────────────┘
  │
  └─ release/1.1.0 ────────────┘ (bugfixes only during release prep)
  │
  └─ hotfix/critical ──┘ (branches from main, merges to main + develop)
```

**Key branches:**
- `main` — production-ready code, tagged at every release
- `develop` — integration branch, always deployable
- `feature/*` — branch from develop, merge back to develop
- `release/*` — branch from develop for release prep; merge to main + develop
- `hotfix/*` — branch from main for urgent fixes; merge to main + develop

**Workflow:**
```bash
# Start a feature
git switch -c feature/user-auth develop

# Finish a feature
git switch develop
git merge --no-ff feature/user-auth
git branch -d feature/user-auth

# Start a release
git switch -c release/1.1.0 develop

# Finish a release
git switch main
git merge --no-ff release/1.1.0
git tag -a v1.1.0 -m "Release 1.1.0"
git switch develop
git merge --no-ff release/1.1.0
git branch -d release/1.1.0

# Hotfix
git switch -c hotfix/crash-fix main
# ... fix the bug ...
git switch main
git merge --no-ff hotfix/crash-fix
git tag -a v1.1.1
git switch develop
git merge --no-ff hotfix/crash-fix
git branch -d hotfix/crash-fix
```

**When Git Flow works well:**
- Explicit release scheduling (weekly/monthly cycles)
- Multiple supported versions in production simultaneously
- Large teams with distinct release management roles
- Projects with compliance or approval gates between stages

**Downsides:**
- High branch overhead — developers manage many simultaneous branches
- Merge complexity grows with team size
- Slows down delivery cadence
- Difficult to implement true CI/CD

---

## Trunk-Based Development

Everyone commits to a single trunk (`main`) or very short-lived branches (less than 2 days). Releases are cut from main using tags or release branches that diverge only at release time.

```
main ───●───●───●───●───●───●───●───●───●───●─── (continuous delivery)
        │           │           │
      v1.0        v1.1        v1.2
        │
        └─ feature/short (< 2 days, then deleted after PR)
```

**Workflow:**
```bash
# Create a short-lived branch
git switch -c feature/add-login main

# Keep up to date (rebase, not merge)
git fetch origin
git rebase origin/main

# Open PR, get reviewed, squash merge within 1–2 days
gh pr create --title "feat(auth): add login"

# After merge — clean up
git switch main
git pull
git branch -d feature/add-login
```

**Feature flags** allow merging incomplete features to main without exposing them:
```python
if feature_flags.is_enabled("new-login-flow", user):
    return new_login_flow()
return legacy_login_flow()
```

**When Trunk-Based works well:**
- Continuous deployment pipelines (daily+ releases)
- High CI/CD maturity with fast, comprehensive test suites
- Teams that can use feature flags effectively
- Microservices with independent deployment cadences
- Smaller teams (less coordination overhead)

**Requires:**
- High test coverage (catches regressions quickly on trunk)
- Fast CI (under 10 minutes to merge unblocks flow)
- Feature flag system for incomplete work
- Strong code review culture despite short branch lifetimes

---

## Decision matrix

Rate your project on these 6 criteria:

| Criterion | Git Flow | Trunk-Based |
|-----------|---------|-------------|
| Release cadence | Weekly or slower | Daily or faster |
| CI/CD maturity | Low to medium | High (fast tests, auto-deploy) |
| Feature flags available | Not needed | Recommended |
| Parallel release support | Built-in | Requires release branches |
| Team coordination overhead | High (many branches) | Low (one trunk) |
| Compliance/approval gates | Easy to enforce | Requires process discipline |

**Quick decision rule:**
- Deploy daily? → Trunk-Based
- Need parallel support for v1 and v2 simultaneously? → Git Flow
- Starting a new project with CI from day one? → Trunk-Based
- Existing legacy project with infrequent releases? → Git Flow

**Hybrid approach** (common at mid-size companies):
- Use short-lived feature branches (1–3 days) that merge to `main`
- Cut a `release/X.Y.Z` branch from `main` when ready to ship
- Hotfixes go to `release/X.Y.Z` and get cherry-picked to `main`
- No long-lived `develop` branch
