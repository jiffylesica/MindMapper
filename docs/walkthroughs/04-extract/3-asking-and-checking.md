# Part 3: Asking and checking

*Walkthrough 04 · [Overview](../04-extract.md) · Previous: [Part 2](2-writing-the-request.md)*

`extract` does the four stops from part 4 of the lecture: build the request, ask, check the form, and save. The numbers in the code's comments match those stops.

## The beginning

```python
def extract(
    page: CleanPage,
    run_dir: Path,
    *,
    topic: str,
    send: Callable[[dict[str, Any]], dict[str, Any]],
    model: str,
    max_tokens: int,
    reason: str,
    input_usd_per_mtok: float,
    output_usd_per_mtok: float,
    max_usd: float,
    spent_usd: float = 0.0,
) -> Extraction:
    """Ask the model what one page says about `topic`; check the form, save it and trace it.

    Raises RuntimeError if the answer does not fit the form. Does not check the quotes.
    """
```

That's a long list of inputs, but most of them just pass through. The prices, the budget and `send` are all for `call_llm`. `extract` doesn't use them itself.

`topic` and `reason` look alike, but they have different readers. `topic` is for the *model*: what should it look for? `reason` is for *you*: why did we read this page? It goes in the diary.

```python
    def trace(decision: str, outputs: dict[str, Any]) -> None:
        write_trace_event(
            run_dir,
            step="extract",
            decided_by="code",
            decision=decision,
            reason=reason,
            inputs={"clean_file": page.clean_file, "topic": topic},
            outputs=outputs,
        )
```

You know this shortcut from `fetch` and `read`. It's a small function inside the big one, so that only the parts that change need to be written each time.

## Stops 1 and 2: build and ask

```python
    # 1. Build the request, and 2. ask. call_llm saves it, prices it, traces it and checks the
    # budget. It also raises if the answer is unfinished, so that is not repeated here.
    request = build_request(page, topic=topic, model=model, max_tokens=max_tokens)
    answer = call_llm(
        run_dir,
        request,
        send=send,
        step="extract",
        reason=reason,
        input_usd_per_mtok=input_usd_per_mtok,
        output_usd_per_mtok=output_usd_per_mtok,
        max_usd=max_usd,
        spent_usd=spent_usd,
    )
```

One call to `build_request`, and one to `call_llm`. Most of the lines are only names being passed on.

It's worth thinking about what is *not* here. There's no check for the budget, and no check whether the answer was finished. Both are needed, and `call_llm` does both. If something's wrong, it raises a `RuntimeError`. We don't catch that error, so it goes straight through `extract` to whoever called us. The comment says so, because otherwise the next reader might think it was forgotten.

**The line that's easy to forget is `spent_usd=spent_usd`.** If you leave it out, everything seems to work. But `call_llm` then thinks that nothing has been spent yet, and your limit starts from zero for every page. When I tested this, the original test didn't notice. Now it does.

## Stop 3: check the form

```python
    # 3. Check the form. An answer that does not fit is refused as a whole, never repaired.
    try:
        findings = PageFindings.model_validate_json(answer.text)
    except ValidationError as error:
        problems = [f"{problem['loc']}: {problem['msg']}" for problem in error.errors()]
        trace("refused: the answer does not fit the form", {"problems": problems})
        raise RuntimeError(f"Answer does not fit the form for {page.clean_file}") from error
```

`try` means: attempt this, and if a `ValidationError` comes, don't stop, but do what's under `except`.

When an answer doesn't fit, Pydantic knows exactly what's wrong. We collect that in `problems`, one short text for each problem, and put it in the diary. This is what it looks like for a card with an empty excerpt and nothing else:

```python
from pydantic import ValidationError
from MindMap.tools.extract import PageFindings

broken = '{"concepts": [{"excerpt": ""}], "people": [], "links": []}'
try:
    PageFindings.model_validate_json(broken)
except ValidationError as error:
    for problem in error.errors()[:2]:
        print(f"{problem['loc']}: {problem['msg']}")
```
```text
('concepts', 0, 'excerpt'): String should have at least 1 character
('concepts', 0, 'definition'): Field required
```

You can read the first line as: in `concepts`, item 0, the box `excerpt` should have at least one letter. If this ever happens in a real run, you'll know where to look without opening the saved answer.

After that, we raise our own `RuntimeError`. Why not just let Pydantic's error through? Because in this project, every tool says "this didn't work" in the same way. Whoever runs the tools only has to know one kind of error. The `from error` at the end keeps the original attached, so nothing is hidden.

