# Git Troubleshooting Reference

## Contents
- [Undo commits](#undo-commits)
- [Recover deleted branches](#recover-deleted-branches)
- [Detached HEAD state](#detached-head-state)
- [Remove files from history](#remove-files-from-history)
- [Force push safely](#force-push-safely)
- [Find what broke with git bisect](#find-what-broke-with-git-bisect)
- [Reflog — the safety net](#reflog---the-safety-net)
- [Clean untracked files](#clean-untracked-files)
- [Undo a merge](#undo-a-merge)
- [Fix diverged branches](#fix-diverged-branches)
- [Recover a lost stash](#recover-a-lost-stash)
- [Emergency reference](#emergency-reference)

---

## Undo commits

### Undo last commit — keep changes staged (safest)

```bash
git reset --soft HEAD~1
# Changes are staged and ready to recommit
```

### Undo last commit — keep changes but unstage them

```bash
git reset HEAD~1
# or: git reset --mixed HEAD~1
# Changes are in working tree, unstaged
```

### Undo last commit — discard all changes (DESTRUCTIVE)

```bash
git reset --hard HEAD~1
# All changes from the commit are permanently lost
# Use only when you are certain you don't want those changes
```

### Undo a specific commit (safe for shared branches)

```bash
git revert a1b2c3
# Creates a new commit that undoes the changes
# History is preserved — safe to push to shared branches
```

### Remove the last N commits

```bash
git reset --soft HEAD~3   # keep changes staged
git reset --hard HEAD~3   # discard all changes
```

### Undo a pushed commit on a private branch

```bash
git reset --hard HEAD~1
git push --force-with-lease origin feature/branch
```

---

## Recover deleted branches

### Method 1 — reflog (works within ~90 days)

```bash
# Find the SHA of the tip of the deleted branch
git reflog

# Look for: HEAD@{N}: checkout: moving from deleted-branch to ...
# Or: HEAD@{N}: commit: last commit message on that branch

# Recreate the branch from that SHA
git switch -c recovered-branch a1b2c3sha
```

### Method 2 — grep reflog for branch name

```bash
git reflog | grep "deleted-branch-name"
# Find the last commit SHA before it was deleted
git switch -c recovered-branch a1b2c3sha
```

### Method 3 — ORIG_HEAD after accidental merge --no-ff delete

```bash
git switch -c recovered-branch ORIG_HEAD
```

### Method 4 — fetch from remote (if pushed)

```bash
git fetch origin
git switch -c recovered-branch origin/deleted-branch
```

---

## Detached HEAD state

Detached HEAD means HEAD points directly to a commit instead of a branch. Changes made in this state will be lost unless saved to a branch.

```bash
# Symptoms:
# git status shows: HEAD detached at a1b2c3
# git log shows commits but no branch name

# Save your work to a new branch
git switch -c my-new-branch

# Or discard and return to main
git switch main
```

**Common causes:**
- `git checkout v1.3.0` (checking out a tag)
- `git checkout a1b2c3` (checking out a specific commit)
- Rebase left HEAD detached after abort

---

## Remove files from history

### Remove a file from the last commit only

```bash
git reset HEAD~ -- path/to/secret.env
git commit --amend --no-edit
git push --force-with-lease origin branch-name
```

### Remove a file from all history (nuclear option)

```bash
# git-filter-repo (recommended, fast)
pip install git-filter-repo
git filter-repo --path path/to/secret.env --invert-paths

# BFG Repo Cleaner (Java, simpler for common cases)
java -jar bfg.jar --delete-files secret.env .
git reflog expire --expire=now --all
git gc --prune=now --aggressive
git push --force --all
```

**Important after removing secrets:**
1. Rotate the compromised credentials immediately — assume they are compromised
2. Force-push to all branches, not just main
3. Ask all collaborators to re-clone (their local copies still have the file)
4. Check if the file was cached by GitHub/GitLab (contact support if sensitive)

---

## Force push safely

```bash
# --force-with-lease: aborts if remote has commits you haven't fetched
# Use this instead of --force whenever possible
git push --force-with-lease origin feature/branch

# --force: overwrites remote regardless — use only as a last resort
git push --force origin feature/branch

# Protect against force-push on main (GitHub)
# Settings > Branches > Branch protection rules > Restrict force pushes
```

**Communicate before force-pushing shared branches:**
- Announce in Slack/Teams: "I'm force-pushing feature/X — please fetch after this"
- Never force-push to `main`, `develop`, or `release/*` in team projects

---

## Find what broke with git bisect

`git bisect` performs a binary search through commit history to find which commit introduced a bug.

```bash
# Start bisect
git bisect start

# Mark current commit as bad (has the bug)
git bisect bad

# Mark a known-good commit (before the bug existed)
git bisect good v1.2.0
# or: git bisect good a1b2c3sha

# Git checks out the midpoint commit — run your test
python -m pytest tests/test_feature.py

# Tell git the result
git bisect good    # this commit does NOT have the bug
git bisect bad     # this commit DOES have the bug

# Repeat until git says: "a1b2c3 is the first bad commit"

# End bisect (returns to original HEAD)
git bisect reset
```

**Automate bisect with a test script:**
```bash
git bisect start
git bisect bad HEAD
git bisect good v1.2.0
git bisect run python -m pytest tests/test_feature.py -x -q
# -x stops on first failure; exit code 0=good, non-zero=bad
git bisect reset
```

---

## Reflog — the safety net

The reflog records every time HEAD moves, including resets, rebases, and checkouts. Git keeps reflog entries for 90 days by default.

```bash
# Show reflog for HEAD
git reflog

# Show reflog for a specific branch
git reflog show main

# Show with dates
git reflog --date=iso

# Recover to a specific reflog entry
git reset --hard HEAD@{5}
git switch -c recovered HEAD@{5}
```

**Common recovery pattern:**
```bash
# "I just ran git reset --hard and lost my work"
git reflog           # find HEAD@{1} = the commit before the reset
git reset --hard HEAD@{1}  # recover it
```

---

## Clean untracked files

```bash
# Always dry-run first to see what will be deleted
git clean -nd

# Delete untracked files (not directories)
git clean -f

# Delete untracked files and directories
git clean -fd

# Delete ignored files too (careful — includes build outputs and caches)
git clean -fdx

# Interactive mode
git clean -i
```

---

## Undo a merge

### Undo a merge that hasn't been pushed

```bash
# Using ORIG_HEAD (git saves the pre-merge state automatically)
git reset --hard ORIG_HEAD

# Or reset to before the merge
git reset --hard HEAD~1   # if merge commit is the last commit
```

### Undo a pushed merge commit (safe — adds new commit)

```bash
git revert -m 1 merge-commit-sha
# -m 1 specifies which parent is the mainline (1 = the branch you merged INTO)
git push origin main
```

### Re-merge after reverting a revert

If you reverted a merge and now want to re-merge the branch, you must first revert the revert commit — otherwise git thinks the branch's changes are already present:

```bash
git revert revert-commit-sha   # revert the revert
git push origin main
# Now re-merge the branch
```

---

## Fix diverged branches

When your local branch and the remote have diverged (both have commits the other lacks):

```bash
# See the divergence
git log HEAD..origin/main --oneline  # commits on remote not in local
git log origin/main..HEAD --oneline  # commits in local not on remote

# Option 1: Rebase local onto remote (cleaner history)
git pull --rebase origin main
# Resolve any conflicts, then: git rebase --continue

# Option 2: Merge (creates a merge commit)
git pull origin main

# Option 3: Discard local commits (fetch remote state)
git fetch origin
git reset --hard origin/main  # DESTRUCTIVE — local commits are lost
```

---

## Recover a lost stash

Git stash objects remain in the git object store even after `git stash drop`:

```bash
# Find dangling stash-like objects
git fsck --unreachable | grep commit

# Show each one
git show sha1
git show sha2

# Restore a lost stash
git switch -c recovered-stash sha-of-stash-commit
```

---

## Emergency reference

| Problem | Command |
|---------|---------|
| Undo last commit (keep files) | `git reset HEAD~1` |
| Undo last commit (discard files) | `git reset --hard HEAD~1` |
| Recover from reset --hard | `git reset --hard HEAD@{1}` |
| Recover deleted branch | `git reflog` → `git switch -c name SHA` |
| Detached HEAD, save work | `git switch -c new-branch` |
| Remove file from last commit | `git reset HEAD~ -- file && git commit --amend --no-edit` |
| Find commit that broke things | `git bisect start && git bisect bad && git bisect good TAG` |
| Undo pushed commit safely | `git revert SHA && git push` |
| Force push safely | `git push --force-with-lease origin branch` |
| Abort a rebase | `git rebase --abort` |
| Abort a merge | `git merge --abort` |
| List all stashes | `git stash list` |
| See what changed | `git diff HEAD~1 HEAD` |
