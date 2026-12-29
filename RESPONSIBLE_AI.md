# Responsible AI assessment

Assess your agent against the seven principles of Malaysia's National Guidelines on AI Governance and Ethics (AIGE, MOSTI, 2024).

For each principle, name a risk that is specific to this agent, your mitigation, and its status. **Implemented** means it is in your code or tests, and the Evidence column names the file and function or test. **Proposed** means you describe it but have not built it. At least three mitigations must be implemented.

| Principle | Risk in this agent | Mitigation | Status (Implemented or Proposed) | Evidence (file, function or test) |
| --- | --- | --- | --- | --- |
| 1. Fairness | Maximising total star ratings may disadvantage new or less popuar books. Students with smaller budgets may also receive lower rated reading lists | Introduce periodic fairness evaluations across different budgets and investigate alternative rating objectives that consider review reliability when such data become available. | Proposed | Fairness experiment below; alternative rating objective not yet implemented. |
| 2. Reliability, safety and control | Invalid bookstore data or unexpected feed format changes may cause incorrect recommendations or overwrite valid memory. | Validate incoming data, reject invalid perceptions and perform a sanity check before saving a new snapshot. | Implemented | src/perceive.py: perceive(); src/memory.py: is_plausible(); src/main.py: main() |
| 3. Privacy and security | Unnecessary collection of student information or exposure of credentials could create privacy and security risks. | Restrict data collection to information required for book recommendations and ensure authentication credentials are securely managed. | Proposed | Credential handling and security controls require further verification. |
| 4. Inclusiveness | Students with limited financial resources may be unable to afford expensive reading lists. | Allow the solver to accept different budgets and enforce the maximum budget constraint when selecting books. | Implemented | src/planner.py: solve(), solve_improved(); tests/test_planner.py: test_tight_budget() |
| 5. Transparency | Users may not understand why the recommended reading list changes or why no feasible solution is available. | Provide constraint-specific infeasibility explanations and record the books added or removed during replanning. | Implemented | src/planner.py: explain_infeasibility(); src/main.py: explain_plan_change() |
| 6. Accountability | Autonomous decisions and changes may be difficult to investigate without historical records. | Maintain timestamped snapshots, execution logs and a changelog to support auditing and investigation. | Implemented | src/memory.py: save_snapshot(), append_run_log(), append_changelog(); data/run_log.csv; CHANGELOG.md |
| 7. Pursuit of human benefit and happiness | The agent may recommend unavailable, low-rated or unnecessarily expensive books that do not meet students' needs. | Enforce stock availability, minimum rating and budget constraints. When two reading lists have equal total ratings, select the cheaper list. | Implemented | src/planner.py: solve_baseline(), solve_improved(); tests/test_planner.py: test_tie_breaking(), check_valid() |

## Fairness of the objective

The agent uses total star rating as its primary optimisation objective and total price as its secondary objective. This approach may favour books with higher ratings while disadvantaging new books or less popular books. The dataset does not contain the number of reviews, so the reliability of individual ratings cannot be directly assessed.

Students with smaller budgets may also be disadvantaged because their financial constraints limit the combinations of books available to them.

Fairness experiment

The improved solver was evaluated using sample_1_release.json with three different budgets. All other constraints and the optimisation objective remained unchanged.

| Budget (RM) | Feasible | Total rating | Total Price (RM) | Average rating |
|---|---|---|---|---|
|200|Yes|18|198.50|3.6|
|250|Yes|21|243.00|4.2|
|300|Yes|23|290.50|4.6|

The results show that increasing the budget allows the agent to select reading lists with higher total ratings. At RM200, the total rating was 18, while at RM300, the total rating increased to 23.

Although all three reading lists satisfy the specified constraints, students with smaller budgets receive recommendations with lower combined ratings in this experiment. This demonstrates a potential disadvantage associated with financial limitations. However, higher star ratings do not necessarily indicate better educational quality.

A proposed improvement is to evaluate recommendation quality across different budgets regularly and investigate alternative objectives that consider affordability and rating reliability.

## Human oversight

The agent autonomously retrieves bookstore data, validates incoming information, detects changes, generates reading lists and updates its memory. It also rejects invalid perceptions and suspicious reductions in the number of available books.

However, the final decision to purchase or use the recommended books remains with the student or human operator. The agent provides recommendations and does not automatically purchase books or perform financial transactions.

The agent calls its alert mechanism when a perception fails, a sanity check fails, an existing reading list changes or a previously feasible reading list becomes infeasible. These alerts are intended to inform the human operator that attention may be required.

The CHANGELOG.md file records detected bookstore changes, reading-list changes and infeasibility explanations. The execution log and historical snapshots provide additional evidence for investigating previous decisions.

Human operators can review the recommendations, investigate unexpected changes, adjust the configured budget or constraints and decide whether corrective action is necessary.

This approach supports human oversight by allowing the agent to perform routine planning autonomously while leaving purchasing decisions and corrective actions under human control.
