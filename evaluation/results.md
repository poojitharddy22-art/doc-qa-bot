# Evaluation results

**Verdict accuracy: 28/31 = 90%**

## Accuracy by kind of statement

| Category | Correct |
|---|---|
| exact | 6/6 = 100% |
| paraphrase | 3/5 = 60% |
| number changed | 5/5 = 100% |
| flipped | 4/4 = 100% |
| not mentioned | 8/9 = 89% |
| compound | 2/2 = 100% |

## Confusion matrix (rows = correct answer, columns = what the bot said)

| expected \ predicted | SUPPORTED | CONTRADICTED | NOT_MENTIONED | ERROR |
|---|---|---|---|---|
| **SUPPORTED** | 10 | 2 | 0 | 0 |
| **CONTRADICTED** | 0 | 10 | 0 | 0 |
| **NOT_MENTIONED** | 0 | 1 | 8 | 0 |

**False 'Supported' answers (the most harmful error): 0**

## Retrieval vs. judging

- Search found the right passage in its top results: 20/22 = 91%
- The bot cited the right passage: 20/22 = 91%
- Quotes found word-for-word in the passage: 23/23 = 100%
- Average time per statement: 14 seconds

## Mistakes to study (3)

- **A suspected privacy incident has to be reported within a day.**  
  expected SUPPORTED, got CONTRADICTED. Search found the right passage: True.  
  Model said: Excerpt [2] states that reports of suspected privacy incidents should be made within 24 hours, which conflicts with the statement.
- **An employee may accept a business gift worth $50 from a private company without asking anyone first.**  
  expected SUPPORTED, got CONTRADICTED. Search found the right passage: True.  
  Model said: Excerpt [2] says that receiving a gift (non-government) worth $76-$250 requires disclosure to the manager and logging in the Gifts Register within 10 business days. Receiving a gift worth $50 falls within this range. Excerpt [4] says gifts must be reasonable in value. The value of $50 is reasonable. Excerpt [2] also says that receiving a gift worth $50 requires disclosure to the manager and logging in the Gifts Register. The statement says the employee may accept the gift without asking anyone first, which contradicts the requirement to disclose. Excerpt [4] says gifts must be transparent. The statement implies that the employee may accept the gift without transparency, which contradicts the policy.
- **Employees must give four weeks' notice before resigning.**  
  expected NOT_MENTIONED, got CONTRADICTED. Search found the right passage: None.  
  Model said: Excerpt [4] says employees accrue 15–25 days of vacation, which implies a notice period of at least 15 days. Excerpt [2] says failure to comply with the handbook may result in corrective action up to and including termination of employment, which could be interpreted as a penalty for not giving enough notice. Excerpt [3] mentions a "Leaving our company" template, but does not specify a notice period. Excerpt [1] does not mention a notice period.