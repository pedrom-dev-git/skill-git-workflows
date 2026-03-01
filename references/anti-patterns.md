# Git Anti-patterns Reference

## Contents
- [Commit anti-patterns](#commit-anti-patterns)
- [Branch anti-patterns](#branch-anti-patterns)
- [History rewriting anti-patterns](#history-rewriting-anti-patterns)
- [Merge and workflow anti-patterns](#merge-and-workflow-anti-patterns)
- [Security anti-patterns](#security-anti-patterns)
- [Detection commands](#detection-commands)
- [Corrective actions](#corrective-actions)

---

## Commit anti-patterns

### Meaningless commit messages

**Bad:**
```
fix
wip
asdf
save
update
changes
done
temp
.
x
```

**Why it's bad:** No context, no traceability. Impossible to understand in `git log`, code review, or when debugging months later.

**Fix:** Use Conventional Commits format. Even a minimal `fix: correct null check in auth` is infinitely better than `fix`.

---

### Committing secrets and credentials

**What gets committed:**
- `.env` files containing `DATABASE_URL`, `SECRET_KEY`, API tokens
- SSH private keys (`id_rsa`, `*.pem`, `*.p12`)
- Service account JSON files (`gcp-*.json`, `credentials.json`)
- Hardcoded passwords in source code: `password = "hunter2"`

**Why it's bad:** Once in git history, a secret is compromised — even if you delete the file in a later commit, the original commit is accessible via `git log`, `git show`, or `git reflog`. Anyone who cloned the repo before your deletion has the secret.

**Fix:**
1. Rotate the credential immediately — assume it's compromised
2. Remove from history: `git filter-repo --path secret.env --invert-paths`
3. Add to `.gitignore` before re-creating
4. Use secrets management: environment variables, HashiCorp Vault, AWS Secrets Manager, GitHub Secrets

---

### Giant commits (God commits)

**Signs:**
- 500+ lines changed in a single commit
- Multiple unrelated changes in one commit (refactor + feature + bug fix)
- Commit message requires 3+ bullet points to describe

**Why it's bad:** Impossible to review, cherry-pick, or revert meaningfully. Breaks the atomic commit principle.

**Fix:** Make each commit represent one logical change. `git add -p` for partial staging, `git commit --fixup` for corrections.

---

### Broken commits

Committing code that:
- Fails tests
- Doesn't compile
- Has syntax errors
- Breaks the build

**Why it's bad:** Breaks CI for everyone, makes `git bisect` unreliable, prevents clean rollbacks.

**Fix:** Run tests before committing. Use a `pre-commit` hook to enforce it.

---

### Binary files in git (without LFS)

Tracking large binary files (images, PDFs, compiled executables, datasets) in git:

**Why it's bad:** Binary files don't diff meaningfully, can't be merged, and inflate the repository size permanently. A 10MB file committed and later deleted is still 10MB in the pack file.

**Fix:** Use Git LFS for files over ~1MB, or exclude them from the repository entirely.

```bash
# Check repository size
git count-objects -vH

# Migrate existing binaries to LFS
git lfs migrate import --include="*.png,*.jpg,*.pdf,*.zip"
```

---

## Branch anti-patterns

### Committing directly to main/master

In team projects, committing directly to `main` bypasses:
- Code review
- CI checks
- Branch protection

**Fix:** Always work on a branch and open a PR. Enforce with branch protection rules.

---

### Long-lived feature branches (branch rot)

Branches left open for 30+ days accumulate:
- Stale code (main has moved on)
- Massive merge conflicts when finally closing
- Confusion about whether the work is abandoned

**Fix:**
- Merge or close branches within 1–2 weeks
- Break large features into sequential smaller PRs
- Use feature flags to merge incomplete features to main safely

---

### Poor branch naming

**Bad:**
```
johns-branch
patch-1
test
fix
branch2
new-feature-v3-final
```

**Why it's bad:** Purpose is unclear at a glance. Impossible to filter or understand in `git branch -a`.

---

### Orphaned branches

Merged branches left in the remote long after their PR was closed.

**Fix:**
```bash
# Delete remote branch after merge (GitHub/GitLab do this automatically if configured)
git push origin --delete feature/old-branch

# List merged branches that can be cleaned up
git branch --merged main | grep -v "main\|develop"

# Delete multiple merged local branches at once
git branch --merged main | grep -v "main\|develop" | xargs git branch -d
```

---

## History rewriting anti-patterns

### Force-pushing to shared branches

`git push --force` on `main`, `develop`, or `release/*` rewrites the shared history that other developers have based their work on. Anyone who has fetched will now have a diverged branch.

**Fix:** Never force-push to protected branches. If you must correct history, use `git revert` instead.

---

### Amending pushed commits

Amending a commit that others have fetched creates a diverged history:

```
Original: A — B — C (origin/main)
After amend + force: A — B — C' (origin/main)
                           |
                         C (your colleague's local copy, now orphaned)
```

**Fix:** Only amend commits that are strictly local (not yet pushed). For pushed commits, use `git revert` or add a fixup commit.

---

### Rebasing shared branches

`git rebase origin/main` on `develop` or `main` in a multi-person environment changes commit SHAs for all rebased commits, invalidating everyone's local references.

**Fix:** Rebase only private branches. Use `git merge` for integrating changes on shared branches.

---

## Merge and workflow anti-patterns

### Merge commits from main into feature branches

```bash
# Anti-pattern: pulling main into a feature branch with a merge commit
git merge main   # creates noise in the feature branch history
```

**Fix:** Rebase instead:
```bash
git fetch origin
git rebase origin/main
```

---

### `git add .` without review

Blindly staging all changes without reviewing what's included risks:
- Committing debug code (`console.log`, `print`, breakpoints)
- Committing temporary files
- Committing sensitive data

**Fix:**
```bash
git diff --staged   # review before committing
git add -p          # interactive staging, review each hunk
```

---

### Merge conflicts resolved by always taking "ours" or "theirs"

Reflexively accepting one side without understanding the conflict loses changes and introduces bugs.

**Fix:** Understand both sides. Read the conflict markers. Consult the commit history (`git log -p <file>`) to understand intent. When unsure, ask the author of the conflicting code.

---

### CI-breaking commits with "will fix later"

Committing broken code to a shared branch and leaving a comment:
```
# TODO: fix this test
# CI broken, investigate tomorrow
```

**Fix:** Never commit broken code to shared branches. Use `git stash` or a draft PR on a private branch if you need to save progress.

---

## Security anti-patterns

### Trusting `--no-verify`

```bash
git commit --no-verify   # bypasses ALL pre-commit hooks
```

Pre-commit hooks exist to catch security issues, lint errors, and bad commit messages. Bypassing them "just this once" is how secrets get committed.

**Policy:** Treat `--no-verify` as a red flag in code review and CI audit logs.

---

### Public forks of private repositories with secrets

Forking a private repo that contains secrets makes those secrets accessible to anyone with access to the fork.

**Fix:** Scrub secrets from history before making a repository public. Use `git filter-repo`. Rotate all credentials regardless.

---

### .gitignore as the sole secret protection

`.gitignore` prevents git from tracking files, but it does NOT protect:
- Files already committed before being added to `.gitignore`
- Files added with `git add -f` (force)
- Files that are tracked and then added to `.gitignore` (already in history)

**Fix:** Use `.gitignore` as the first line of defense, but also use a pre-commit hook that detects secret patterns.

---

## Detection commands

```bash
# Find large files in history
git rev-list --all --objects | sort -k2 | git cat-file --batch-check | sort -k3 -n | tail -20

# Find commits with potentially dangerous patterns (staged only)
git diff --cached | grep -iE "(password|secret|api_key|private_key)\s*="

# Find all files matching a pattern across all history
git log --all --full-history -- "*.pem" "*.key" "*.env"

# List branches not merged into main (potential branch rot)
git branch -r --no-merged main

# Show branches and their last commit date
git for-each-ref --sort=-committerdate refs/heads/ --format="%(committerdate:short) %(refname:short)"

# Find commits with no ticket reference (if your team requires them)
git log --oneline | grep -vE "\[?[A-Z]+-[0-9]+\]?"
```

---

## Corrective actions

| Anti-pattern detected | Corrective action |
|-----------------------|-------------------|
| Committed secret | Rotate immediately, use `git filter-repo` to remove from history |
| Giant commit on private branch | Interactive rebase to split: `git rebase -i HEAD~N` |
| Broken CI committed | `git revert SHA` or `git reset HEAD~1` + fix |
| Binary files committed | Add to `.gitignore`, add to `.gitattributes` for LFS, remove from history |
| Orphaned remote branches | `git push origin --delete branch-name` |
| Long-lived branch | Rebase onto main, split into smaller PRs, or close with explanation |
| Direct commit to main | `git revert SHA`, add branch protection, audit access |
| `--no-verify` abuse | Audit hooks configuration, enforce in CI, add team policy |
