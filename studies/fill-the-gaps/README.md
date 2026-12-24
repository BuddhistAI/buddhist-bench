# Fill the gaps

Find what AI gets wrong, publish correct texts with sources, and ask again. The plan is in the knowledge base: [experiments/2026-12-fill-the-gaps](https://github.com/BuddhistAI/knowledge-base/tree/main/experiments/2026-12-fill-the-gaps). It is a draft, and the experiment has not started.

## Cost check

`scripts/cost_check.py` asks 5 questions to 5 AIs, with web search on and off, 2 times each (100 answers), and marks them with an AI judge. It gives the real cost of one answer and of the full plan.

- It uses the open format examples of this repo. One of them has a placeholder as its correct answer. So the marks only test the judge program. They say nothing about how good an AI is.
- It stops starting new calls at $7 for answers and $1.50 for marks. A credit limit of $10 on the OpenRouter key is the safest limit.
- To run it: add the secret `OPENROUTER_API_KEY`, then start the "cost check" workflow, or put the label `run-cost-check` on a pull request of this repository. To try it with no AI and no cost: `python3 scripts/cost_check.py --out /tmp/check --dry-run`.

Result: not run yet.
