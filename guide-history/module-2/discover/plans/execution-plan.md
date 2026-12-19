# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parse the cleaned handbook text into individual rules using the given `RULE_ID_PATTERN` regex.

**Logic:**
1. Use `RULE_ID_PATTERN.finditer()` to find all heading matches (each has rule_id in group 1, title in group 2)
2. For each match, extract text from the end of the heading to the start of the next heading
3. Strip whitespace from each rule's text
4. Build the `full_content` as `f"{rule_id} {title}\n\n{text}"`
5. Return list of dicts with `rule_id`, `title`, `text`, `full_content`

**Why this approach:** The regex is already defined and tested. Using `finditer()` gives us both the matched text and its position, making it easy to slice the text between headings.

---

### 2. `handbook_search.py`
**Functions to implement:** `search(question: str)` and `found_rule_ids(reply: str, passages: List[dict])`

#### `search(question: str) -> List[dict]`
**What it does:** Find the TOP_K most relevant handbook passages for a question.

**Logic:**
1. Call `embed_question(question)` to get the query vector
2. Call `open_collection()` to get the Chroma collection
3. Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
4. Extract results from Chroma's response (ids, distances, metadatas)
5. For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
6. Build passage dicts with metadata fields plus the score
7. Return the list (already in best-first order from Chroma)

**Why this approach:** Chroma's `query()` method returns results sorted by distance. We just need to transform distances into scores and package the metadata.

#### `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`
**What it does:** Extract rule IDs from the reply that actually exist in the search results.

**Logic:**
1. Build a set of valid rule IDs from `passages` (for O(1) lookup)
2. Use `RULE_ID.findall(reply)` to extract all mentioned IDs from the reply
3. Keep only IDs that are in the valid set
4. Preserve order and deduplicate (use dict.fromkeys() trick or manual tracking)
5. Return the list of filtered IDs

**Why this approach:** Regex extraction is straightforward, and a set lookup ensures we only return IDs the search found. Order matters for the UI, so we track first mention.

---

## Tests to Run

### Automated tests
1. **`uv run pytest tests/test_module2.py`** - All 7 tests must pass (the live test is skipped by default)
2. **`uv run check.py`** - Linting and style checks must pass

### Manual verification
3. **`uv run build_index.py`** - Must end with "Rules indexed: 12"
4. **`uv run ask.py "What is my meal limit?" --as E012`** - Should cite FIN-001 and only show rules mentioned in the reply
5. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** - Should show no citation for FIN-099 (since it doesn't exist)

---

## What We Will NOT Do

1. **Not changing the given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()` logic, `download_handbook()`, `clean_markdown()`
2. **Not changing handler.py or main.py:** The integration is already written; we're just filling the functions it calls
3. **Not modifying the test file:** `tests/test_module2.py` is locked
4. **Not adding new dependencies:** Everything needed is already in `pyproject.toml`
5. **Not building extra features:** This module is strictly about the three functions. Any improvements (logging, metrics, caching) are out of scope.

---

## Work Summary

**One unit of work:** Implement three functions that together enable RAG over the handbook.

**Estimated complexity:** Low to medium. Each function is focused and has clear tests. The trickiest part is understanding Chroma's query response structure, which we can verify by reading the Chroma docs or running a test query.

**Risk areas:** 
- Chroma's response format (mitigated by checking version 1.5.9 docs)
- Regex edge cases (mitigated by locked tests that verify boundaries)
- Order preservation in `found_rule_ids()` (mitigated by test coverage)
