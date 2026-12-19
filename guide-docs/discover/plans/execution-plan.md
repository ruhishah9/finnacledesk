# Execution Plan - Module 3a

## Files to Change

### `finnacle_mcp_server/server.py`
**Action:** Add the `get_my_expense_claims` tool after the existing comment "# Module 3a: add the get_my_expense_claims tool below this line."

**What will be added:**
1. A Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body or just `pass`)
2. The tool function `get_my_expense_claims` decorated with `@mcp.tool()`
3. Inside the tool:
   - Read the asker ID from context using `asker_id_from(ctx)`
   - Raise an error if asker ID is None
   - Read and parse `data/expense_claims.csv`
   - Filter rows where `employee_id` matches the asker
   - Sort by `submitted_on` descending (newest first)
   - Return as JSON

**Why only this file:** The MCP runtime (`mcp_runtime.py`) already passes `asker_id` in the meta. The tests are locked. The CSV data files are given.

## Tests to Run

### Automated Tests
1. **`uv run pytest tests/test_module3a.py`** - Seven tests covering tool existence, input validation, data filtering, sorting, field presence, and error handling
2. **`uv run check.py`** - Project code quality checks (style, types, etc.)

### Manual Verification
3. **`uv run tools_check.py --as E017`** - Verify E017 sees only EXP-0033
4. **`uv run tools_check.py --as E012`** - Verify E012 sees only their two claims in correct order

## What We Will Not Do

- **Not changing `mcp_runtime.py`**: It already passes `asker_id` in the meta correctly
- **Not changing `tests/test_module3a.py`**: The tests are locked
- **Not modifying the CSV files**: They contain the test data we need
- **Not creating a separate module for CSV reading**: The tool is simple enough to read the CSV directly
- **Not adding caching**: Each tool call reads fresh data (follows the stateless pattern of `search_handbook`)
- **Not validating against `employees.csv`**: Unknown employees simply get an empty list
- **Not checking chat page integration**: Part 3b will build the agent that calls this tool; for now we test via the CLI tools

## Work Order

This is a single unit of work:
1. Add the Pydantic input model and tool function to `server.py`
2. Run all four success criteria checks
3. Fix any issues revealed by the tests
4. Verify all checks pass

This completes Module 3a.
