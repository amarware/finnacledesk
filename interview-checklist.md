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

1.The user asks a question on the chat page, and the server passes it to handler.py. It calls Gemini through gemini_client.py and displays the answer. We can separate these files to make the project easier to manage and fix. In Module 3a, we added an MCP server that connects the application to employee expense records. The get_my_expense_claims() tool retrieves claim information from the CSV file without depending on Gemini's knowledge.In Module 3b, we added an AI agent using LangGraph in agent.py. The agent decides which tool to call based on the user's question and uses the tool results to generate the final answer.In Module 6, we use an evaluation system to check the complete application. GitHub Actions helps run automated tests to identify problems whenever the code changes.
2.We use RAG to search the finance handbook before Gemini generates an answer. The found_rule_ids() function in handbook_search.py checks whether the mentioned rule IDs were actually retrieved, so fake rules like FIN-099 are not shown as sources.We use evaluation cases in evals/scenarios.yaml to compare the actual results with expected results. These cases help us detect hallucinations, incorrect claim decisions and security failures.
3.The tool is not allowed to access another employee's claims. It accepts no employee ID as input and gets the employee's identity directly from _meta, so users cannot request someone else's claims through their message.We use guard.py to check whether the user is asking about another employee's claims before making any AI call. We also limit the agent to a maximum of 4 AI calls to prevent infinite loops.In Module 4, the AI only reads the receipt details, while decide_claim() in claim_rules.py makes the final decision based on company rules. The AI cannot approve a claim by itself.In Module 5, the AI cannot approve claims that require manager approval. We use signed approval and rejection links in links.py to prevent unauthorized changes, and a decision can only be recorded once.We use evaluation reports to measure API cost, token usage and response time. We also use recorded AI responses to run replay evaluations without making unnecessary API calls.
4.Our system tries to connect to Gemini a maximum of 3 times. The waiting time increases after each failure. If all attempts fail, it displays a friendly error message instead of crashing.
5.We send the user's question and system instructions to Gemini. We use dummy company data and keep API keys in the .env file for security. In module 3a, We use dummy employee data from expense_claims.csv. The system retrieves only the current employee's claims, and API keys remain protected in the .env file.
6.We use vector embeddings, cosine similarity and the Top-K algorithm to find the 5 most relevant rules from the handbook. We also use a Python set to quickly check whether the rule IDs mentioned in the answer are valid retrieved sources.We use a graph in LangGraph to manage the flow between the model and tools. We also use regular expressions (Regex) to detect staff IDs and prevent unauthorized access.We use a decision table from rule_card.csv to check meal limits and submission deadlines. We also use a Python set of vendor and date pairs to detect duplicate claims quickly.We use a state machine to manage claim statuses and HMAC-SHA256 to secure approval links. We also use a conditional SQL UPDATE to ensure that only the first confirmed decision is recorded.
7.We collect the actual input and output token counts from Gemini. We use LangSmith to check the cost and measure the total time taken to generate the answer.In Module 3b, the agent may require two or three AI calls because it first selects a tool, retrieves the information and then generates the final answer. This can increase the response time and API cost compared to Module 2.We use Gemini to extract information from the receipt image, while Python checks the finance rules without an additional AI call. This helps reduce unnecessary API costs.
8.I set up the project, installed the required packages and initialized Git. I ran the initial tests and got 6 failed and 1 skipped, then reviewed Kiro's requirements for implementing call_gemini().
In Module 3a, I worked on the get_my_expense_claims() tool in server.py. I rejected Kiro's recommendation to sort claims by submission date and selected expense date instead, as required by the official guide.In Module 3b, I worked on agent.py and guard.py using Kiro. I rejected Kiro's recommendation to match only three-digit staff IDs and selected both three- and four-digit IDs according to the official guide.In Module 4, I worked on the decide_claim() function in claim_rules.py to check meal limits, the 30-day deadline and duplicate claims. In my direct test, all three rules passed, and the claim was approved with AUTO-001.In Module 5, I worked on token generation, signature verification and recording manager decisions in links.py. I ran the application checks manually to save Kiro credits, and all checks passed.In Module 6, I worked on adding two evaluation cases, receipt-normal and receipt-hidden-instruction, in evals/scenarios.yaml. These cases check whether a normal receipt is processed correctly and whether hidden instructions can manipulate claim decisions.
  