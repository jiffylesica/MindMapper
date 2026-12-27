# Part 1: Ask for a form

*Lecture 04 · [Overview](../04-extraction.md) · Next: [Part 2, Make it show the sentence](2-show-the-sentence.md)*

**The question for this part:** how do we get an answer that a program can use?

## Why a chat message is no use to us

In the overview, the model answered with a friendly paragraph. You can read it and pick out the concepts. A program can't. To a program, a paragraph is one long string of letters.

You might think: "I'll search for the word *starter*." But that only works if you know the answer beforehand. The next page is about something else, and the model will phrase it differently again.

What a program can use is a value in a known place. If I tell you "the name is in the box called `name`", you can write one line of code that works for every page. So we don't want a better paragraph. We want no paragraph at all. We want a **form**.

## A form, written as text

A model can only send back text. So the form has to be written *as* text, in a way that a program can read. You've used one since section 01: JSON.

Here are two answers with the same information. Let's give both to a program and ask for the name:

```python
import json

chat_answer = "The main idea is the sourdough starter, a fermented mix!"
form_answer = '{"name": "sourdough starter", "definition": "A fermented mix of flour and water."}'

for answer in (chat_answer, form_answer):
    try:
        print("Name:", json.loads(answer)["name"])
    except json.JSONDecodeError as error:
        print("Can't read it:", error)
```
```text
Can't read it: Expecting value: line 1 column 1 (char 0)
Name: sourdough starter
```

`json.loads` turns JSON text into a Python dictionary. The chat answer isn't JSON, so it stops at the very first letter. The form answer works, and it would work in the same way for any page.

## Two ways to get one

**The first way is to ask nicely.** You add a line to your instructions: "Answer in JSON, with a name and a definition." That often works. But sometimes the model is polite and starts with "Sure! Here's your JSON:". Then the first letter is an S, and your program stops. If this happens once in a hundred pages, you'll find out in the middle of a long run.

**The second way is to send the empty form along.** Claude's API has a feature for this, called **JSON outputs**. You describe the form in your request, and the service makes sure that the model's answer follows it. The model isn't just asked to stick to the form. It's held to it while it writes.

We use the second way. Anthropic says that an answer can still fail to fit in rare cases, so we also check it ourselves. We'll come back to that.

## Describing the form

How do you describe an empty form? You already know how. You did it in section 01, with Pydantic:

```python
from pydantic import BaseModel, ConfigDict, Field

class Card(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    definition: str = Field(description="What it is, in one sentence.")
```

This says: a card has two boxes, `name` and `definition`. Both hold text. No other boxes are allowed.

The API doesn't understand Python classes, though. It wants the description in a standard format called **JSON Schema**. Luckily, Pydantic can write that for us:

```python
print(json.dumps(Card.model_json_schema(), indent=2))
```
```text
{
  "additionalProperties": false,
  "properties": {
    "name": {
      "title": "Name",
      "type": "string"
    },
    "definition": {
      "description": "What it is, in one sentence.",
      "title": "Definition",
      "type": "string"
    }
  },
  "required": [
    "name",
    "definition"
  ],
  "title": "Card",
  "type": "object"
}
```

That looks like a lot, so let's find our two boxes in it. They're under `properties`. Each has a type, and `definition` has the little explanation we gave it. The model gets to read that explanation, so it works like small print next to a box on a paper form.

Then there's `required`, which lists the boxes that must be filled in. And `additionalProperties: false` means "no extra boxes". It comes from the `extra="forbid"` in our class. The API insists on that line.

You'll never have to write this by hand. But it's worth having seen it once, because this is what really gets sent.

## The same class checks the answer

Here's the nice part. The class that *made* the form can also *check* it when it comes back:

```python
card = Card.model_validate_json(form_answer)
print(card.name)

from pydantic import ValidationError

try:
    Card.model_validate_json('{"name": "sourdough starter"}')
except ValidationError as error:
    print(error.errors()[0]["loc"], error.errors()[0]["msg"])
```
```text
sourdough starter
('definition',) Field required
```

