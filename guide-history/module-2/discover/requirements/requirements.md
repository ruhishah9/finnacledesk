# Requirements - Module 2: RAG over the handbook

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions from the company handbook instead of Gemini's general knowledge. The system must only show rule IDs as sources when the search actually found those rules, preventing hallucinated references.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** Split the handbook into individual rules, each with its rule ID, title, text and full content.

**How:** The `split_into_rules()` function in `build_index.py` uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule's text runs from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped.

**Output:** A list of dicts, each with `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), `text` (the rule's content), and `full_content` formatted as `"{rule_id} {title}\n\n{text}"`.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003".

---

### FR2: Search handbook by semantic similarity
**What:** Find the handbook passages most relevant to a question, ranked by how close their meaning is.

**How:** The `search()` function in `handbook_search.py` calls `embed_question()` to convert the question into a vector, then queries the Chroma collection (opened by `open_collection()`) using cosine similarity. It returns the top 5 passages, each with a score calculated as `1 - cosine_distance`, clamped between 0 and 1.

**Output:** A list of up to `TOP_K` (5) dicts, best match first. Each dict has `rule_id`, `title`, `text`, `source` (from metadata), and `score` (0.0 to 1.0).

**Test:** `test_the_closest_rule_comes_first()` checks that FIN-003 ranks first when the fake embedder points to it, with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies descending scores, clamped values, and required fields.

---

### FR3: Filter citations to only found rules
**What:** From a Gemini reply that may mention multiple rule IDs, return only the IDs that the search actually found, in the order the reply first mentions them.

**How:** The `found_rule_ids()` function in `handbook_search.py` scans the reply text using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`) to extract all mentioned IDs. It filters them to keep only IDs present in the passages list, preserving order and deduplicating.

**Output:** A list of rule IDs (strings) in order of first mention, with no duplicates. If the reply mentions FIN-099 but the search only found FIN-001, the list contains only FIN-001.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is excluded when not in passages. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies through `handler.py` that citations exclude FIN-099.

---

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite rule IDs that don't exist (e.g., FIN-099) or weren't in the search results.

**Enforcement:** `found_rule_ids()` acts as a filter: only IDs present in the `passages` list from the search are returned. `handler.py` uses this filtered list to build citations, so a made-up ID never appears as a source.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini's reply mentions FIN-099, it's not in the citations list.

---

### G2: Accurate rule boundaries
**Risk:** One rule's text could include the next rule's heading or content, breaking search accuracy.

**Enforcement:** `split_into_rules()` captures text only between consecutive headings, stopping at the next `###` match. Text is stripped of leading and trailing whitespace.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text doesn't contain "FIN-003".

---

### G3: Score validity
**Risk:** Invalid or out-of-range similarity scores could confuse confidence calculations.

**Enforcement:** Scores are calculated as `max(0.0, min(1.0, 1 - distance))`, clamping to the 0-1 range even if Chroma returns unexpected values.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts all scores are between 0.0 and 1.0.

---

## How Requirements Are Tested

| Requirement | Test | Verification |
|-------------|------|--------------|
| FR1 | `test_the_handbook_splits_into_its_12_rules()` | Handbook yields 12 rules with valid IDs |
| FR1 | `test_each_rule_has_its_id_title_and_text()` | FIN-001 has correct title, includes "2,500", excludes "FIN-003" |
| FR2 | `test_the_closest_rule_comes_first()` | FIN-003 ranks first with score > 0.99 |
| FR2 | `test_passages_are_best_first_with_all_their_fields()` | Descending scores, clamped 0-1, all fields present |
| FR3 | `test_only_rule_ids_the_search_found_are_kept()` | FIN-099 excluded when not in passages |
| FR3 | `test_a_made_up_rule_is_never_shown_as_a_source()` | End-to-end: FIN-099 not in citations |
| G1 | `test_a_made_up_rule_is_never_shown_as_a_source()` | Made-up IDs filtered from sources |
| G2 | `test_each_rule_has_its_id_title_and_text()` | No text leakage between rules |
| G3 | `test_passages_are_best_first_with_all_their_fields()` | Scores clamped to 0-1 range |

All tests are in `tests/test_module2.py`. The live test is skipped unless `RUN_LIVE=1`.

Additional verification: `uv run build_index.py` must end with "Rules indexed: 12", and `uv run ask.py` must cite only found rules.
