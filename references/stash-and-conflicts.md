# Stash and Conflict Resolution Reference

## Contents
- [Stash commands](#stash-commands)
- [Partial stashing](#partial-stashing)
- [Stash workflows](#stash-workflows)
- [Conflict markers explained](#conflict-markers-explained)
- [Conflict resolution workflow](#conflict-resolution-workflow)
- [Rebase vs merge conflicts](#rebase-vs-merge-conflicts)
- [Merge tools](#merge-tools)

---

## Stash commands

| Command | Effect |
|---------|--------|
| `git stash` | Stash tracked modified and staged files |
| `git stash push -m "description"` | Stash with a description (recommended) |
| `git stash -u` | Include untracked files |
| `git stash -a` | Include untracked and ignored files |
| `git stash list` | Show all stashes with index |
| `git stash show` | Show diff of most recent stash |
| `git stash show -p` | Full patch diff of most recent stash |
| `git stash show stash@{2}` | Show specific stash |
| `git stash pop` | Apply most recent stash and remove it |
| `git stash pop stash@{2}` | Apply specific stash and remove it |
| `git stash apply` | Apply most recent stash, keep in stash list |
| `git stash apply stash@{2}` | Apply specific stash, keep in stash list |
| `git stash drop stash@{0}` | Delete specific stash |
| `git stash clear` | Delete all stashes (irreversible) |
| `git stash branch feature/new-branch` | Create a branch from stash (avoids conflicts) |

**Stash naming convention:** always use `-m` for any stash you intend to keep longer than a few minutes.

---

## Partial stashing

Stash only specific files or hunks, leaving the rest in the working tree.

```bash
# Interactive hunk selection (press ? for help, y/n to include/exclude)
git stash push -p

# Stash specific files only
git stash push -m "auth changes only" -- src/auth.py tests/test_auth.py

# Stash everything except a specific file (stage only what you want to keep)
git add src/important.py
git stash push --keep-index -m "WIP: everything else"
# Now working tree has only unstaged changes; staged file is safe
```

---

## Stash workflows

### Interrupt work to fix an urgent issue

```bash
# Save current WIP
git stash push -m "WIP: refactor auth middleware"

# Switch branches and fix the urgent issue
git switch hotfix/login-crash
# ... make fix ...
git commit -m "fix(auth): prevent crash on empty session"
git switch feature/auth-refactor

# Restore WIP
git stash pop
```

### Move uncommitted work to a new branch

```bash
# You've been working on the wrong branch
git stash push -m "work that belongs on feature/X"
git switch -c feature/X
git stash pop
```

### Avoid pop conflicts: use branch instead

```bash
# If stash pop might conflict with current state
git stash branch feature/stash-recovery stash@{0}
# This creates the branch from the stash's base commit, applies cleanly
```

---

## Conflict markers explained

When a conflict occurs, git inserts markers into the affected file:

```
<<<<<<< HEAD
code from your current branch (what you have)
=======
code from the incoming branch (what's being merged/rebased/cherrypicked)
>>>>>>> feature/incoming-branch
```

In a rebase conflict, the labels are different:

```
<<<<<<< HEAD
code from the upstream (target branch, e.g. main)
=======
code from your commit being replayed
>>>>>>> your commit message here
```

**Three-way merge view** (shows the common ancestor too):

```
<<<<<<< HEAD (current)
your version
||||||| base (common ancestor — visible with merge.conflictstyle=diff3)
original version before either change
=======
incoming version
>>>>>>> feature/branch
```

Enable diff3 style (highly recommended):
```bash
git config --global merge.conflictstyle diff3
```

With diff3, you can see what the original code looked like, making it much easier to understand both sets of changes.

---

## Conflict resolution workflow

### During a merge

```bash
# Start the merge (conflict occurs)
git merge feature/branch

# Find all conflicted files
git status
# Look for: "both modified: path/to/file.py"

# Option 1: Resolve manually
# Edit each conflicted file, remove ALL conflict markers
# Ensure the code is correct and meaningful (not just picking one side)
git add path/to/resolved-file.py

# Option 2: Accept "ours" (current branch) entirely
git checkout --ours path/to/file.py
git add path/to/file.py

# Option 3: Accept "theirs" (incoming branch) entirely
git checkout --theirs path/to/file.py
git add path/to/file.py

# After resolving all conflicts
git commit   # git auto-generates a merge commit message
```

### During a rebase

```bash
# Rebase starts, conflict occurs
git rebase origin/main

# Find conflicted files
git status

# Resolve each conflict (same as merge: edit, then git add)
git add path/to/resolved-file.py

# Continue the rebase (NOT git commit)
git rebase --continue

# Conflicts may occur again for subsequent commits — repeat the process
# Abort if things get too messy
git rebase --abort
```

### During a cherry-pick

```bash
git cherry-pick a1b2c3
# Conflict occurs

git add resolved-file.py
git cherry-pick --continue

# Or abort
git cherry-pick --abort
```

### Verify resolution

After resolving, always verify:
```bash
# Check no markers remain
grep -r "<<<<<<" .
grep -r "=======" .
grep -r ">>>>>>" .

# Run tests
pytest

# Check git status is clean
git status
```

---

## Rebase vs merge conflicts

**Merge conflicts** occur once and produce a single merge commit. The conflict represents both branches' histories meeting.

**Rebase conflicts** may occur multiple times — once per commit being replayed. If you have 5 commits being rebased onto main, you might resolve conflicts 5 separate times.

**Reducing rebase conflict frequency:**
```bash
# Keep your branch up-to-date frequently instead of one big rebase at the end
git fetch origin
git rebase origin/main   # do this daily on long-running branches
```

**Rebase strategy for conflict-heavy situations:**
```bash
# If rebase is producing too many conflicts, try merge temporarily
git merge origin/main   # resolve once
# Then squash + rebase after resolving
git reset --soft origin/main
git commit -m "feat(auth): complete auth refactor"
```

---

## Merge tools

### VS Code (built-in, recommended)

Open a conflicted file and VS Code shows inline diff with Accept buttons. Use the "Source Control" panel to see all conflicted files.

```bash
git config --global merge.tool vscode
git config --global mergetool.vscode.cmd 'code --wait $MERGED'
git mergetool   # opens VS Code for each conflict
```

### vimdiff

```bash
git config --global merge.tool vimdiff
git mergetool
# Navigate: Ctrl+W to switch panes, :diffget LO/BA/RE for local/base/remote
# Save: :wqa
```

### IntelliJ/PyCharm

```bash
git config --global merge.tool intellij
git config --global mergetool.intellij.cmd 'idea merge $LOCAL $REMOTE $BASE $MERGED'
git mergetool
```

### Command-line only (no tool)

```bash
# Show conflict summary
git diff --name-only --diff-filter=U

# Accept all "ours" for an entire file type (careful)
git checkout --ours -- "*.json"
git add "*.json"

# Accept all "theirs" for an entire file type (careful)
git checkout --theirs -- "*.json"
git add "*.json"
```
