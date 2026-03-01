# Commit Strategies Reference

## Contents
- [Interactive rebase](#interactive-rebase)
- [Squash commits](#squash-commits)
- [Amend last commit](#amend-last-commit)
- [Fixup commits](#fixup-commits)
- [Cherry-pick](#cherry-pick)
- [Revert](#revert)
- [Reset modes](#reset-modes)
- [When to rewrite history](#when-to-rewrite-history)

---

## Interactive rebase

Interactive rebase lets you edit, reorder, squash, or drop commits before sharing them.

```bash
# Rebase last N commits
git rebase -i HEAD~N

# Rebase from where branch diverged from main
git rebase -i origin/main
```

**Rebase editor commands:**

| Command | Shortcut | Effect |
|---------|---------|--------|
| `pick` | `p` | Keep commit as-is |
| `reword` | `r` | Keep commit, edit message |
| `edit` | `e` | Pause to amend commit contents |
| `squash` | `s` | Merge into previous commit, combine messages |
| `fixup` | `f` | Merge into previous commit, discard this message |
| `drop` | `d` | Remove commit entirely |
| `exec` | `x` | Run shell command after this commit |
| `break` | `b` | Pause rebase (resume with `git rebase --continue`) |

**Example — clean up 4 WIP commits before PR:**
```
# Before:
pick a1b2c3 feat(auth): scaffold login
pick d4e5f6 WIP: add validation
pick g7h8i9 fix typo
pick j0k1l2 finally works

# After editing:
pick a1b2c3 feat(auth): scaffold login
squash d4e5f6 WIP: add validation
fixup g7h8i9 fix typo
reword j0k1l2 finally works   # -> edit to: "add form validation and error handling"
```

**Abort if things go wrong:**
```bash
git rebase --abort
```

**Continue after resolving conflicts:**
```bash
git add <resolved-file>
git rebase --continue
```

---

## Squash commits

Squash collapses multiple commits into one. Two main approaches:

**Option 1 — Interactive rebase:**
```bash
git rebase -i HEAD~5   # mark all but first as 'squash' or 'fixup'
```

**Option 2 — Soft reset + new commit:**
```bash
git reset --soft origin/main
git commit -m "feat(auth): add OAuth2 login"
```

This is simpler for squashing an entire branch into one commit.

**When to squash:**
- WIP commits (`"save"`, `"wip"`, `"fix test"`) before opening a PR
- The PR represents a single logical unit (one feature, one fix)
- Team uses squash-merge strategy (squashing happens at merge time anyway)

**When NOT to squash:**
- Commits tell a meaningful story individually (`refactor`, then `feat`, then `test`)
- You've already pushed and others have based work on the commits
- The branch is long-lived and rewriting would cause problems

---

## Amend last commit

Amend rewrites the most recent commit. Use only before pushing.

```bash
# Edit message only
git commit --amend -m "feat(auth): add OAuth2 login with Google"

# Add forgotten changes to last commit
git add forgotten-file.py
git commit --amend --no-edit

# Edit both content and message
git add more-changes.py
git commit --amend
```

**After amending, push requires force:**
```bash
git push --force-with-lease origin feature/auth   # safer than --force
```

Only amend commits that have NOT been pushed to a shared branch.

---

## Fixup commits

Fixup commits are a workflow pattern for marking commits as corrections to earlier commits, then auto-squashing them during rebase.

```bash
# Stage the correction
git add fixed-file.py

# Create fixup commit targeting an earlier commit
git commit --fixup a1b2c3   # SHA of the commit being fixed

# Auto-squash during rebase (fixup commits disappear automatically)
git rebase -i --autosquash origin/main
```

Git names the fixup commit `fixup! original subject line` and places it immediately after the target commit in the rebase editor with `fixup` already selected.

**Workflow tip:** Configure `git` to always autosquash:
```bash
git config --global rebase.autosquash true
```

---

## Cherry-pick

Cherry-pick applies a commit from another branch into the current branch.

```bash
# Apply a single commit
git cherry-pick a1b2c3

# Apply a range of commits
git cherry-pick a1b2c3..d4e5f6   # exclusive of a1b2c3
git cherry-pick a1b2c3^..d4e5f6  # inclusive of a1b2c3

# Cherry-pick without committing (stage only)
git cherry-pick -n a1b2c3

# Continue after resolving conflicts
git add resolved-file.py
git cherry-pick --continue

# Abort cherry-pick
git cherry-pick --abort
```

**Common use cases:**
- Apply a hotfix from `hotfix/branch` to both `main` and `develop`
- Backport a fix from `main` to a `release/1.x` maintenance branch
- Move a commit that was accidentally made on the wrong branch

**Avoid cherry-picking regularly** — it creates duplicate commits with different SHAs. If you find yourself cherry-picking the same fix repeatedly, reconsider your branching strategy.

---

## Revert

Revert creates a new commit that undoes the changes from a previous commit. Safe for shared branches because it adds to history rather than rewriting it.

```bash
# Revert a single commit
git revert a1b2c3

# Revert without auto-committing (stage only)
git revert -n a1b2c3

# Revert a merge commit (specify which parent to keep)
git revert -m 1 merge-sha   # -m 1 = keep the main branch parent

# Revert a range
git revert a1b2c3..d4e5f6
```

**Revert vs reset:**
- `revert` — safe on shared branches, adds a new commit, history is preserved
- `reset` — rewrites history, only safe on private/local-only branches

---

## Reset modes

`git reset` moves HEAD (and optionally the index and working tree) to a different commit.

| Mode | HEAD | Index (staged) | Working tree | Use when |
|------|------|---------------|-------------|---------|
| `--soft` | Moves | Unchanged | Unchanged | Undo commit, keep staged changes ready to recommit |
| `--mixed` (default) | Moves | Cleared | Unchanged | Undo commit and unstage, but keep file changes |
| `--hard` | Moves | Cleared | Cleared | Discard everything — files are reverted too |

```bash
# Undo last commit, keep changes staged
git reset --soft HEAD~1

# Undo last commit, unstage changes (keep files)
git reset HEAD~1

# Undo last commit, discard all changes (DESTRUCTIVE)
git reset --hard HEAD~1

# Unstage a specific file (doesn't touch working tree)
git reset HEAD -- path/to/file.py

# Reset branch to match remote (DESTRUCTIVE — discards local commits)
git reset --hard origin/main
```

**Warning:** `--hard` permanently discards working tree changes. Use `git stash` first if unsure.

---

## When to rewrite history

**Safe to rewrite (private branch, not yet pushed or reviewed):**
- Squash WIP commits before opening a PR
- Amend last commit to fix a typo or forgot file
- Interactive rebase to reorder or clean up commits
- Drop accidental commits (secrets, debug code)

**Never rewrite (shared branch, already reviewed/pushed):**
- Commits others have based work on
- `main`, `develop`, `release/*` branches
- After a PR has been reviewed (use fixup commits instead)
- Any commit tagged with a release version

**Force-push with care:**
```bash
# Safer than --force: fails if remote has been updated since you last fetched
git push --force-with-lease origin feature/branch

# Only after warning teammates — never on shared branches
git push --force origin feature/branch  # avoid this form
```
