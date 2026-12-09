# Requirements - Module 2: RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook instead of from Gemini's general knowledge. The desk must show only verified sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into one passage per rule (12 rules total). Each passage includes:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule's title (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next heading
- `full_content`: the text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are extracted, each with a valid rule ID matching the pattern `[A-Z]+-\d{3}`.

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001 has title "Meals", contains "2,500" (the Grade 3 limit), and does not contain "FIN-003" (the next rule's text is separate).

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) most relevant handbook passages, ordered best match first. Each passage includes:
- All metadata fields: `rule_id`, `title`, `text`, `source`
- `score`: similarity from 0 (unrelated) to 1 (identical), calculated as `1 - cosine_distance` and clamped to [0, 1]

**How it works:** The question is turned into a vector using the same embedding model as the passages (Gemini embedding-2 with RETRIEVAL_QUERY task type). Chroma finds the closest vectors using cosine similarity.

**Test:** `test_the_closest_rule_comes_first()` with a fake embedder checks that the passage with the smallest cosine distance appears first.

**Test:** `test_passages_are_best_first_with_all_their_fields()` checks that scores are in descending order, all between 0 and 1, and all required fields are present.

**Test:** `test_live_the_meal_question_finds_fin_001()` (runs only with RUN_LIVE=1) checks that "What is my meal limit?" finds FIN-001 in the top 3 results using the real index.

### FR3: Filter out made-up rule IDs
When Gemini's reply mentions rule IDs, only show as sources the IDs that the search actually found. If the reply mentions FIN-099 but the search never found that rule, FIN-099 is never shown as a citation.

**How it works:** Extract all rule IDs from the reply text using the regex `\b[A-Z]+-\d{3}\b`, keep only IDs that appear in the search results, and return them in the order the reply first mentions each one (each ID appears once, even if mentioned multiple times).

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that if the search found FIN-001 and FIN-003, but the reply mentions FIN-099 and FIN-001, only FIN-001 is returned.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow: handler searches, Gemini replies mentioning FIN-001 and FIN-099, but only FIN-001 appears in citations because only FIN-001 was in the search results.

## Guardrails

### GR1: No hallucinated sources
**What must never happen:** A rule ID that the search didn't find must never appear as a source in the citations list.

**How code enforces it:** The `found_rule_ids()` function takes both the reply and the passages list. It only returns IDs that appear in both: mentioned in the reply AND present in the search results. The handler uses this filtered list to build citations, so made-up IDs are excluded.

**Verification:** Tests check that FIN-099 (a made-up ID) never appears in citations even when mentioned in the reply.

### GR2: Preserve all 12 rules
**What must never happen:** The splitting function must not skip rules or merge multiple rules into one passage.

**How code enforces it:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` to find all rule headings, extracts text between consecutive headings, and returns exactly one passage per matched heading. Text boundaries are carefully set: each rule's text starts after its heading line and stops at the next heading line (or end of file).

**Verification:** Test checks that exactly 12 rules are extracted and that each rule's text does not contain the next rule's ID.

### GR3: Score accuracy
**What must never happen:** Similarity scores must not be misleading (e.g., negative scores, scores above 1, or reversed ordering).

**How code enforces it:** The score is calculated as `max(0, min(1, 1 - distance))`, which clamps the result to [0, 1]. Passages are sorted by score in descending order (best first) before returning.

**Verification:** Tests check that all scores are between 0 and 1, and that scores are in descending order.

## How Each Requirement Will Be Tested

1. **FR1 - Splitting:** Unit tests in `test_module2.py` verify 12 rules are extracted with correct structure. After indexing with `uv run build_index.py`, the final log line "Rules indexed: 12" confirms success.

2. **FR2 - Searching:** Unit tests with a fake embedder and throwaway collection verify scoring and ordering. The live test (RUN_LIVE=1) uses the real index to verify "What is my meal limit?" finds FIN-001.

3. **FR3 - Filtering:** Unit tests verify that made-up IDs are excluded. Integration test with `uv run ask.py "What does rule FIN-099 say?" --as E012` confirms no citation for FIN-099 appears in the JSON response.

4. **All requirements:** `uv run check.py` verifies the handbook index exists and all endpoints work. The meal limit question (`uv run ask.py "What is my meal limit?" --as E012`) returns a reply citing FIN-001, with only real rule IDs in the citations list.
