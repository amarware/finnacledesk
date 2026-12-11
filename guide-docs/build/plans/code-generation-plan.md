    # Code Generation Plan - Module 5

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`

## Step 2: Implement sign() function
- [x] Create HMAC object with SHA256 and the provided key
- [x] Update HMAC with payload encoded as UTF-8 bytes
- [x] Return the hexadecimal digest (lowercase, 64 characters)
- [x] Verify this produces the expected signature from test_the_signature_is_hmac_sha256_in_hex

## Step 3: Implement make_token() function
- [x] Construct the payload by joining claim_id, decision, and expires_at (as string) with dots
- [x] Call sign() with the payload and key to get the signature
- [x] Return the payload with the signature appended after a fourth dot
- [x] Verify the token format matches "claim_id.decision.expiry.signature"

## Step 4: Implement check_token() function - structure validation
- [x] Strip whitespace and check if token is empty; return ("invalid", "", "") if so
- [x] Split token by "." and verify exactly 4 parts; return ("invalid", "", "") if not
- [x] Extract claim_id, decision, expiry_str, provided_sig from the parts
- [x] Validate claim_id matches pattern "EXP-" followed by digits
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str contains only digits (1-12 characters)
- [x] Validate provided_sig is exactly 64 hexadecimal characters (0-9, a-f)
- [x] If any validation fails, return ("invalid", "", "")

## Step 5: Implement check_token() function - signature verification
- [x] Reconstruct the payload from the first three parts (claim_id.decision.expiry_str)
- [x] Compute the expected signature using sign(payload, key)
- [x] Compare expected and provided signatures using hmac.compare_digest() (NOT ==)
- [x] If signatures don't match, return ("invalid", "", "")

## Step 6: Implement check_token() function - expiry check
- [x] Parse expiry_str to an integer
- [x] Compare now with the expiry: if now >= expiry, return ("expired", claim_id, decision)
- [x] Otherwise return ("ok", claim_id, decision)

## Step 7: Implement record_decision() function
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: (new_status, claim_id)
- [x] Get the row count from cursor.rowcount
- [x] Return True if rowcount == 1 (first click), False if rowcount == 0 (already decided)
- [x] Do NOT call conn.commit() - the caller manages the transaction

## Step 8: Run unit tests
- [ ] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [ ] Run `uv run pytest` and verify all tests including earlier modules pass

## Step 9: Run integration tests
- [ ] Run `uv run approvals.py list` and verify it shows a waiting claim with Approve/Reject links
- [ ] Copy one Approve link from the output
- [ ] Run `uv run approvals.py decide "<approve_link>"` and verify it prints "Decision recorded: approved"
- [ ] Run the same command again and verify it prints "Decision already recorded"

## Step 10: Run code quality checks
- [ ] Run `uv run check.py` and verify all checks pass
