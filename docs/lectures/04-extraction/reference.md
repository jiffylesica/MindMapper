# Reference for lecture 04

*[Overview](../04-extraction.md)*

Only for looking things up. Everything here is explained in the parts.

## Words

| Word | Meaning | Explained in |
|---|---|---|
| Extraction | Turning sentences into separate, named things | Overview |
| JSON outputs | The feature of Claude's API that holds an answer to a form | Part 1 |
| JSON Schema | The standard way to describe such a form | Part 1 |
| Hallucination | Something a model states without support in what it was given | Part 2 |
| Grounding | Tying each statement to a piece of the text | Part 2 |
| Prompt injection | Instructions hidden in text that a model will read | Part 3 |
| Precision | How many of the cards you got are right | Part 5 |
| Recall | How many of the things you wanted you got | Part 5 |

## Code

| I want to... | Use |
|---|---|
| Turn a Pydantic class into a form | `Model.model_json_schema()` |
| Check a filled-in form | `Model.model_validate_json(text)` |
| Allow "nothing", but not skipping | `box: str \| None`, without `= None` |
| Add small print to a box | `Field(description="...")` |
| Write JSON and keep the letters | `json.dumps(data, ensure_ascii=False)` |
| See if a quote is on a page | `quote in page_text` |

## If you get stuck while building

| What you see | Ask yourself |
|---|---|
| The `café` test fails | What does `json.dumps` do with special letters? (Part 4, stop 1) |
| `KeyError: 'output_config'` | Did the form go along? (Part 4, stop 1) |
| `ValidationError`, but a `RuntimeError` was expected | Who should catch it? (Part 4, stop 3) |
| The cost is doubled | Which diary line should have it? (Part 4, stop 4) |
| The same page isn't free the second time | What in the request is different each time? |

## Sources

Read on 2026-12-27:

- JSON outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs
- Rules for forms: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules
- When an answer doesn't fit, and lists that stop early: https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting
- Reducing hallucinations: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations
- Prompt injection: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

To read later, if you like:

- Writing instructions for Claude: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Pydantic and JSON Schema: https://docs.pydantic.dev/latest/concepts/json_schema/
