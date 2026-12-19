# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] For each match, capture rule_id (group 1) and title (group 2)
- [x] Extract text from end of current heading to start of next heading (or end of document)
- [x] Strip leading and trailing whitespace from the text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

### Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get Chroma collection
- [x] Query collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Parse Chroma response structure (ids, distances, metadatas lists)
- [x] For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dict: extract metadata fields (rule_id, title, text, source) and add score
- [x] Return list of passages (already sorted best-first by Chroma)
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Build set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID mentions from reply text
- [x] Filter to keep only IDs in the valid set
- [x] Preserve order of first mention and deduplicate (use dict.fromkeys() or manual tracking)
- [x] Return list of filtered IDs
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Verify with test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

### Step 4: Run full test suite
- [x] Run all tests: `uv run pytest tests/test_module2.py -v`
- [x] Verify all 7 tests pass (6 non-live tests pass, 1 live test skipped)
- [x] Run linter: `uv run check.py`
- [x] Fix any style issues reported

### Step 5: Build the index and verify manual tests
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001 and citations list only rules mentioned
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify response shows no citation for FIN-099
- [x] Document all outputs for test report

## Implementation Notes

**Chroma query response structure (v1.5.9):**
The `collection.query()` method returns a dict with:
- `ids`: list of lists (outer list for each query, inner list for results)
- `distances`: list of lists (cosine distances, 0.0 = identical)
- `metadatas`: list of lists (each metadata dict has rule_id, title, text, source)
- `documents`: list of lists (the full_content strings, not needed here)

We access the first query's results: `results['ids'][0]`, `results['distances'][0]`, etc.

**Order preservation in found_rule_ids():**
Use `dict.fromkeys(filtered_ids)` to deduplicate while preserving order (Python 3.7+ guarantees dict order).

**Edge case handling:**
- Empty handbook → split_into_rules() returns empty list
- No matches in search → search() returns empty list
- No valid IDs in reply → found_rule_ids() returns empty list

All these cases are handled naturally by the algorithms without special checks.
