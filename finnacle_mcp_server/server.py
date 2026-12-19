"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims. No fields: the tool takes no arguments."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. The employee identity comes from the system, not from the AI model.

    Returns: a JSON list of expense claims for the calling employee, newest first (by submitted_on date).
    Each claim has these fields:
    - claim_id: the claim's unique ID, e.g. "EXP-0033"
    - employee_id: who filed the claim, e.g. "E017"
    - expense_date: when the expense occurred, format YYYY-MM-DD
    - vendor: the vendor or merchant name
    - category: expense category like "meal" or "local_conveyance"
    - amount: expense amount in rupees, as an integer
    - status: claim status like "pending" or "approved"
    - submitted_on: when the claim was submitted, format YYYY-MM-DD
    - decided_by: who approved/rejected (may be empty for pending claims)

    The list may be empty if the employee has no claims.
    """
    asker = asker_id_from(ctx)
    
    if asker is None:
        raise ValueError("No asker identified: this tool requires an employee context")
    
    logger.info("get_my_expense_claims called by %s", asker)
    
    # Read the expense claims CSV
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Check for malformed rows
            if "employee_id" not in row or not row["employee_id"]:
                logger.warning("Skipping expense claim row with missing employee_id")
                continue
            
            # Filter: only include claims for this employee
            if row["employee_id"] == asker:
                # Convert amount to integer
                claim = dict(row)
                if "amount" in claim and claim["amount"]:
                    claim["amount"] = int(claim["amount"])
                claims.append(claim)
    
    # Sort by submitted_on descending (newest first)
    claims_sorted = sorted(claims, key=lambda c: c["submitted_on"], reverse=True)
    
    return json.dumps(claims_sorted, ensure_ascii=False)

