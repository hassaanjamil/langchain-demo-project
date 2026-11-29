# Getting ready for harder claims

From the head of happening approvals management, outlining the vision for more robust and autonomous submitting happening data approvals, ensuring that the process scales efficiently and reduces manual intervention of admin staff, and setting the direction for the tools and workflows needed to achieve this goal.

## Where we're heading

Human handlers are going to find it harder to manually review each and every submitted happening manually.
From now on, the process will follow a more structured and automated workflow, where the agent takes the lead in organizing, reviewing, and deciding on low-risk happenings data (text content and images performing basic recognition and analysis tasks), while human handlers focus on the more complex and high-risk cases that require nuanced judgment and intervention. In coming months, we expect the volume and complexity of submissions to increase, necessitating a robust and scalable agent-driven approval system that can adapt to evolving requirements and maintain high accuracy and efficiency.

We want the agent to take on the bulk of the routine work (happening submissions), handling low-risk happenings efficiently and accurately, while human handlers are freed to concentrate on the complex, supervision-intensive, and high-risk cases that truly require their expertise and judgment.

In the pilot phase (`docs/project_context/project-structure.md`), the agent's capabilities are limited to handling happening submissions in a more controlled and guided manner, with human handlers still playing a significant role in overseeing and intervening in the approval process. The system is designed to gradually increase the agent's autonomy as it proves its reliability and accuracy in managing low-risk happenings.

## What we want

1. **One run works the limited queue items.** We start the agent once and it works every waiting happening submission, choosing the order itself, then finishes with a short summary for the handlers. For trials we need a way to start a run capped at a number of happening submissions, with the rest left waiting, so a trial on five happening submissions costs little. We still need to be able to run it on one named happpening submission.

2. **A to-do list we can watch.** The agent plans its work as a to-do list and keeps it up to date as it goes, with each item to do, in progress, done or left for a handler. The queue page of the dashboard shows the list for the current run, so the team can see what the agent means to do and how far it has got.

3. **A fresh helper for each claim.** The agent running the queue hands each claim to a subagent that works that one claim from a clean start and reports back in a line: the decision and payout, or what went wrong. This keeps each claim's work focused and stops each step getting more expensive as the run goes on. Every step on a claim is still recorded on that claim.

4. **The claims manual, looked up the way a handler would.** The manual (`data/claims_manual.md`) covers things the wording does not, such as a third claim within 12 months, losses to wild animals and meals without receipts. For each claim the agent should find and read the sections of the manual and the wording it needs, rather than being handed whole documents, and the claim page should show what it read. Please update `docs/SPEC.md`, where the manual is still "Not for now".

5. **Problems are put right automatically.** A long run will meet timeouts, errors from the model provider and steps that fail. One bad claim must never stop the run or leave a claim stuck in progress. A claim that fails before it is decided goes back in the queue to be tried again, and a claim that fails twice is left for a handler. No claim is ever decided or paid twice. Before it finishes, the agent checks that it has not missed a waiting claim within its cap.

6. **The model.** Our trials found DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash` on OpenRouter, with low reasoning effort) the best balance of accuracy, speed and cost, so it becomes the default. `MODEL_NAME` still overrides it.

7. **Instructions we can read.** The instructions page shows the agent's instructions for running the queue and for working a claim. Write them from the policy wording and the manual, never from our handlers' decisions in `data/evals/`.

## What stays the same

- The rules in `docs/SPEC.md`, including sign-off on payouts over $1,000.
- Our tech stack. Build these pieces into our own agent rather than adding another agent framework.
- Tests never call a model, and the code stays simple, as `docs/CODE_STANDARDS.md` asks.

## What done looks like

- `npm run check` is green, with tests on a stub model for each new behavior: the to-do list stored and shown, the cap on a run, a failed claim that does not stop the run, a failed claim going back in the queue and being tried again, a claim that fails twice left for a handler, and the check for missed claims.
- After reseeding, a run capped at five claims on the default model works five claims on its own. The dashboard shows the to-do list filling in and being ticked off, and each claim's steps, including the sections the agent read. The other claims stay waiting.
- `docs/SPEC.md`, `docs/TECH_STACK.md` and `docs/STATUS.md` describe the product as it now is.

## Planning

Follow `docs/PROCESS.md`, but write this plan to `docs/PLAN_HARNESS.md` and tick it off there. `docs/PLAN.md` is the pilot's finished plan and stays as it is. For any live run with the real model, reseed first and cap the run at five claims.
