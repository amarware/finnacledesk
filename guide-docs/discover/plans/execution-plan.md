# Execution Plan - Module 2: RAG over the handbook

## Overview
Fill three functions in two files to implement retrieval-augmented generation over the Finance handbook. No new files are created; only existing stubs are implemented.

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Function:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parses the cleaned handbook markdown and extracts one passage per rule.

**Implementation approach:**
1. Use `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., "### **FIN-001 Meals**")
2. For each match, extract `rule_id` (group 1) and `title` (group 2)
3. Find the text between this heading and the next heading (or end of file)
4. Text starts at the end of the current heading line, ends at the start of the next heading line
5. Strip leading/trailing whitespace from the text
6. Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
7. Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this approach:** The regex pattern is already given and matches the handbook structure. Using `finditer()` gives us both the match content and positions, so we can extract text between consecutive matches.

### 2. `handbook_search.py` - Implement `search()`
**Function:** `search(question: str) -> List[dict]`

**What it does:** Finds the TOP_K most similar handbook passages for a question.

**Implementation approach:**
1. Call `embed_question(question)` to get the question vector
2. Call `open_collection()` to get the Chroma collection
3. Use `collection.query(query_embeddings=[question_vector], n_results=TOP_K)` 
4. Extract from results: `ids`, `distances`, `metadatas`
5. For each result, calculate `score = max(0, min(1, 1 - distance))`
6. Build passage dict with: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
7. Return list of passages (already sorted best-first by Chroma)

**Why this approach:** Chroma's `query()` method returns results sorted by distance (closest first). We use the given helpers and add score calculation per requirements.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What it does:** Filters rule IDs mentioned in the reply to only those the search found.

**Implementation approach:**
1. Extract all rule IDs from passages into a set: `found_ids = {p["rule_id"] for p in passages}`
2. Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply, in order
3. Keep only IDs that are in `found_ids`
4. Remove duplicates while preserving order (use dict.fromkeys() or manual loop)
5. Return the filtered list

**Why this approach:** Set lookup is O(1) for checking if an ID was found. Preserving order while removing duplicates ensures each ID appears once at its first mention position, as required.

## Tests to Write
No new test files are created. All tests are already in `tests/test_module2.py` and will pass once the three functions are implemented.

## What Will Not Be Done

1. **No changes to given helpers:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()` remain unchanged.

2. **No changes to handler:** `handler.py` already calls the search and filtering functions correctly.

3. **No UI changes:** The web interface and CLI already display citations and confidence levels.

4. **No new test files:** The locked test file `tests/test_module2.py` is sufficient.

5. **No dependency changes:** `chromadb` stays at 1.5.9 as pinned in `pyproject.toml`.

6. **No .env changes:** Keys remain in `.env` and are never printed.

## Verification Steps

1. Run unit tests: `uv run pytest tests/test_module2.py` (expect all pass, live test skipped)
2. Build index: `uv run build_index.py` (expect "Rules indexed: 12")
3. Test meal question: `uv run ask.py "What is my meal limit?" --as E012` (expect FIN-001 citation)
4. Test made-up rule: `uv run ask.py "What does rule FIN-099 say?" --as E012` (expect no FIN-099 citation)
5. Run all checks: `uv run check.py` (expect all PASS)
