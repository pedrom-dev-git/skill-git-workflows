# Git Hooks Reference

## Contents
- [Hook types and triggers](#hook-types-and-triggers)
- [Manual hook setup](#manual-hook-setup)
- [pre-commit hook examples](#pre-commit-hook-examples)
- [commit-msg hook examples](#commit-msg-hook-examples)
- [pre-push hook examples](#pre-push-hook-examples)
- [Husky (Node.js)](#husky-nodejs)
- [pre-commit framework (Python/any)](#pre-commit-framework-pythonany)
- [Sharing hooks with the team](#sharing-hooks-with-the-team)

---

## Hook types and triggers

| Hook | Trigger | Can abort | Common uses |
|------|---------|----------|-------------|
| `pre-commit` | Before commit message is entered | Yes | Lint, format, run fast tests |
| `prepare-commit-msg` | After default message created, before editor | Yes | Inject branch name into message |
| `commit-msg` | After message is entered | Yes | Validate message format |
| `post-commit` | After commit completes | No | Notifications, logging |
| `pre-rebase` | Before rebase starts | Yes | Prevent rebase on protected branches |
| `post-rewrite` | After amend or rebase | No | Update references |
| `pre-push` | Before push to remote | Yes | Run full test suite, prevent force push to main |
| `post-merge` | After merge completes | No | Install dependencies if lock file changed |
| `post-checkout` | After checkout | No | Switch environment files, install deps |

Hooks are shell scripts (or any executable) in `.git/hooks/`. They run locally and are not committed with the repository by default.

---

## Manual hook setup

All hooks live in `.git/hooks/`. Create, edit, and mark as executable:

```bash
# Create a hook file
touch .git/hooks/commit-msg
chmod +x .git/hooks/commit-msg

# Or copy a template
cp .git/hooks/commit-msg.sample .git/hooks/commit-msg
```

A hook exits with status 0 to allow the operation, or non-zero to abort it.

---

## pre-commit hook examples

### Lint and format check

```bash
#!/usr/bin/env bash
# .git/hooks/pre-commit

set -e

echo "Running pre-commit checks..."

# Python: ruff lint
if command -v ruff &> /dev/null; then
    ruff check .
    ruff format --check .
fi

# JavaScript/TypeScript: ESLint
if [ -f package.json ] && command -v npx &> /dev/null; then
    npx eslint --max-warnings 0 .
fi

echo "Pre-commit checks passed."
```

### Detect secrets

```bash
#!/usr/bin/env bash
# .git/hooks/pre-commit — detect common secret patterns

STAGED=$(git diff --cached --name-only)

# Patterns that look like secrets
SECRET_PATTERNS='(password|secret|api_key|apikey|auth_token|private_key)\s*=\s*["\x27][^"\x27]{6,}'

for file in $STAGED; do
    if git show ":$file" | grep -iEq "$SECRET_PATTERNS"; then
        echo "ERROR: Possible secret detected in $file"
        echo "  Review the file before committing."
        exit 1
    fi
done
```

### Prevent committing to protected branches directly

```bash
#!/usr/bin/env bash
# .git/hooks/pre-commit

BRANCH=$(git rev-parse --abbrev-ref HEAD)
PROTECTED="^(main|master|develop)$"

if [[ "$BRANCH" =~ $PROTECTED ]]; then
    echo "ERROR: Direct commits to '$BRANCH' are not allowed."
    echo "  Create a feature branch: git switch -c feature/your-feature"
    exit 1
fi
```

---

## commit-msg hook examples

### Validate with the bundled script

```bash
#!/usr/bin/env bash
# .git/hooks/commit-msg

python scripts/check_commit_msg.py --file "$1" || exit 1
```

### Validate with a regex (no Python required)

```bash
#!/usr/bin/env bash
# .git/hooks/commit-msg

COMMIT_MSG_FILE="$1"
COMMIT_MSG=$(cat "$COMMIT_MSG_FILE")

# Allow merge commits and fixup!/squash! prefixes
if echo "$COMMIT_MSG" | grep -qE "^(Merge|Revert|fixup!|squash!)"; then
    exit 0
fi

PATTERN="^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\(.+\))?(!)?: .{3,72}"

if ! echo "$COMMIT_MSG" | head -1 | grep -qE "$PATTERN"; then
    echo ""
    echo "ERROR: Commit message does not follow Conventional Commits format."
    echo "  Expected: type(scope)!: description"
    echo "  Got:      $(head -1 "$COMMIT_MSG_FILE")"
    echo ""
    echo "  Types: feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert"
    echo "  Example: feat(auth): add OAuth2 login"
    echo ""
    exit 1
fi
```

### Auto-prepend ticket ID from branch name

```bash
#!/usr/bin/env bash
# .git/hooks/prepare-commit-msg
# Adds ticket ID (e.g. PROJ-123) from branch name to commit message

COMMIT_MSG_FILE="$1"
COMMIT_SOURCE="$2"

# Skip for merge commits, squash, etc.
[ -n "$COMMIT_SOURCE" ] && exit 0

BRANCH=$(git rev-parse --abbrev-ref HEAD)
TICKET=$(echo "$BRANCH" | grep -oE '[A-Z]+-[0-9]+' | head -1)

if [ -n "$TICKET" ]; then
    MSG=$(cat "$COMMIT_MSG_FILE")
    # Only prepend if not already present
    if ! echo "$MSG" | grep -q "$TICKET"; then
        echo "$MSG" | sed "1s/^/[$TICKET] /" > "$COMMIT_MSG_FILE"
    fi
fi
```

---

## pre-push hook examples

### Run full test suite before push

```bash
#!/usr/bin/env bash
# .git/hooks/pre-push

echo "Running tests before push..."

if command -v pytest &> /dev/null; then
    pytest --tb=short -q
elif [ -f package.json ]; then
    npm test
fi

if [ $? -ne 0 ]; then
    echo "Tests failed. Push aborted."
    exit 1
fi
```

### Prevent force-push to protected branches

```bash
#!/usr/bin/env bash
# .git/hooks/pre-push

while read local_ref local_sha remote_ref remote_sha; do
    BRANCH=$(echo "$remote_ref" | sed 's|refs/heads/||')
    PROTECTED="^(main|master|develop)$"

    if [[ "$BRANCH" =~ $PROTECTED ]]; then
        # Check if this is a force push (remote sha exists and differs)
        if [ "$remote_sha" != "0000000000000000000000000000000000000000" ]; then
            if ! git merge-base --is-ancestor "$remote_sha" "$local_sha"; then
                echo "ERROR: Force push to '$BRANCH' is not allowed."
                exit 1
            fi
        fi
    fi
done
```

---

## Husky (Node.js)

Husky manages git hooks through package.json, making them shareable with the team.

```bash
# Install
npm install --save-dev husky
npx husky init

# Creates .husky/ directory with a sample pre-commit hook
```

```bash
# Add commit-msg hook
echo 'npx --no -- commitlint --edit "$1"' > .husky/commit-msg
chmod +x .husky/commit-msg

# Add pre-commit hook
echo 'npx lint-staged' > .husky/pre-commit
chmod +x .husky/pre-commit
```

**lint-staged** runs linters only on staged files (fast):
```json
// package.json
{
  "lint-staged": {
    "*.{js,ts}": ["eslint --fix", "prettier --write"],
    "*.py": ["ruff check --fix", "ruff format"]
  }
}
```

Hooks in `.husky/` are committed to the repository. All team members get them automatically after `npm install`.

---

## pre-commit framework (Python/any)

The `pre-commit` tool manages hooks as versioned dependencies, supporting hooks from any language.

```bash
# Install
pip install pre-commit

# Create .pre-commit-config.yaml
cat > .pre-commit-config.yaml << 'EOF'
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-json
      - id: detect-private-key
      - id: check-added-large-files

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.4.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/compilerla/conventional-pre-commit
    rev: v3.2.0
    hooks:
      - id: conventional-pre-commit
        stages: [commit-msg]
EOF

# Install the hooks
pre-commit install
pre-commit install --hook-type commit-msg

# Run against all files (useful in CI)
pre-commit run --all-files
```

Commit `.pre-commit-config.yaml` to the repository. All team members run `pre-commit install` once after cloning.

---

## Sharing hooks with the team

Git does not commit `.git/hooks/` — hooks must be distributed another way.

**Option 1 — Commit to a `scripts/hooks/` or `.githooks/` directory:**
```bash
mkdir -p .githooks
cp .git/hooks/commit-msg .githooks/commit-msg
git add .githooks/commit-msg
git commit -m "chore: add commit-msg hook"

# Team members run once after cloning:
git config core.hooksPath .githooks
```

**Option 2 — Husky (Node.js projects):** hooks in `.husky/` are committed and activated by `npm install`.

**Option 3 — pre-commit framework:** `.pre-commit-config.yaml` is committed; `pre-commit install` activates hooks.

**Recommended in CONTRIBUTING.md:**
```markdown
## Development setup

After cloning, run the following to enable git hooks:

```bash
# If using the manual hook approach:
git config core.hooksPath .githooks

# If using pre-commit:
pip install pre-commit
pre-commit install
pre-commit install --hook-type commit-msg
```
```
