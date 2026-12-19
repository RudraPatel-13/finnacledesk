# Code Generation Plan: Module 3a

## Step 1: Add the empty input model
- [x] Add `GetMyExpenseClaimsInput` class below the existing `SearchHandbookInput` model
- [x] It inherits from `BaseModel` with no fields (empty class body with `pass`)
- [x] This enforces that the tool accepts zero arguments

## Step 2: Add the tool function signature
- [x] Define `get_my_expense_claims()` with `@mcp.tool()` decorator
- [x] Add `ctx: Context` parameter to access request metadata
- [x] Return type is `str` (JSON string, like `search_handbook`)

## Step 3: Write the docstring for the AI model
- [x] State that this tool retrieves the expense claims of the employee who is asking
- [x] List all 8 fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (number in rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State that it takes no input
- [x] State that claims are returned newest first

## Step 4: Get the asker_id from request metadata
- [x] Use `asker_id = asker_id_from(ctx)` to read who is asking
- [x] Check if `asker_id` is None
- [x] If None, raise `ValueError("Cannot retrieve claims without knowing who is asking")`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

## Step 5: Read and parse the CSV file
- [x] Import `csv` and `Path` modules at the top of the file
- [x] Get the project folder path relative to the server file: `Path(__file__).parent.parent`
- [x] Open `data/expense_claims.csv` using `csv.DictReader`
- [x] Read all rows into a list of dictionaries

## Step 6: Filter claims by asker_id
- [x] Filter the list to keep only claims where `row["employee_id"] == asker_id`
- [x] Store filtered claims in a list

## Step 7: Convert amount to number
- [x] For each claim, convert the `amount` field from string to int: `int(row["amount"])`
- [x] Keep all other fields as strings from the CSV

## Step 8: Sort claims by expense_date descending
- [x] Use `sorted()` with `key=lambda c: c["expense_date"]` and `reverse=True`
- [x] This puts newest claims first (2026-12-07 before 2026-11-20)

## Step 9: Return as JSON
- [x] Use `json.dumps()` to convert the sorted list to a JSON string
- [x] Add `ensure_ascii=False` parameter (follows the pattern from `search_handbook`)
- [x] Return the JSON string

## Step 10: Run all tests and verify
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027
- [x] Run `uv run check.py` and verify all lines pass
