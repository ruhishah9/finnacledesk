# Code Generation Plan - Module 3a

## Steps

### 1. Add the Pydantic Input Model
- [x] Create `GetMyExpenseClaimsInput` class that inherits from `BaseModel`
- [x] Leave the class body empty (just `pass`) to enforce zero inputs
- [x] Place it after the `SearchHandbookInput` class in `server.py`

**Why:** FastMCP uses Pydantic models to validate tool inputs. An empty model means the tool accepts no arguments, preventing the AI model from specifying an employee ID.

### 2. Add the Tool Function Signature
- [x] Define function `get_my_expense_claims` with `ctx: Context` parameter
- [x] Add the `@mcp.tool()` decorator above the function
- [x] Write the docstring describing what the tool returns, field formats, and that it takes no input

**Why:** The `@mcp.tool()` decorator registers the function as an MCP tool. The docstring is what the AI model reads to understand the tool. The `ctx` parameter gives access to the request context where the asker ID lives.

### 3. Read and Validate the Asker ID
- [x] Call `asker_id_from(ctx)` to get the asker (uses existing helper function)
- [x] Check if asker is `None`
- [x] If `None`, raise a `ValueError` with message "No asker identified" or similar containing "asker"
- [x] Log the tool call with `logger.info()` including the asker ID

**Why:** The asker ID comes from the system, not the tool arguments. Raising an error when it's missing prevents unauthorized access. Logging helps track tool usage.

### 4. Read the CSV File
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` at the top (if not already imported)
- [x] Calculate the CSV path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read the CSV file with `csv.DictReader`

**Why:** `DictReader` parses each row as a dictionary with column names as keys. The path is relative to the server file, so it works regardless of where the server process starts.

### 5. Filter and Parse the Claims
- [x] Create an empty list for results
- [x] Loop through each row from the CSV reader
- [x] Check if the row has an `employee_id` field (handle malformed rows)
- [x] If `employee_id` is missing, log a warning to stderr and skip the row
- [x] If `employee_id` matches the asker, convert the amount to `int` and add the row to results

**Why:** Filtering ensures employees only see their own claims. Converting amounts to integers matches the data format. Skipping malformed rows with a warning (guardrail G4) makes the tool resilient.

### 6. Sort the Claims
- [x] Sort the results list by `submitted_on` field in descending order
- [x] Use `sorted(results, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** "Newest first" means the most recent submission date appears first. Using `sorted()` with a key function is the Python idiom for this. The sort is stable, so claims with the same date stay in CSV order.

### 7. Return as JSON
- [x] Import `json` at the top (if not already imported)
- [x] Return `json.dumps(results, ensure_ascii=False)`

**Why:** MCP tools return strings. The `ensure_ascii=False` parameter ensures Unicode characters (like rupee symbols in vendor names) are preserved. This matches the pattern used in `search_handbook`.

### 8. Run the Tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 is listed
- [x] Run `uv run tools_check.py --as E012` and verify only E012's claims appear
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These four checks are the success criteria. They must all pass before the module is complete.

## Implementation Notes

- **Follow the existing pattern:** The `search_handbook` tool shows the structure to follow - Pydantic model, `@mcp.tool()` decorator, docstring, context reading, logging, JSON return.
- **Use existing imports:** Most imports (`json`, `logging`, `Context`, `BaseModel`, `Field`) are already at the top of `server.py`.
- **Error handling:** Let file I/O errors propagate naturally (don't catch and return empty list) so missing CSV files are obvious failures (guardrail G2).
- **Logging:** Use `logger.info()` and `logger.warning()` - never `print()` - because the server talks to the client over stdout (guardrail G3).
