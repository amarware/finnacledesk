# Requirement Verification Questions - Module 5

## Question 1: Token structure validation strictness
When validating a token's structure, how strict should claim ID validation be?

**A.** Accept any claim ID that starts with a letter (flexible for future formats)  
**B.** Only accept the exact format `EXP-\d+` as shown in tests (strict to current system) ✓ **Recommended**  
**C.** Accept any non-empty claim ID (most flexible)  
**D.** Other (please describe)

**Why B:** The tests explicitly check the format "EXP-0035", and the docstring mentions "claim IDs look like EXP-0035". Being strict prevents confusion if malformed tokens appear.

[Answer]:B, "Because the claim ID must follow the exact EXP- format followed by digits, such as EXP-0035."

---

## Question 2: Expiry boundary condition
When a token's expiry timestamp exactly equals the current time (now == expires_at), should it be:

**A.** Treated as valid (strictly less-than check)  
**B.** Treated as expired (less-than-or-equal check) ✓ **Recommended**  
**C.** Other (please describe)

**Why B:** The docstring says "now is at or after the expiry" means expired. A token at its exact expiry second has reached the end of its lifetime.

[Answer]:B, "Because a token becomes invalid for use at or after its expiry time. For an expired token, return the claim ID and decision."

---

## Question 3: Token parsing error handling
If a token has the right number of parts (4) but the expiry isn't valid digits, should check_token:

**A.** Return ("invalid", "", "") immediately  ✓ **Recommended**  
**B.** Try to parse it anyway and let the exception bubble up  
**C.** Return ("expired", "", "") to be safe  
**D.** Other (please describe)

**Why A:** The docstring says "the expiry is digits" is part of the form check. Non-digit expiry means invalid structure, not expired.

[Answer]:A, "Because a non-numeric expiry means the token is invalid. Always check the token structure and signature before checking the expiry. Invalid takes priority over expired."

---

## Question 4: Empty or whitespace tokens
How should check_token handle empty strings or whitespace-only tokens?

**A.** Return ("invalid", "", "") immediately ✓ **Recommended**  
**B.** Try to parse them and fail naturally  
**C.** Other (please describe)

**Why A:** The test passes empty string and "nonsense" as examples of badly-formed tokens. Catching these early is cleaner than relying on split failures.

[Answer]:A, "Because empty or malformed tokens should return ('invalid', '', '') without raising an exception."

---

## Question 5: Database transaction behavior in record_decision
Since approvals.py manages the transaction, should record_decision:

**A.** Only execute the UPDATE and return the row count result ✓ **Recommended**  
**B.** Execute the UPDATE and also read back the status to verify  
**C.** Use BEGIN/COMMIT anyway for extra safety  
**D.** Other (please describe)

**Why A:** The docstring says "Don't commit: approvals.py runs this inside its own transaction." The row count from the guarded UPDATE tells us everything we need.

[Answer]:A, "Because a single UPDATE with WHERE claim_id = ? AND status = 'manager_review' ensures only the first decision succeeds. Return whether a row was updated, without a separate read or commit, since approvals.py manages the transaction."

---

## Question 6: Signature comparison edge case
If the provided token is too short to have a 64-character signature, should we:

**A.** Return invalid immediately before comparing ✓ **Recommended**  
**B.** Pad the short signature and compare anyway  
**C.** Compare using hmac.compare_digest with unequal lengths  
**D.** Other (please describe)

**Why A:** The form check includes "the signature is 64 hex characters". A short token fails the form check before we reach signature comparison, avoiding any timing leak from length mismatches.

[Answer]:A, "Because the signature must contain exactly 64 hexadecimal characters. Sign the first three parts joined by dots and compare signatures using hmac.compare_digest(), never ==. Keep the secret key in data/approval.key and never print, log or commit it. The existing locked tests are enough, so no extra tests are needed."

---

## Assumptions

1. **HMAC encoding:** The payload for HMAC is UTF-8 encoded bytes, and the resulting digest is converted to lowercase hexadecimal (Python's `.hexdigest()` default behavior).

2. **Token assembly:** `make_token()` joins the first three parts with dots, signs that exact string, then appends the signature as the fourth part.

3. **Decision values:** The `decision` parameter in tokens is exactly "approve" or "reject" (lowercase), matching what `approvals.py` sends and tests expect.

4. **Status field:** The claims table uses string status values, with "manager_review" indicating a claim waiting for decision, as seen in the tests and approvals.py.

5. **Race condition safety:** The guarded UPDATE's row count (0 or 1) is the only source of truth for whether this was the first click. No separate SELECT is needed or wanted.

6. **Import availability:** Python's `hmac` and `hashlib` modules are in the standard library and available without additional dependencies.
