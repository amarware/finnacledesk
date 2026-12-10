# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, a rule's text should run from the end of its heading to the start of the next heading. The handbook has headings like "### **FIN-001 Meals**" followed by paragraphs, then "### **FIN-003 Submission deadline**". Should the text include:

A. Everything up to but not including the next rule's heading line *(recommended)*
B. Everything up to and including a blank line before the next heading
C. Everything up to the next "###" marker, trimming trailing whitespace
D. Other (please describe)

**Why A is recommended:** The docstring says "from the end of its heading to the start of the next heading", and we want the full paragraph content without accidentally including the next rule's title.

[Answer]: 

---

## Question 2: Score calculation from cosine distance
Chroma's query returns a "distance" value for cosine similarity. To convert this to a score from 0 to 1, should we:

A. Use `score = 1 - distance`, clamped between 0 and 1 *(recommended)*
B. Use `score = max(0, 1 - distance)` only
C. Use `score = min(1, max(0, 1 - distance))` to handle edge cases
D. Other (please describe)

**Why A is recommended:** The task says "1 minus the cosine distance that Chroma returns, kept between 0 and 1", so both clamping operations are needed in case Chroma returns values slightly outside [0, 1] due to floating point precision.

[Answer]:

---

## Question 3: Multiple mentions of the same rule ID
If Gemini's reply mentions FIN-001 three times ("Per FIN-001... and FIN-001... see FIN-001"), should `found_rule_ids()` return:

A. The rule ID once, at the position of its first mention *(recommended)*
B. The rule ID three times in the list
C. The rule ID once, at the position of its last mention
D. Other (please describe)

**Why A is recommended:** The docstring says "in the order the reply first names them", which means each unique ID appears once, ordered by first occurrence. This matches the test expectation and typical citation behavior.

[Answer]:

---

## Question 4: Case sensitivity for rule ID matching
When finding rule IDs in the reply text, should the regex match:

A. Only uppercase rule IDs like "FIN-001" (case-sensitive) *(recommended)*
B. Both uppercase and lowercase like "FIN-001" or "fin-001"
C. Any case variation
D. Other (please describe)

**Why A is recommended:** The handbook uses uppercase rule IDs (FIN-001, AUTO-001, etc.), and the given RULE_ID pattern in `handbook_search.py` is `r"\b[A-Z]+-\d{3}\b"`, which only matches uppercase. The tests expect uppercase IDs.

[Answer]:

---

## Question 5: Handling empty or whitespace-only text in a rule
If a rule somehow has empty text after extraction (only whitespace), should we:

A. Include it with empty string text, since all 12 rules should be present *(recommended)*
B. Skip it entirely, reducing the total count
C. Raise an error
D. Other (please describe)

**Why A is recommended:** The test expects exactly 12 rules from the handbook. If we skip any, the count will be wrong. Empty text would be a data issue, but the function should still return all matched rules. We can strip/trim whitespace but keep the entry.

[Answer]:

---

## Question 6: Order of passages returned by search()
The search should return TOP_K (5) passages. Should they be ordered:

A. Best match first (highest score first, descending order) *(recommended)*
B. Worst match first (lowest score first, ascending order)
C. In the order Chroma returns them (which should be best first)
D. Other (please describe)

**Why A is recommended:** The docstring says "TOP_K closest passages, best first" and the test checks that scores are in descending order. Chroma's query returns best matches first by default, but we should explicitly ensure this ordering.

[Answer]:

---

## Assumptions

1. **Chroma distance metric**: The collection uses cosine distance (as set in `build_index.py` with `metadata={"hnsw:space": "cosine"}`), so distances are in the range [0, 2] where 0 means identical and 2 means opposite. Converting to similarity score: `score = 1 - (distance / 2)` would give [0, 1], but the simpler `score = 1 - distance` works if Chroma normalizes distances to [0, 1].

2. **Text encoding**: All files use UTF-8 encoding, and the handbook contains rupee symbols (₹) and special characters that must be preserved.

3. **Rule ID uniqueness**: Each rule ID appears exactly once as a heading in the handbook (no duplicate rule IDs).

4. **Full content format**: The `full_content` field should be `f"{rule_id} {title}\n\n{text}"` as shown in the docstring - this is what gets embedded and stored in Chroma.

5. **TOP_K limit**: If the handbook has fewer than TOP_K rules, we return all of them. If the handbook has more than TOP_K rules (it has 12), we return exactly TOP_K results.

6. **Passage fields**: Each passage dict returned by `search()` must have: `rule_id`, `title`, `text`, `source`, and `score`. These match what Chroma stores in metadata plus the calculated score.
