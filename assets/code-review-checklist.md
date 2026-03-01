# Code Review Checklist

Use this checklist when reviewing a pull request. Leave your review level explicit:
- `nit:` — cosmetic, author's discretion
- `suggestion:` — improvement, not blocking
- `question:` — clarifying, not blocking
- `blocking:` — must be resolved before merge

---

## Correctness

- [ ] The code does what the PR description says it does
- [ ] Edge cases are handled (empty input, null/None, zero, boundary values)
- [ ] Error paths are handled and return meaningful errors
- [ ] No off-by-one errors in loops, slices, or indices
- [ ] Concurrency issues: shared state accessed safely (locks, atomic ops, immutability)
- [ ] No silent failures (bare `except:`, swallowed errors, empty catch blocks)

## Security

- [ ] No secrets, credentials, or PII in code or comments
- [ ] User input is validated and sanitized before use
- [ ] No SQL injection: parameterized queries only, no string concatenation
- [ ] No XSS: output is escaped where rendered in HTML
- [ ] Authentication and authorization checks are present where required
- [ ] No insecure dependencies introduced (`pip audit`, `npm audit`)
- [ ] Sensitive data is not logged

## Testing

- [ ] New code has corresponding tests
- [ ] Tests cover the happy path, edge cases, and error paths
- [ ] Tests are isolated (no hidden dependencies on external state)
- [ ] Test names describe what is being tested and expected outcome
- [ ] CI passes (do not approve red CI)

## Code quality

- [ ] Code is readable and self-explanatory
- [ ] Functions and variables have clear, descriptive names
- [ ] No dead code, commented-out blocks, or debug statements (`print`, `console.log`, breakpoints)
- [ ] No duplicated logic that should be extracted into a shared function
- [ ] Complexity is appropriate — no over-engineering or premature abstraction
- [ ] Constants are named and not magic numbers

## Documentation

- [ ] Public API changes are documented (docstrings, OpenAPI, README)
- [ ] Complex business logic has inline comments explaining WHY (not what)
- [ ] CHANGELOG or release notes updated if required

## Performance

- [ ] No N+1 queries (database calls inside loops)
- [ ] Large data sets are paginated or streamed, not loaded into memory at once
- [ ] No blocking I/O in async contexts
- [ ] No unnecessary work in hot paths

## Commit hygiene

- [ ] Commit messages follow Conventional Commits format
- [ ] Each commit is atomic (one logical change)
- [ ] No "WIP", "fixup", or "save" commits in final PR
- [ ] No accidentally committed files (lock files changed unexpectedly, `.env`, binaries)

---

## Review completion

Approve only when:
- All `blocking:` comments are resolved
- CI passes
- You understand the change well enough to debug it in production

When leaving a blocking comment, include:
1. What the issue is
2. Why it matters
3. A suggested fix or direction (where possible)