**Why refuse everything, when only one card is broken?** The rejected alternative is to keep the good cards. But then you'd have a result that looks complete and isn't, and nothing would tell you.

## Stop 4: stamp, save and write it down

```python
    # 4. Add what we know ourselves, then save and trace it. The cost is already in the
    # diary line that call_llm wrote, so it is not repeated in this one.
    result = Extraction(
        source=page.source,
        clean_file=page.clean_file,
        findings=findings,
        cost_usd=answer.cost_usd,
    )
    extracted_file = f"extracted/{Path(page.clean_file).stem}.json"
    (run_dir / extracted_file).parent.mkdir(parents=True, exist_ok=True)
    (run_dir / extracted_file).write_text(result.model_dump_json(indent=2), encoding="utf-8")
    trace(
        "collected the findings",
        {
            "extracted_file": extracted_file,
            "concepts": len(findings.concepts),
            "people": len(findings.people),
            "links": len(findings.links),
        },
    )
    return result
```

First we make the `Extraction`. Look at where each piece comes from: `source` and `clean_file` from the page we were given, `findings` from the model, and `cost_usd` from `call_llm`. The model has no say in the first, second or fourth.

Then we save it. `.stem` is the file name without its folder and ending, so `clean/sourdough.txt` becomes `extracted/sourdough.json`. That way, all the files of one page share a name.

**One thing to know about that name:** if you extract the same page again in the same run, with a different topic or changed instructions, the file is replaced. The model's *answers* aren't lost. They're all kept in `llm/`, each under its own fingerprint. But `extracted/` always shows the latest.

Last comes the diary line, with the three counts. The comment explains why there's no cost in it: `call_llm` has already written that down, and a second time would double your total.

## Try the whole thing

Here's a complete run with a pretend model that has one good card. Paste it into a fresh Python session:

```python
import json
from pathlib import Path
from MindMap.schema import Source, SourceType
from MindMap.tools.extract import extract
from MindMap.tools.read import CleanPage

page = CleanPage(
    source=Source(
        title="How sourdough works",
        url="https://baking.example/sourdough",
        trust_tier=5,
        source_type=SourceType.ARTICLE,
    ),
    text="The wild yeast in the starter makes the dough rise.",
    clean_file="clean/sourdough.txt",
)

def pretend_model(request):
    print("The model was asked.")
    card = {
        "excerpt": "The wild yeast in the starter makes the dough rise.",
        "definition": "Yeast that lives in the starter and makes the dough rise.",
        "name": "wild yeast",
        "other_names": [],
        "said_by": None,
    }
    return {
        "content": [{"type": "text", "text": json.dumps({"concepts": [card], "people": [], "links": []})}],
        "stop_reason": "end_turn",
        "usage": {"input_tokens": 1000, "output_tokens": 500},
    }

run_dir = Path("runs/practice-extract")

for attempt in (1, 2):
    result = extract(
        page, run_dir, topic="how sourdough works", send=pretend_model, model="pretend-model",
        max_tokens=2000, reason="practice", input_usd_per_mtok=2.0, output_usd_per_mtok=10.0,
        max_usd=1.0,
    )
    print(attempt, result.findings.concepts[0].name, "|", result.source.url, "|", result.cost_usd)

for line in (run_dir / "trace.jsonl").read_text().splitlines():
    event = json.loads(line)
    print(event["step"], "|", event["decision"], "|", event["cost_usd"])
```
```text
The model was asked.
1 wild yeast | https://baking.example/sourdough | 0.007
2 wild yeast | https://baking.example/sourdough | 0.0
extract | called the model | 0.007
extract | collected the findings | 0.0
extract | replayed the saved reply | 0.0
extract | collected the findings | 0.0
```

The model was asked once, although we ran it twice. The second time was free. And if you add up the last column of the diary, you get what it really cost.

Then open `runs/practice-extract/extracted/sourdough.json` and look at it. The address is in there, although the pretend model never mentioned it.

If you'd like to break something, change `"stop_reason"` to `"max_tokens"` **and** use a new folder name. (With the old folder, you'd get the saved answer.) You'll see that the perfect card is refused.

## Where this leaves us

`extract` is finished. Whatever happens, you either get a checked result with its source, or a clear error and a line in the diary.

Two things are still open, and each has its place:

- **The excerpts haven't been compared with the page.** Our pretend model could have copied a sentence from anywhere. That's section 05.
- **The instructions haven't met a real model.** That's for when you have an API key.