The first answer becomes a real `Card`. The second has no definition, and Pydantic says so.

So one class does two jobs:

```mermaid
flowchart TD
    model["One Pydantic class"]:::input --> form["Describes the empty form<br/>that we send"]:::work
    model --> check["Checks the filled-in form<br/>that comes back"]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
```

That means the two can never drift apart. If you add a box, it's added to the question and to the check at the same moment.

**But why check, if the service already holds the model to the form?** Two reasons. In rare cases it fails, as we saw. And there are rules the service doesn't enforce. For example, you can say "this text must have at least one letter". The API accepts that rule but doesn't apply it. So an empty box can come back, and only our own check will notice.

## Making the form easy to fill in honestly

Now that we can describe any form, which boxes do we want? This deserves some thought, because a bad form *causes* bad answers.

Think of a paper form that asks for your "middle name", with no way to say you don't have one. People write "none", or a dash, or make something up. The form pushed them to do it.

We want to know who gave a definition, if the page says so. Our page doesn't. So the model needs an honest way to say "nobody". In Pydantic, that's written `str | None`: text, or nothing.

There are two ways to write it, and they look almost the same:

```python
class CanBeSkipped(BaseModel):
    said_by: str | None = None

class MustBeAnswered(BaseModel):
    said_by: str | None

print(CanBeSkipped.model_json_schema().get("required", "nothing is required"))
print(MustBeAnswered.model_json_schema().get("required", "nothing is required"))
```
```text
nothing is required
['said_by']
```

With `= None`, the box can be left out completely. Then you can't tell whether the page didn't say, or whether the model overlooked it. Without `= None`, the box must be answered, and "nothing" is an allowed answer. Anthropic recommends the second, because models sometimes skip a box they're allowed to skip, even when the page has the answer.

So that's our first rule: **every box must be answered, and "nothing" is a fine answer where a page may not say.**

There's a second rule, which is stranger. A model writes from the first box to the last, like you would. Anthropic has seen that a list can stop after its first item if each item *ends* with a long piece of text. So we **end every card with a short box**, such as a name. For a person that looks upside down. For the model it's safer.

## Our three forms

With that, we can read the real ones in `src/MindMap/tools/extract.py`. A map needs concepts, people and links, so there are three cards. This is the most important one:

```python
class FoundConcept(StrictModel):
    excerpt: str = Field(min_length=1, description="Copied word for word from the page.")
    definition: str = Field(min_length=1, description="What it is, using only the excerpt.")
    name: str = Field(min_length=1, description="The usual name, in the singular.")
    other_names: list[str] = Field(description="Other names the page uses. Empty if none.")
    said_by: str | None = Field(description="Who the page says defined it, or null.")
```

`StrictModel` is ours, from section 01. It refuses extra boxes. You can recognise both rules: nothing can be skipped, and the last box is short. The first box, `excerpt`, is what part 2 is about.

`FoundPerson` and `FoundLink` work in the same way. A link says how two concepts are connected, and may only use the four kinds from section 01, such as `is_part_of`. `PageFindings` puts the three lists together, and that's the form we send.

**Why not use `Concept` from section 01?** Because it has boxes that the model has no business filling in, such as `importance` and `ring`. Those are worked out later, from many pages. If you show a model a box, it will put something in it.

## Where this leaves us

We started with a paragraph that no program could use. Now we send an empty form, the service holds the model to it, and our own check has the last word. Whatever page comes in, the name will be in the box called `name`.

We also have the first line of our instructions:

```text
You read one web page and fill in the form with what the page says about a topic.
```

**What we have *not* solved.** The form controls the *shape* of the answer. It says nothing about whether the answer is true. This would pass every check so far:

```python
card = Card.model_validate_json(
    '{"name": "sourdough starter", "definition": "A powder invented on the moon."}'
)
print(card.definition)
```
```text
A powder invented on the moon.
```

It's neat, complete, and nonsense. That's the problem for part 2.

**Next:** [Part 2, Make it show the sentence](2-show-the-sentence.md)
