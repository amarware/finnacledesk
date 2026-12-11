# Execution Plan - Module 5

## Files to Change

### 1. `links.py` (the only file changing)
Add implementations for four functions:
- `sign(payload: str, key: bytes) -> str`: compute HMAC-SHA256 and return as hex
- `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`: assemble and sign a token
- `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`: validate structure, signature, and expiry
- `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`: execute the guarded UPDATE

Add imports at the top: `import hmac`, `import hashlib`

## Tests to Run

### Unit tests (automated)
1. `uv run pytest tests/test_module5.py` - the locked tests for this module
2. `uv run pytest` - all tests including earlier modules

### Integration tests (manual commands)
3. `uv run approvals.py list` - verify a waiting claim shows with Approve/Reject links
4. `uv run approvals.py decide "<approve_link>"` - verify first click records decision
5. Run the same decide command again - verify second click changes nothing
6. `uv run check.py` - verify code quality and style

## What We Will Not Do

- Change any file other than `links.py` (the given files are locked)
- Add logging or print statements (the key must never be logged)
- Create extra test files (the locked tests are comprehensive)
- Add database commits to `record_decision()` (the caller manages transactions)
- Implement link revocation, email delivery, or audit logging (out of scope)
- Add manager authentication (the server runs on 127.0.0.1 only)

## Implementation Order

1. **Implement `sign()`** - straightforward HMAC-SHA256 computation
2. **Implement `make_token()`** - assemble the payload, call sign(), return the full token
3. **Implement `check_token()`** - parse, validate structure, check signature, check expiry
4. **Implement `record_decision()`** - execute the guarded UPDATE, return whether row changed
5. **Run all tests** - verify every requirement is met

This is one unit of work: four small, interdependent functions that together implement signed links and first-click-wins logic.
