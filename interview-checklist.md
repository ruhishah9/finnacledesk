# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.`handler.py`checks the message using `guard.refusal_for()` and then passes allowed requests to `agent.answer()`. The agent uses langGraph to coordinate Gemini and MCP tools.

2.it uses the handbook search to retrieve relevant rule before generating an answer.

Module 6 - Our replay evaluation passed 14 of 14 cases, with a 0% hallucination rate (0 of 5 answer cases). We tested scenarios including made-up rules, incorrect citations, and expense-policy violations.

3. The tool is designed to returns only the claims belonging to the employee who is asking. This prevents the model from choosing another employee's id.

The agent must not access another employee's claims. guard detects the other employee's ID and refuses the request before any AI or tool call

the agent is not allowed to make the final expense-claim decision using AI or manipulated receipt text.

In Module 5, the approval system must not accept a tampered, expired, or already-used approval link. The check_token() function in links.py verifies the HMAC-SHA256 signature, validates the token fields, and rejects a token when now >= expires_at. 

4. It raises a gemini api error which the handler converts into an error message.

5.FinnacleDesk uses made-up company and employee data for this project, so no real employee or financial information is sent to Gemini. My API keys are stored privately in the .env file and are not shared in Kiro chat or committed to GitHub. The employee asking for claims is identified through ctx.request_context.meta.asker_id, not through an employee ID supplied by the AI or taken from the message.

6.My handbook search uses vector embeddings and similarity comparison(top-k)

set of `(normalized_vendor, expense_date)` pairs to detect duplicate claims

In Module 5, I used HMAC-SHA256 to sign approval tokens so that changes to the claim ID, decision, or expiry can be detected. For the first-click-wins mechanism, record_decision() uses a single conditional SQL UPDATE with status = 'manager_review' in its WHERE clause.

7. the question what is finnacledesk took 82 tokens and 1.2 seconds.

Module 6 - The evaluation used 16 AI calls, consuming 16,752 input tokens and 1,598 output tokens, with an estimated total cost of $0.0090 (approximately $0.00064 per evaluated case, excluding embeddings). Median recorded latency was 3.73 seconds across 12 cases requiring Gemini. Unauthorized claim access was refused without making any Gemini calls.

8.I worked on FinnacleDesk, an AI-based expense management system, in seven modules over three days. i connected the Gemini API, built a system to find answers from the company handbook, created tools to access employee expense claims securely, and developed an AI agent using LangGraph. i also added rules to check expense claims, a secure manager approval system, and tests to check whether everything worked correctly.
In the end, all 14 test cases passed, the AI had a 0% hallucination rate across 5 answer cases, the average response time measured by the median was 3.73 seconds, and the estimated total evaluation cost was $0.0090, excluding embeddings. 
