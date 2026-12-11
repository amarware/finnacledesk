# Requirements - Module 5: Signed Links and First Click Wins

## Goal
Enable managers to approve or reject claims through secure, tamper-proof links. Each link works exactly once: the first click records the decision, and subsequent clicks change nothing, even if they arrive simultaneously.

## Functional Requirements

### FR1: Cryptographic signatures protect link integrity
Every approval link carries an HMAC-SHA256 signature that covers the claim ID, the decision (approve or reject), and the expiry timestamp. The signature is made with a secret key stored in `data/approval.key` that only the help desk server holds. Changing any character in the token—claim ID, decision, expiry, or signature—makes the signature invalid, and the link is refused.

**How tested:** Unit tests verify that `sign()` produces correct HMAC-SHA256 hex output, that `check_token()` refuses tokens with any altered character, and that tokens signed with a different key are rejected.

### FR2: Token structure is validated strictly
A valid token has the exact form `claim_id.decision.expiry.signature` where:
- `claim_id` matches the pattern `EXP-\d+` (e.g., "EXP-0035")
- `decision` is exactly "approve" or "reject"
- `expiry` is 1-12 digits representing a Unix timestamp
- `signature` is exactly 64 lowercase hexadecimal characters

Tokens that don't match this structure, including empty strings, malformed parts, or wrong lengths, are rejected as invalid.

**How tested:** Unit tests pass badly formed tokens (empty, too few parts, wrong decision value, non-hex signature) and verify `check_token()` returns `("invalid", "", "")`.

### FR3: Expired links are refused
A token is expired if the current time (Unix timestamp) is greater than or equal to the token's expiry value. Expired tokens return `("expired", claim_id, decision)` so the system can show a helpful message, but the decision is never recorded.

**How tested:** Unit test creates a token with expiry in the past and at exactly `now`, verifying both return "expired". Manual test shows expired links display "This link has expired" on the manager page.

### FR4: Only the first decision is recorded (first click wins)
When the manager clicks Approve or Reject, `record_decision()` uses a single guarded UPDATE statement:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```
The WHERE clause ensures the update only succeeds if the claim is still waiting. The row count tells us whether this click was first: 1 means the decision was recorded, 0 means someone already decided. No separate SELECT is performed, so two simultaneous clicks cannot both pass.

**How tested:** Unit tests call `record_decision()` twice with different decisions and verify only the first changes the database. Manual test clicks the same link twice and sees "Decision already recorded" the second time.

## Guardrails

### G1: Signature comparison is timing-safe
Signatures are compared using `hmac.compare_digest()`, never `==` or string comparison. This constant-time function prevents attackers from measuring comparison time to guess the signature byte by byte.

**How enforced:** Code uses `hmac.compare_digest(computed, provided)` exclusively. Code review and the rules in the task prompt verify this.

### G2: The secret key never leaves the server
The key in `data/approval.key` is never printed, logged, or included in tokens. It's read once per operation and used only for signing and verification. The key file is in `.gitignore` so it never enters version control.

**How enforced:** Code never passes the key to logging or print statements. Git pre-commit checks scan staged files for key patterns. `check.py` verifies `.gitignore` includes the key file.

### G3: Race conditions cannot double-record
The database UPDATE is atomic and uses a WHERE clause that tests `status = 'manager_review'`. Two threads executing this simultaneously will see row counts of 1 and 0, never both 1. The transaction is managed by the caller (`approvals.py`), and `record_decision()` does not commit, maintaining transactional integrity.

**How enforced:** SQL's atomicity guarantees the UPDATE's row-level lock. The code has no read-then-write pattern. Unit tests verify the second call to `record_decision()` returns False and changes nothing.

## Out of Scope
- Link revocation or cancellation (links simply expire after 48 hours)
- Email delivery of links (Module 5 only generates them)
- Audit logging of who clicked when (the decided_at timestamp is in approvals.py, not links.py)
- Manager authentication (the web server runs on 127.0.0.1 only; real deployment would add sign-in)
