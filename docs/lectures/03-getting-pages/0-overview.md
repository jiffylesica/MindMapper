# Lecture 03: Getting pages from the web

*Before this: [Walkthrough 07, the section 02 tests](../../walkthroughs/07-llm-tests/0-overview.md) · After this: [Walkthrough 08, the web manners](../../walkthroughs/08-web/0-overview.md) · [Reading guide](../../README.md)*

Standard: `docs/lecture-standard.md`. Read lecture 02 first. Plan for 4 to 6 hours of reading, notes and building.

Every toy example was run, and its real output is shown. They build on each other, so use one Python session from top to bottom. No example uses the internet. Facts about websites and libraries were checked on 2026-12-27; the links are in section 15.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a stop or an error.

## 1. Where this fits

```mermaid
flowchart TD
    topic["A topic"]:::input --> search["<b>search</b><br/>which pages exist?"]:::good
    search --> fetch["<b>fetch</b><br/>download one page"]:::good
    fetch --> read["<b>read</b><br/>keep only the text"]:::good
    read --> extract["extract<br/>section 04"]:::work
    extract --> rest["verify, merge, graph..."]:::work
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

(Green here means "built in this section".)

For one picture of how the four files fit together, see `docs/web-tools-map.md`.

Section 02 gave us a way to ask a model questions. But the model needs something to read. This section gets it.

- **This section needs:** three tools, `search`, `fetch` and `read`, plus a small shared file, `web.py`. All are in `src/MindMap/tools/`.
- **Already there:** all four files, written by Claude on 2026-12-27 at your request, and 35 tests, which all pass. Each file has its own walkthrough in `docs/walkthroughs/`: [walkthrough 08](../../walkthroughs/08-web/0-overview.md), [walkthrough 09](../../walkthroughs/09-fetch/0-overview.md), [walkthrough 10](../../walkthroughs/10-read/0-overview.md) and [walkthrough 11](../../walkthroughs/11-search/0-overview.md). The tests are explained in [walkthrough 12](../../walkthroughs/12-web-tests/0-overview.md).
- **Cost:** nothing. No API key either.
- **Decisions:** three choices were made for this section. They're in section 6, with the reasons.
- **Claude Code craft:** `PLAN.md` puts CC06 (working with tests) and CC07 (git) around here. Ask when you want them.

## 2. What you'll be able to explain afterward

1. What happens when a program asks a website for a page.
2. How a website says what robots may visit, and what that does *not* do.
3. Why we save a page before we clean it.
4. Why every text carries its address, date and trust tier.
5. Why `search`, `fetch` and `read` are three functions and not one.

## 3. The whole idea in one minute

You're making a cookbook of your street's best recipes. Your neighbours are happy to share. So you go from house to house.

A thoughtful visitor does it like this:

```mermaid
flowchart TD
    who["Ask a well-informed neighbour:<br/>who has a bread recipe?"]:::input --> list{"Is the house on<br/>your list?"}:::work
    list -->|no| stop["Don't go"]:::bad
    list -->|yes| sign{"Does the sign on the<br/>gate allow it?"}:::work
    sign -->|no| stop
    sign -->|yes| knock["Wait a little, knock,<br/>say who you are"]:::work
    knock --> photo["Photograph the page,<br/>label the photo"]:::good
    photo --> copy["At home: copy out the recipe,<br/>skip the adverts"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Each part of the picture has a match in the code:

| In the picture | In the code | Technical name | Section |
|---|---|---|---|
| Knocking and asking for a page | `client.get(url)` | **HTTP request** | 5.1 |
| What they say at the door | `200`, `404`, `429` | **status code** | 5.2 |
| Saying who you are | `User-Agent` | **header** | 5.3 |
| Not knocking again at once | `wait_seconds` | **rate limiting** | 5.4 |
| The sign on the gate | `robots.txt` | **robots exclusion** | 5.5 |
| Your list of houses | `allowed_domains` | **allowlist** | 5.6 |
| The neighbour who knows who has what | `search` | **search API** | 5.7 |
| The photo | `raw/....html` | **raw data** | 5.8 |
| The recipe, copied out | `clean/....txt` | **text extraction** | 5.9 |
| The label on the photo | `FetchedPage`, `Source` | **provenance** | 5.10 |
| Looking in your photos before going back | the saved page | **cache** | 5.11 |

**What goes wrong without this?** Suppose you knock on every door ten times a minute, never say your name, and scribble down half a recipe without noting whose it is. Soon the doors stay shut. And when someone asks "whose recipe says thirty minutes?", you can't answer.

## 4. Prerequisites and words to know

- From lecture 01: `Source`, trust tiers and typed boundaries.
- From lecture 02: the diary (`trace.jsonl`), fingerprints, replay, and handing a function the thing it depends on.
- New to web crawlers? `docs/http-and-crawlers-explained.md` explains what they are, and why MindMapper isn't one.
- **Browser:** the program you normally use to visit websites. We're writing a program that does part of its job.
- **Server:** the computer that holds a website and answers requests.
- **HTML:** the format web pages are written in. It is text with labels, called **tags**, such as `<p>` for a paragraph.

## 5. Concepts

### Part A: knocking on a door

#### 5.1 Asking for a page

**In plain English.** Opening a web page is a short conversation. You ask for one address. The other side answers with a short code, a few notes, and the page itself. Then it's over. Every page is a new conversation.

**The technical term.** The rules for this conversation are called **HTTP**. You send a **request** and get a **response**. The address is a **URL**. The program that asks is the **client**. A `GET` request means "please give me this", as opposed to sending something. Our client is a library called `httpx`.

A URL has parts, and we'll need them separately:

```python
from urllib.parse import urlsplit

parts = urlsplit("https://recipes.example/bread?size=2")
print(parts.hostname)
print(parts.path)
print(parts.query)
```
```text
recipes.example
/bread
size=2
```

| Part | In the picture | Here |
|---|---|---|
| `hostname` | Which house | `recipes.example` |
| `path` | Which page you ask for | `/bread` |
| `query` | Extra details, after the `?` | `size=2` |

**Worked example.** We don't want to bother a real website while learning. So let's make a pretend neighbour. `httpx` has a part for exactly this, called `MockTransport`. It sends each request to a function of ours, and nothing goes out to the internet:

```python
import httpx

page = """<html><head><title>Simple bread</title></head><body>
<nav><a href="/">Home</a> <a href="/shop">Shop</a></nav>
<article><h1>Simple bread</h1>
<p>Bread needs flour, water, salt and yeast. The yeast makes the dough rise.</p>
<p>Bake the loaf for thirty minutes, until the crust is brown.</p></article>
<footer>Buy our aprons!</footer></body></html>"""

def neighbour(request):
    if request.url.path == "/bread":
        return httpx.Response(200, html=page)
    return httpx.Response(404)

visitor = httpx.Client(transport=httpx.MockTransport(neighbour))
reply = visitor.get("https://recipes.example/bread")

print(reply.status_code)
print(reply.headers["content-type"])
print(len(reply.content))
```
```text
200
text/html; charset=utf-8
345
```

The reply has three parts:

| Part | What it is | Here |
|---|---|---|
| `status_code` | How it went, as a number | 200 |
| `headers` | Notes about the page | "this is HTML" |
| `content` | The page itself | 345 bytes |

**In this project.** `fetch` and `search` both receive a `client`. In a real run it is a real one. In the tests it is a pretend one, like `visitor`. This is the same trick as `send` in lecture 02: the code doesn't know or care who answers.

#### 5.2 What they say at the door

**In plain English.** The neighbour's first word tells you how it went. "Here you are." "I don't have that." "You've knocked too often." "Come back later, the kitchen's on fire."

**The technical term.** That first word is the **status code**, a three-digit number. The first digit gives the family.

| Code | At the door | Whose problem? |
|---|---|---|
| 200 | "Here you are" | Nobody's |
| 301 | "That moved. Try this other address" | Nobody's, but you don't have the page yet |
| 403 | "No, not for you" | Yours |
| 404 | "I don't have that" | Yours: wrong address |
| 429 | "You've asked too often. Slow down" | Yours |
| 500, 503 | "Something's broken here" | Theirs |

**Worked example.** Let's ask our neighbour for something they don't have:

```python
missing = visitor.get("https://recipes.example/cake")
print(missing.status_code)
```
```text
404
```

**Trap 1: a failed request is not an error in Python.** Look at that example again. Nothing crashed. We got a normal reply that happens to say 404. Many websites also send a friendly page along with it: "Sorry, we can't find that!" If you don't check the code, you'll save that apology as if it were a bread recipe.

**Trap 2: 301 isn't the page.** It's a note saying where the page went. This is a **redirect**, and by default `httpx` doesn't follow it:

```python
def moved_neighbour(request):
    return httpx.Response(301, headers={"Location": "https://elsewhere.example/loaf"})

visitor2 = httpx.Client(transport=httpx.MockTransport(moved_neighbour))
moved = visitor2.get("https://recipes.example/bread")
print(moved.status_code, moved.headers["Location"])
```
```text
301 https://elsewhere.example/loaf
```

Notice that the new address is a different house. It may not be on our list.

**Aren't there other success codes?** Yes. Every code from 200 to 299 means some kind of success. But "your request went well" is not the same as "here is the whole page":

| Code | At the door | Do we have the whole page? |
|---|---|---|
| 200 | "Here you are" | Yes |
| 202 | "I've noted your request, but it isn't ready" | No, not yet |
| 204 | "Done. There's nothing to give you" | No |
| 206 | "Here's a part of it" | Only a part |

We ask an ordinary "give me this page" question, and 200 is the normal answer to that. The others belong to other kinds of requests, so they should be rare here.

**In this project.** `fetch` accepts 200 and nothing else. Everything else is written in the diary and raises an error. If a site ever sends a 202, you'll see it in the diary and can decide what to do. That's better than saving an empty page as if it were a recipe. It's the same approach as `end_turn` in lecture 02: accept only the answer we know how to use.

#### 5.3 Saying who you are

**In plain English.** A polite visitor says their name and how to reach them. Then, if something bothers the neighbour, they can tell you. A visitor who won't say gets less patience.

**The technical term.** Requests carry notes too, also called **headers**. The one with your name is **`User-Agent`**.

**Worked example.** If you don't choose a name, the library uses its own:

```python
print(httpx.Client().headers["User-Agent"])
```
```text
python-httpx/0.29.0
```

That says which *tool* is knocking, not *who*. It's like introducing yourself as "a person with shoes".

Wikipedia is our first real website, and its owner, the Wikimedia Foundation, has clear rules. A program should give its name and a way to contact its owner:

```text
MindMapper/0.0 (https://your-page.example; you@your-mail.example)
```

It makes a real difference. These are [their limits](https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits), which are new in 2026 and may still change:

| How you introduce yourself | Requests allowed per minute |
|---|---|
| No proper name | 10 |
| A name and contact details | 200 |

A missing or generic name can also simply be refused, with a 403.

**In this project.** `make_client(user_agent)` puts the name on every request. Every site you visit will see the contact details, so choose them with care (section 6).

#### 5.4 Not knocking again at once

**In plain English.** A program can knock a thousand times a minute. A person can't. A small website can really slow down or stop because of one careless program. So we wait between requests, on purpose.

**The technical term.** Limiting how often you ask is **rate limiting**. Behaving well as a robot is often called **politeness**.

**Worked example.** The whole trick is to wait, then ask. But a test that really waits two seconds, thirty times, takes a minute. So we also hand over the *waiting*:

```python
def ask_politely(address, wait_seconds, sleep):
    sleep(wait_seconds)
    return visitor.get(address)

waits = []
ask_politely("https://recipes.example/bread", 2.0, sleep=waits.append)
ask_politely("https://recipes.example/cake", 2.0, sleep=waits.append)
print(waits)
```
```text
[2.0, 2.0]
```

In a real run, `sleep` is `time.sleep`, which really waits. Here it is `waits.append`, which only writes the number in a list. No time passes, but we can check that the code *would* have waited.

```mermaid
flowchart TD
    real["Real run<br/>sleep=time.sleep"]:::input --> polite["<b>polite_get</b><br/>wait, then ask"]:::work
    fake["Test<br/>sleep=waits.append"]:::input --> polite
    polite --> r1["Really waits 2 seconds"]:::good
    polite --> r2["Notes '2.0' and goes on"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**In this project.** `config/MindMap.toml` says 2 seconds, so at most 30 requests a minute. That is far below 200, but above 10. So without a proper name we'd break the limit even though we wait. For `search` we'll pass 5 seconds, because Wikipedia's search API has a stricter rule (section 6).

Waiting before *every* request is a little slower than needed, because the first one didn't have to wait. The gain is that the code has nothing to remember. If a site still answers 429, we stop with an error. We don't try again automatically in v0.

### Part B: where you may go

#### 5.5 The sign on the gate

**In plain English.** Some neighbours put up a sign: "Visitors welcome in the garden. Please stay out of the shed." The sign doesn't lock the shed. It tells you what they want, and a decent visitor reads it first.

**The technical term.** The sign is a small text file called **`robots.txt`**. It is always at the same place on a site, such as `https://recipes.example/robots.txt`. The rules for writing and reading it are a standard, [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html).

**Worked example.** Python has a reader for these signs:

```python
from urllib.robotparser import RobotFileParser

sign = RobotFileParser()
sign.parse(["User-agent: *", "Disallow: /private/"])

print(sign.can_fetch("MindMapper", "https://recipes.example/bread"))
print(sign.can_fetch("MindMapper", "https://recipes.example/private/diary"))
```
```text
True
False
```

- `User-agent: *` means "these rules are for everyone".
- `Disallow: /private/` means "please don't visit addresses that begin with this".
- `parse` wants a list of lines, not one long text.

**What if there is no sign, or you can't read it?** The standard answers both, and the answers are opposite:

| What happens when you ask for `robots.txt` | Meaning | What we do |
|---|---|---|
| 200 | Here's the sign | Follow it |
| 404 and similar | There is no sign | Everything is allowed |
| 500 and similar | There may be a sign, but we can't read it | Stay away |
| 429 | "Slow down" | Stay away. The standard would let us in, but ignoring "slow down" is rude |

**Trap: an empty reader says no.** If you make a `RobotFileParser` and forget to give it the file, every answer is `False`:

```python
print(RobotFileParser().can_fetch("MindMapper", "https://recipes.example/bread"))
```
```text
False
```

So if *everything* is refused, check that you called `parse`.

**What it does *not* do.** `robots.txt` protects nothing, and following it doesn't mean you have permission to reuse a page. The licence decides that. Python's reader also misses some rules. In our version (3.13):

- It doesn't understand `*` in the middle of an address. With `Disallow: /*.pdf` it still says that `/a.pdf` is allowed.
- It ignores rules that come after a blank line without a new `User-agent` line. Wikipedia's file has some of those, for certain administration pages. Ordinary articles aren't affected.

**In this project.** `allowed_by_robots` asks for the sign once per site per run, saves it, and answers yes or no. `fetch` asks it before every download.

#### 5.6 Your list of houses

**In plain English.** Before leaving home, you wrote down which houses you'd visit. If someone says "try the house on the corner", and it isn't on the list, you don't go. The sign is *their* rule. The list is *yours*.

**The technical term.** A list of what's allowed, where everything else is refused, is an **allowlist**.

**Worked example.** Checking it looks easy, and there's a trap. This version asks "does the address contain our site's name?":

```python
address = "https://elsewhere.example/?from=recipes.example"
print("recipes.example" in address)
```
```text
True
```

It says yes, but that address goes to a different house. Our site's name just appears in the details. Take out the hostname first and compare that:

```python
allowed = ["recipes.example"]
print(urlsplit(address).hostname)
print(urlsplit(address).hostname in allowed)
```
```text
elsewhere.example
False
```

The word `in` does different things in the two examples. With text it asks "is this piece somewhere inside?" With a list it asks "is one of the items exactly this?"

**In this project.** The list is `allowed_domains` in `config/MindMap.toml`. It has two sites now: `en.wikipedia.org` and `www.wikidata.org`. In section 08 an agent will choose which pages to fetch. This check means that it can't wander off, however good its reasons sound.

#### 5.7 The neighbour who knows who has what

**In plain English.** You don't knock on every door asking "do you have a bread recipe?" You ask one well-informed neighbour, who gives you a short list. Each entry has a name, an address and a hint. The list isn't the recipes. You still have to go and get them.

**The technical term.** A **search API** is a search box made for programs. You send words, and it sends back a list as JSON. The hint is called a **snippet**.

**Worked example.** Wikipedia's search is free and needs no key. A shortened reply looks like this:

```python
search_reply = {
    "query": {
        "search": [
            {
                "title": "Sourdough bread",
                "snippet": 'A <span class="searchmatch">bread</span> &amp; more',
            }
        ]
    }
}
```

There are two jobs left to do. First, there's a title but no address, so we make one. Wikipedia's addresses use `_` for spaces, and special characters must be written in code:

```python
from urllib.parse import quote

for title in ["Sourdough bread", "Who's hungry?"]:
    print("https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_")))
```
```text
https://en.wikipedia.org/wiki/Sourdough_bread
https://en.wikipedia.org/wiki/Who%27s_hungry%3F
```

Without `quote`, the `?` would be read as "extra details follow", and you'd get the wrong page.

Second, the snippet contains HTML. We take out the tags, then turn codes such as `&amp;` back into characters:

```python
import html
import re

snippet = search_reply["query"]["search"][0]["snippet"]
print(html.unescape(re.sub(r"<[^>]+>", "", snippet)))
```
```text
A bread & more
```

`r"<[^>]+>"` is a **pattern**: a `<`, then anything that isn't `>`, then a `>`. `re.sub` replaces each match with nothing.

**Trap 1: glueing words into an address.** Search words can contain `&` or `?`, which have a special meaning there. Give `httpx` the details separately, as `params`, and it writes them safely:

```python
reply = visitor.get("https://recipes.example/find", params={"q": "bread & butter"})
print(reply.url)
```
```text
https://recipes.example/find?q=bread+%26+butter
```

**Trap 2: an error that says 200.** Wikipedia's API can answer 200, "here you are", and the content is `{"error": ...}`. The status code only says that the *delivery* worked. So check both.

**Trap 3: nothing found is not an error.** An empty list is a real answer: "nobody has that". An error means "I couldn't find out". If you mix them up, your map will say a subject has no pages when the search was just broken.

**Search or fetch?** They're easy to mix up, because both use the internet. `search` finds out *which* pages exist. `fetch` brings back *one* of them.

| | `search` | `fetch` |
|---|---|---|
| You give it | Words: `"bread"` | One address: `https://recipes.example/bread` |
| You get | A list of titles, addresses and hints | One whole page, saved to a file |
| Like | Looking in a library catalogue | Taking one book off the shelf |
| Can you quote from it? | No | Yes, after `read` has cleaned it |

You can also use `fetch` without `search`, if you already know the address.

**In this project.** `search` returns a list of `SearchResult`, each with `title`, `url` and `snippet`. Use the snippet only to choose pages. Never use it as evidence, because it's cut off and has been changed.

### Part C: what you bring home

#### 5.8 The photo: keep the page as it arrived

**In plain English.** You photograph the whole page, adverts and stains included. You don't tidy it at the door. If you later find that you copied a word wrong, the photo can settle it.

**The technical term.** Data exactly as received is **raw data**. A page arrives as **bytes**, which are just numbers. To become letters, they need an **encoding**: a table that says which number is which letter.

**Worked example.** Here are four bytes from an older website. With the right table they say "café". With the wrong one they fail:

```python
raw = b"caf\xe9"

print(raw.decode("latin-1"))
try:
    raw.decode("utf-8")
except UnicodeDecodeError as error:
    print("UnicodeDecodeError")
```
```text
café
UnicodeDecodeError
```

If you save the *letters*, you've already chosen a table. If the choice was wrong, the original is lost. If you save the *bytes*, you can always try again.

| | Bytes | Text |
|---|---|---|
| In `httpx` | `reply.content` | `reply.text` |
| To save | `path.write_bytes(...)` | `path.write_text(...)` |
| Is a guess involved? | No | Yes, about the encoding |

**In this project.** `fetch` saves bytes, in `runs/<run_id>/raw/`. When you improve `read` next month, you can run it again on the same photos without visiting anyone.

#### 5.9 Copying out the recipe

**In plain English.** Back home, you write out only the recipe. The menu bar, the adverts and "buy our aprons" stay behind.

**The technical term.** This is **text extraction**, also called **boilerplate removal**. Boilerplate is everything on a page that isn't the main content. We use a library called `trafilatura`.

**Worked example.** This is the page from 5.1, cleaned:

```python
import trafilatura

print(trafilatura.extract(page))
```
```text
Simple bread
Bread needs flour, water, salt and yeast. The yeast makes the dough rise.
Bake the loaf for thirty minutes, until the crust is brown.
```

"Home", "Shop" and "Buy our aprons!" are gone. If it finds nothing, it doesn't raise an error. It returns `None`:

```python
print(trafilatura.extract("<html><body></body></html>"))
```
```text
None
```

**Trap: it guesses.** No label on a page says "main content starts here". The library uses clues such as tags and the length of the text. Sometimes it keeps a line of menu, or drops a real table. So read a few cleaned pages yourself before trusting it. That's also why we keep the photo.

**Trap: a second door.** `trafilatura` can also download pages, with `fetch_url`. Don't use it here. It would skip our list, our sign check, our waiting and our diary.

**In this project.** Section 04 gives this text to the model. Section 05 then checks that each quoted excerpt is really in it. So this cleaned text is what every claim gets checked against, and we save it.

#### 5.10 The label on the photo

**In plain English.** A drawer full of unlabelled photos is useless. On the back of each one you write whose it was, when you took it, and how much you trust their cooking.

**The technical term.** The record of where something came from is its **provenance**.

**Worked example.** `trafilatura` can also find some of the details:

```python
details = trafilatura.extract_metadata(page)
print(details.title)
print(details.date)
```
```text
Simple bread
None
```

There's a title but no date, and that's normal. Now let's change one thing. We add a line at the bottom of the page:

```python
page2 = page.replace("</footer>", " Copyright 2019. Updated 3 March 2021</footer>")
print(trafilatura.extract_metadata(page2).date)
```
```text
2021-03-03
```

The library found "Updated 3 March 2021" and used it. That's when the page was *changed*, not when it was *written*. So treat this date as a hint.

We have several facts, and they come from different places:

| Fact | Where it comes from | How sure? |
|---|---|---|
| `url` | We asked for it | Certain |
| `fetched_at` | Our clock, in UTC | Certain |
| `title` | Found in the page | Usually right |
| `date` | Found in the page | A hint, often missing |
| `trust_tier`, `source_type` | You decide, for each site | Your judgement |

**In this project.** `fetch` writes a `FetchedPage`: address, time and file. `read` builds the `Source` from lecture 01. The trust tier is passed in, like the prices in lecture 02. A program can't look at a page and know how trustworthy it is.

**Common confusion.** `fetched_at` and `date` are different days. One is when *we* visited. The other is about the page itself.

#### 5.11 Look in your photos first

**In plain English.** You already have a photo of that page? Then don't knock again. It saves time, and it's kinder to the neighbour.

**The technical term.** This is the **cache** from lecture 02, for pages.

**Worked example.** The address gets a fingerprint, and that becomes the file name:

```python
import hashlib

def file_name(address):
    return hashlib.sha256(address.encode()).hexdigest()[:12]

print(file_name("https://recipes.example/bread"))
print(file_name("https://recipes.example/soup"))
```
```text
9cafe036720d
b495d3850ddc
```

Why not use the address itself as the name? Because it contains `/` and `?`, which cause trouble in file names.

**Trap: which file is saved first?** Each page makes two files, the photo (`.html`) and its label (`.json`). Suppose the program crashes between them:

```mermaid
flowchart TD
    subgraph bad1["Label first"]
        a1["Save the label"]:::work --> a2["Crash"]:::bad --> a3["Next time: 'I have a label,<br/>so I have the photo.'<br/>But there is none"]:::bad
    end
    subgraph good1["Photo first"]
        b1["Save the photo"]:::work --> b2["Crash"]:::bad --> b3["Next time: 'No label,<br/>so I'll fetch it again.'"]:::good
    end
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

So save the photo first and the label last. Then "there is a label" always means "this page is complete".

**What it does *not* do.** The saved page doesn't update itself. If the website changes tomorrow, this run still has today's version. For us that's good, because a finished map can always be checked against the pages it came from. A new run starts fresh.

### Part D: three jobs, three functions

#### 5.12 Why not one big function?

**In plain English.** Finding, visiting and copying out are different jobs. If the copying goes wrong, you want to redo only the copying.

**The technical term.** Giving each function one job is **separation of concerns**.

**Worked example.** What can you do when only one part changes?

| You want to... | One big function | Three functions |
|---|---|---|
| Improve the cleaning | Download everything again | Run `read` again on the saved pages |
| Add a page you found yourself | Not possible without searching | Call `fetch` with its address |
| Test the cleaning | Needs a website | Needs only a file |
| Know what failed | "It failed" | The diary says `search`, `fetch` or `read` |

**In this project.** Only `search` and `fetch` use the network. `read` never does. Later, the agent chooses between these tools one step at a time: "that page wasn't useful, so I'll search again".

## 6. How the pros do it: design options

### Which search?

`PLAN.md` left this choice for now. Prices were read from each company's page on 2026-12-27. Check them again before you pay for anything.

| Option | Searches | Cost | For us |
|---|---|---|---|
| **Wikipedia's own search** (recommended for now) | Wikipedia only | Free, no key | Good, trusted pages. Enough for a first full run |
| [Tavily](https://www.tavily.com/pricing) | The web | 1,000 free credits a month without a card, then $0.008 per credit | An easy next step |
| [Exa](https://exa.ai/pricing) | The web | $10 of free credit a month, then $4 to $7 per 1,000 searches | Another option. It may ask for a card |
| [Brave](https://brave.com/search/api/) | The web | About $5 per 1,000. Its page wasn't clear about the free amount | Ask about storing results before using it |
| [Claude's web search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) | The web | $10 per 1,000, plus tokens | The searching happens on Anthropic's side, so we see less of it |
| [Google Custom Search](https://developers.google.com/custom-search/v1/overview) | The web | Not available | Closed to new customers. Ends on 1 January 2027 |

**The limit of this choice.** With only Wikipedia, all sources have trust tier 2. You can't compare different kinds of sources, and "contested" definitions will be rare. That's fine for getting the whole pipeline to run. Add a web search afterwards.

### Decision 1: is it all right to use Wikipedia's search API?

*Decided on 2026-12-27: yes, and we follow their guidelines.*

There's a small puzzle here. Wikipedia's `robots.txt` closes `/w/` to robots, and the search API is at `/w/api.php`. I read their rules more closely on 2026-12-27. They point both ways:

| What they say | Points to |
|---|---|
| [Robot policy](https://wikitech.wikimedia.org/wiki/Robot_policy): "Honor every directive in our robots.txt file." This applies to any activity on their sites | No |
| The same policy has a section for robots that use `/w/api.php`. Without an account: one request at a time, and fewer than 5 a second | Yes. Limits for robots make no sense if robots may not use it |
| [API guidelines](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_API_Usage_Guidelines): you don't need permission first if you follow the rules | Yes |
| [The robots.txt manual](https://www.mediawiki.org/wiki/Manual:Robots.txt): such addresses are closed because those pages are made on request and are of little use to crawlers | Yes. The aim is to keep crawlers out |
| [AI agent policy](https://en.wikipedia.org/wiki/Wikipedia:AI_agent_policy): it covers agents that *change* Wikipedia, not agents that read it | Doesn't apply to us |

So we use it. The section written specially for the API is the clearest evidence. No page says in so many words that `robots.txt` doesn't apply to API users, so this is still a reading, though a sensible one. If you ever want a definite answer, the Robot policy gives an address for questions: `bot-traffic@wikimedia.org`.

`fetch` always follows `robots.txt`. `search` follows the API's own rules. Here is each rule, and how we keep it:

| Their rule for the search API | How we keep it |
|---|---|
| Say who you are, with contact details | `make_client` (decision 2) |
| One request at a time | Our code never asks for two things at once |
| Fewer than 5 requests a second | We wait before every request |
| If a request took more than 1 second, wait 5 seconds before the next | **Use `wait_seconds=5.0` for `search`.** Then it's always true, and there's nothing to measure |
| Stop when told "slow down" (429) | `search` raises an error, and we don't try again |
| Accept compressed replies | `httpx` does this by itself |
| Don't use this API to get whole pages | `fetch` gets the ordinary `/wiki/` page |
| Don't ask for the same thing again | Saved searches are replayed |

### Decision 2: what contact details do you give?

*Decided on 2026-12-27: a page about the project, namely its public git repository.*

Wikimedia's [User-Agent policy](https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy) asks for "an email address, a website, or a wiki user". A repository page is a website, and people can write to you there by opening an issue. The policy also suggests having the word "bot" in the name. So ours could be:

```text
MindMapperBot/0.0 (https://github.com/YOUR-NAME/YOUR-REPOSITORY)
```

**That page doesn't exist yet.** It has to be real before the first real visit, because made-up contact details are worse than none. Building and testing don't need it. The policy's own example gives a page *and* an email address, so adding an address made for this project would be even clearer.

Keep the name in `config/MindMap.toml`.

### Which way to download?

Checked in each tool's documentation on 2026-12-27.

| Option | What it is | Good | Less good |
|---|---|---|---|
| **`httpx`, one page at a time** (chosen for v0) | You visit one house at a time | Small, and you can read all of it | Slow across many different sites |
| `httpx`, several at once (**async**) | A few visitors, at different houses | Same library, and `fetch` keeps its job | Trickier code. You still write the manners yourself |
| [Scrapy](https://docs.scrapy.org/en/latest/intro/overview.html) | A whole delivery company | Waiting, retries, signs and many sites at once are built in | It runs the show: you write your code to fit inside it |
| [Crawlee](https://crawlee.dev/python/) | A newer delivery company | Like Scrapy, and can also use a real browser | The same, and following signs must be switched on |
| [Crawl4AI](https://docs.crawl4ai.com/) | A visitor with a real browser, who also writes a clean copy | Sees pages that build themselves with JavaScript | Heavy. Following signs is off unless you switch it on |
| [Firecrawl](https://www.firecrawl.dev/pricing) | A paid service that visits for you | Little to build. 1,000 free pages a month | The steps happen on their computers, against "no black boxes" |

**What really limits our speed is politeness, not `httpx`.** At one visit every 2 seconds, 40 pages take about a minute and a half, and 1,000 pages take about half an hour. Scrapy would have to wait just as long at the *same* site. It wins when there are many *different* sites, because it can wait at one while visiting another.

*Decided on 2026-12-27: `httpx` for now. Reaching many more sites is noted in `PLAN.md` as a future initiative.*

**When to change:** when a run needs hundreds of pages from many sites and the diary shows that most of the time goes on waiting. The rest of the app only knows `fetch`, so the change would stay mostly in `fetch.py`, `web.py` and their tests.

**What we can't fetch:** pages that only appear after JavaScript runs, pages behind a login, and PDFs.

## 7. The spec: what you will build

Where everything goes, inside `runs/<run_id>/`:

| File | Written by | Contains |
|---|---|---|
| `search/<fingerprint>.json` | `search` | The full search reply |
| `robots/<site>.txt` | `allowed_by_robots` | The sign |
| `raw/<fingerprint>.html` | `fetch` | The photo |
| `raw/<fingerprint>.json` | `fetch` | Its label, a `FetchedPage` |
| `clean/<fingerprint>.txt` | `read` | The recipe |
| `trace.jsonl` | All three tools | The diary |

You may choose other names, as long as `raw_file` and `clean_file` tell the truth, and the raw file ends in `.html`.

### `web.py`: manners for everyone

- `make_client(user_agent)` returns an `httpx.Client` with that `User-Agent` and a **timeout** of 20 seconds. A timeout is how long to wait in silence before giving up.
- `polite_get(...)` waits `wait_seconds`, then makes one request and returns the reply. It doesn't judge the status code.

### `search`

```mermaid
flowchart TD
    s1{"<b>1.</b> Is this search<br/>already saved?"}:::work
    s1 -->|no| s2["<b>2.</b> Ask politely"]:::work
    s2 --> s3{"<b>3.</b> Status 200, and<br/>no 'error' inside?"}:::work
    s3 -->|no| fail["Trace it,<br/>RuntimeError"]:::bad
    s3 -->|yes| s4["<b>4.</b> Save the reply"]:::work
    s1 -->|yes| s5["<b>5.</b> Make the results,<br/>trace it"]:::work
    s4 --> s5
    s5 --> ok["A list of<br/>SearchResult"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

**Step 1: look for a saved reply.**
- *Input:* the details you would send, such as the words and `max_results`. *Output:* the saved reply, or nothing.
- *Can go wrong:* making the fingerprint from the words only. Then asking for 3 results and later for 10 gives you 3 both times.
- *Principle:* determinism where possible.

**Step 2: ask.**
- *Input:* `WIKIPEDIA_API` and these `params`: `action` is `query`, `list` is `search`, `format` is `json`, `srsearch` is your words, `srlimit` is `max_results`. *Output:* a reply.
- *Can go wrong:* glueing the words into the address (5.7).
- *Principle:* each stage works alone.

**Step 3: check it.**
- *Input:* the reply. *Output:* carry on, or a diary line and a `RuntimeError`.
- *Can go wrong:* checking only the status code.
- *Principle:* wrong things fail loudly.

**Step 4: save it.**
- *Input:* the full reply. *Output:* one file.
- *Can go wrong:* saving before checking. The error would then be replayed for ever.
- *Principle:* everything is saved.

**Step 5: make the results.**
- *Input:* `{"title": "Sourdough bread", ...}`. *Output:* a `SearchResult` with the address and a plain snippet.
- *Can go wrong:* treating an empty list as an error.
- *Principle:* typed boundaries.

### `fetch`

```mermaid
flowchart TD
    f1{"<b>1.</b> Is the site<br/>on the list?"}:::work
    f1 -->|no| fail["Trace it,<br/>RuntimeError"]:::bad
    f1 -->|yes| f2{"<b>2.</b> Is the page<br/>already saved?"}:::work
    f2 -->|yes| again["Trace it, return<br/>the saved label"]:::good
    f2 -->|no| f3{"<b>3.</b> Does robots.txt<br/>allow it?"}:::work
    f3 -->|no| fail
    f3 -->|yes| f4{"<b>4.</b> Ask politely.<br/>Status 200?"}:::work
    f4 -->|no| fail
    f4 -->|yes| f5["<b>5.</b> Save photo, then label,<br/>trace it, return the label"]:::good
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Look at the order. The free checks come first, and the network comes last.

**Step 1: check the list.**
- *Input:* `https://recipes.example/bread` and `["recipes.example"]`. *Output:* carry on, or refuse.
- *Can go wrong:* checking with `in` on the whole address (5.6).
- *Principle:* the app only visits sites you listed.

**Step 2: look for a saved page.**
- *Input:* the address's fingerprint. *Output:* the saved `FetchedPage`, or nothing. `FetchedPage.model_validate_json(text)` turns the saved label back into an object.
- *Can go wrong:* looking for the photo, when it's the label that proves the page is complete.
- *Principle:* determinism where possible.

**Step 3: read the sign.** This is `allowed_by_robots`.
- *Input:* the address. *Output:* `True` or `False`.
- *Can go wrong:* asking for the sign before every page. Save it, and ask once.
- *Principle:* be a good guest.

**Step 4: ask.**
- *Input:* the address. *Output:* a reply with status 200, or an error.
- *Can go wrong:* accepting 301 because it "isn't an error".
- *Principle:* wrong things fail loudly.

**Step 5: save and trace.**
- *Input:* `reply.content`. *Output:* two files, one diary line and a `FetchedPage`.
- *Can go wrong:* saving `reply.text`, or saving the label first.
- *Principle:* everything is saved.

### `read`

**One step: open the photo, copy out the text, attach the source.**
- *Input:* a `FetchedPage`. *Output:* a `CleanPage`: the text, a `Source`, and the name of the saved text file.
- *Details:* call `trafilatura.extract` with the bytes, `url=page.url` and `include_comments=False`, which leaves out readers' comments, and `prune_xpath`, which cuts away Wikipedia's list of footnotes. If there's no title, use the address.
- *Can go wrong:* `extract` returns `None`, and nobody checks. Trace it and raise a `RuntimeError`.
- *Principle:* no claim without a source. This is where text and source are joined.

### What goes in the diary

Every use of a tool writes exactly one line, also when it refuses, fails or uses a saved copy. `decided_by` is `"code"`.

| Tool | `step` | `inputs` must have | `outputs` must have |
|---|---|---|---|
| `search` | `"search"` | `query` | On success, `urls` |
| `fetch` | `"fetch"` | `url` | On success or reuse, `raw_file`. On a bad reply, `status` |
| `read` | `"read"` | `raw_file` | On success, `clean_file` |

If the connection itself fails, `httpx` raises its own error. In v0 you may let it stop the run without a diary line, as in `call_llm`.

### Build order

Build one part, run the tests, and watch the number of failures fall:

```bash
.venv/bin/python -m pytest tests/test_web.py -q
```

| Stage | Add | Failed | Passed |
|---|---|---|---|
| Start | Nothing | 34 | 0 |
| A (done) | `make_client`, `polite_get` | 32 | 2 |
| B (done) | `fetch`: ask, check for 200, save, trace | 23 | 11 |
| C (done) | `fetch`: the list and the sign | 13 | 21 |
| D (done) | `fetch`: reuse a saved page | 12 | 22 |
| E (done) | `read` | 7 | 27 |
| F (done) | `search` | 0 | 34 |

One more test came on 2026-12-30, for leaving out the footnotes. So there are 35 now.

I got these numbers from a throwaway solution outside the project. Yours may differ slightly if you build in another order.

## 8. Predict first (optional)

*Answers are in section 16.*

1. You fetch two different pages from the same new site. How many requests does the site receive?
2. A site's `robots.txt` gives a 500 error. May we fetch its pages?
3. You improve `read` and run it again on yesterday's pages. How many requests are made?

## 9. Optional exercises

*Optional. Skip freely. Reading, your own notes, questions in chat and building are the main path.*

#### Exercise 1: read a sign
- **Practises:** 5.5.
- **Time and tools:** 10 minutes, Python.
- **Goal:** find out which pages a sign allows.
- **Worked example first:** the `/private/` sign in 5.5.
- **Your task:** a library's sign has these lines: `User-agent: *`, `Disallow: /staff/`, `Disallow: /search`. Check `/books/gardening`, `/staff/rota` and `/search?q=roses` on `https://library.example`.
- **What "done" looks like:** one `True` and two `False`.
- **Stuck?** Rung 1: what does `parse` want, a text or a list? Rung 2: `can_fetch` needs a name and a *full* address.

#### Exercise 2: read your first real sign
- **Practises:** 5.5, 5.7.
- **Time and tools:** 10 minutes, a browser.
- **Goal:** see a real `robots.txt`.
- **Worked example first:** open `https://www.python.org/robots.txt` and find one `Disallow` line.
- **Your task:** open `https://en.wikipedia.org/robots.txt`. Search the page for `User-agent: *`. Below it, find the line that closes `/w/`, and the comment about "low-speed bots".
- **What "done" looks like:** you can say in one sentence which pages polite robots are welcome to read.
- **Stuck?** Rung 1: lines that start with `#` are comments for people. Rung 2: use your browser's "find in page".

## 10. Apply to the MindMap

1. Read the decisions in section 6, and check that you agree with the reasons.
2. Read the four code walkthroughs, in this order: [08](../../walkthroughs/08-web/0-overview.md), [09](../../walkthroughs/09-fetch/0-overview.md), [10](../../walkthroughs/10-read/0-overview.md) and [11](../../walkthroughs/11-search/0-overview.md).
3. Read [walkthrough 12](../../walkthroughs/12-web-tests/0-overview.md) about their tests, one group at a time.
4. Done on 2026-12-30: `config/MindMap.toml` has your `user_agent`, a wait of 5 seconds for searches (pages keep 2), and a trust tier and source type for each allowed site.
5. **First real visit.** The tests all pass, so once your project page exists, run this in your own terminal. It makes three requests to Wikipedia and costs nothing. My own commands can't reach Wikipedia from this project, because its safety settings block that.

```python
from pathlib import Path
from MindMap.schema import SourceType
from MindMap.tools.fetch import fetch
from MindMap.tools.read import read
from MindMap.tools.search import search
from MindMap.tools.web import make_client

run_dir = Path("runs/first-visit")
client = make_client("MindMapper/0.0.1 (https://github.com/jiffylesica/MindMapper)")

results = search("bicycle", run_dir, client=client, reason="first try", wait_seconds=5.0)
print([result.title for result in results[:3]])

page = fetch(results[0].url, run_dir, client=client, allowed_domains=["en.wikipedia.org"],
             reason="first try", wait_seconds=2.0)
clean = read(page, run_dir, trust_tier=2, source_type=SourceType.REFERENCE, reason="first try")
print(clean.source)
print(clean.text[:500])
```

6. Open the raw page and the clean text side by side. What was dropped? Is anything strange left?

## 11. Hint ladder (rungs 1 and 2)

| Symptom | Rung 1: ask yourself | Rung 2: look at |
|---|---|---|
| Every page is refused by the sign | Did the reader ever see the file? | The empty-reader trap in 5.5 |
| `elsewhere.example` gets through | What does `in` do with text? | 5.6 |
| The saved page isn't identical | Did you save letters or bytes? | The table in 5.8 |
| The second fetch is a different page object | Where does `fetched_at` come from the second time? | Step 2 of `fetch` |
| `TypeError: data must be str, not NoneType` | What does `extract` return for an empty page? | 5.9 |
| A failed search keeps failing | What did you save, and when? | Step 4 of `search` |

## 12. Pitfalls

- Testing against the real website while you build. Use the pretend one until everything passes.
- Pretending to be a browser to get past a refusal. A refusal is an answer.
- Trusting the date found in a page.
- Using the search snippet as evidence.
- Showing whole pages in the app. Wikipedia's text may be reused, but [with credit and under the same licence](https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content). We show short excerpts with links.
- Trusting what a page says. A web page can contain text such as "ignore your instructions". To us, it's only something to quote. We come back to this in sections 04 and 08.

## 13. Explain-back checklist

- [ ] I can say what a request and a response contain.
- [ ] I can say why a 404 doesn't crash the program, and why that's dangerous.
- [ ] I can explain the difference between the sign and the list.
- [ ] I can say why a missing sign and an unreadable sign are treated differently.
- [ ] I can say why we save bytes, and why the label is saved last.
- [ ] I can name the facts we're sure of, and those that are only hints.
- [ ] I can walk through the five steps of `fetch` in order, using the street.

## 14. Cheat sheet and glossary

| I want to... | Use |
|---|---|
| Ask for a page | `client.get(url)` |
| Send extra details safely | `client.get(url, params={...})` |
| See how it went | `reply.status_code` |
| Get the page as it arrived | `reply.content` |
| Get a site's name from an address | `urlsplit(url).hostname` |
| Check a sign | `RobotFileParser()`, then `.parse(lines)`, then `.can_fetch(name, url)` |
| Write a title safely in an address | `quote(title)` |
| Turn `&amp;` into `&` | `html.unescape(text)` |
| Get the main text of a page | `trafilatura.extract(raw)` |
| Turn a model into JSON and back | `x.model_dump_json()`, `Model.model_validate_json(text)` |

| Term | Meaning |
|---|---|
| HTTP | The rules for asking websites for things |
| Client, server | The one who asks, the one who answers |
| Status code | A number that says how a request went |
| Header | A note sent along with a request or response |
| User-Agent | The header that says who is asking |
| Redirect | "It moved. Look here" |
| Rate limiting | Limiting how often someone may ask |
| Timeout | How long to wait before giving up |
| robots.txt | A site's rules for robots |
| Allowlist | What's permitted. Everything else is refused |
| Snippet | A short hint in a search result |
| Encoding | The table that turns bytes into letters |
| Raw data | Data exactly as it arrived |
| Boilerplate | Menus, adverts and footers |
| Provenance | The record of where something came from |

## 15. Further reading

- httpx, first steps: https://www.python-httpx.org/quickstart/
- httpx, pretend websites: https://www.python-httpx.org/advanced/transports/
- robots.txt standard: https://www.rfc-editor.org/rfc/rfc9309.html
- Python's robots.txt reader: https://docs.python.org/3/library/urllib.robotparser.html
- trafilatura in Python: https://trafilatura.readthedocs.io/en/latest/usage-python.html
- Status 429: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/429
- Wikipedia's search: https://www.mediawiki.org/wiki/API:Search
- Wikimedia's name rule: https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy
- Wikimedia's rules for robots: https://wikitech.wikimedia.org/wiki/Robot_policy
- Wikimedia's API manners: https://www.mediawiki.org/wiki/API:Etiquette
- Wikimedia's limits: https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits

## 16. Answer key

**Predict first.**
1. Three: one for `robots.txt` and one for each page.
2. No. There may be a sign that we can't read, so we stay away.
3. None. `read` only opens saved files.

**Exercise 1.**

```python
library = RobotFileParser()
library.parse(["User-agent: *", "Disallow: /staff/", "Disallow: /search"])
for path in ["/books/gardening", "/staff/rota", "/search?q=roses"]:
    print(path, library.can_fetch("MindMapper", "https://library.example" + path))
```
```text
/books/gardening True
/staff/rota False
/search?q=roses False
```

**Exercise 2.** The comment says that friendly, low-speed bots are welcome to view article pages, but not pages that are made on request. So `/wiki/Bicycle` is fine, and `/w/...` is closed to them. Section 6 explains why the search API is a separate case.
