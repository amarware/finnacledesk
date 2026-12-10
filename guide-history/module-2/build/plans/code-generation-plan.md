# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] Convert matches to list to access positions
- [x] Loop through matches with index to get current and next positions
- [x] For each match:
  - [x] Extract `rule_id` from group(1) and `title` from group(2)
  - [x] Calculate text start position (end of current heading line)
  - [x] Calculate text end position (start of next heading, or end of file for last rule)
  - [x] Extract and strip the text slice
  - [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - [x] Append dict with `rule_id`, `title`, `text`, `full_content` to results list
- [x] Return the list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get question vector
- [x] Call `open_collection()` to get Chroma collection
- [x] Query collection: `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract from query result: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Loop through results (zip ids, distances, metadatas):
  - [x] Calculate score: `max(0, min(1, 1 - distance))`
  - [x] Build passage dict: `rule_id` (from id), `title`, `text`, `source` (from metadata), `score`
  - [x] Append to passages list
- [x] Return passages list (already sorted best-first by Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Create set of found rule IDs: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [x] Filter to keep only IDs in `found_ids`
- [x] Remove duplicates while preserving order (use dict.fromkeys())
- [x] Return list of unique, ordered rule IDs

## Step 4: Run unit tests
- [x] Execute: `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] Check test output shows specific test names passing

## Step 5: Build the handbook index
- [x] Execute: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Verify `chroma_data/` directory is created

## Step 6: Test with meal question
- [ ] Execute: `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify JSON response contains citations array
- [ ] Verify FIN-001 appears in citations
- [ ] Verify all citation IDs are rules the reply actually mentions

## Step 7: Test with made-up rule
- [ ] Execute: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify JSON response has no citation for FIN-099
- [ ] Verify citations array is empty or contains only real rules

## Step 8: Run check.py validation
- [ ] Execute: `uv run check.py`
- [ ] Verify all 8 checks pass
- [ ] Verify handbook index check passes

## Step 9: Write test report
- [ ] Document test results with actual terminal output quotes
- [ ] Confirm all success criteria are met
- [ ] Note any observations about the RAG behavior
