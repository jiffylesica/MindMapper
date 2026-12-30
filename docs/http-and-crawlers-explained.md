# HTTP requests and web crawlers, explained

A plain-English guide. It goes with lecture 03, but you can read it on its own.

Every example was run, and its real output is shown. They build on each other, so use one Python session from top to bottom. Nothing here uses the internet.

In the flowcharts, blue is data, purple is work being done, green is a good result and red is a problem.

## 1. The whole idea in one minute

You're collecting recipes from the houses on your street.

**An HTTP request is one knock on one door.** You ask for one thing, you get one answer, and it's over.

**A web crawler is a person who keeps going.** They knock on a door and ask, "Do you know anyone else with recipes?" They write the new addresses in a notebook, go to the next one, and ask again. Nobody tells them where to go. Each house leads to more houses.

```mermaid
flowchart TD
    start["One address<br/>to begin with"]:::input --> take["Take the next address<br/>from the notebook"]:::work
    take --> knock["Knock: one HTTP request"]:::work
    knock --> page["Get the page"]:::good
    page --> links["Find the addresses<br/>written on it"]:::work
    links --> note["Add the new ones<br/>to the notebook"]:::work
    note --> take
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

See the arrow that goes back to the top? **That circle is what makes it a crawler.** The request is only one box inside it.

| In the picture | Technical name |
|---|---|
| A house | A **web page** |
| A house's address | A **URL** |
| One knock and its answer | An **HTTP request** and **response** |
| "Try my neighbour at number 7" | A **link** |
| The person who keeps going | A **web crawler** |
| The notebook of addresses still to visit | The **queue**, also called the frontier |

So they aren't two rival things. **A crawler is a program that makes many HTTP requests, and finds out for itself where to go next.**

## 2. One request

Here is a tiny pretend web. It has four pages, and each one is only a line of text. `<a href="...">` is how a page writes a link:

```python
web = {
    "/home": 'Welcome! <a href="/bread">Bread</a> <a href="/soup">Soup</a>',
    "/bread": 'Flour and water. Goes well with <a href="/soup">soup</a>.',
    "/soup": 'Onions and stock. See also <a href="/pie">pie</a>.',
    "/pie": 'Apples and pastry. Back to <a href="/home">home</a>.',
}

def request(address):
    print("knock:", address)
    return web[address]

print(request("/bread"))
```
```text
knock: /bread
Flour and water. Goes well with <a href="/soup">soup</a>.
```

You asked for one page and got one page. There's a link to `/soup` in it, but nothing happened with that link. **A request never follows links by itself.**

You make requests all day. Each time you open a website, your browser sends one for the page, and then more for its pictures and other parts. But *you* choose which page to open. You are the one who clicks.

(`HTTP` is the name of the rules for asking and answering. Lecture 03, section 5.1, explains the parts of a real request.)

## 3. Finding the links

To go further alone, a program must see the links on a page. Here they are inside `href="..."`:

```python
import re

def find_links(page):
    return re.findall(r'href="(.*?)"', page)

print(find_links(web["/home"]))
```
```text
['/bread', '/soup']
```

`re.findall` finds every piece of text that fits the pattern, and gives back the part in the round brackets.

(Real pages are messier, so real programs use a proper HTML reader. This short version is enough for our four pages.)

## 4. The first crawler

Now we join the two. We need a notebook, `to_visit`, and a loop:

```python
def crawl(first_address, max_pages):
    to_visit = [first_address]
    visited = []
    while to_visit and len(visited) < max_pages:
        address = to_visit.pop(0)
        page = request(address)
        visited.append(address)
        to_visit.extend(find_links(page))
    return visited

crawl("/home", max_pages=8)
```
```text
knock: /home
knock: /bread
knock: /soup
knock: /soup
knock: /pie
knock: /pie
knock: /home
knock: /home
```

**Slowly.**

1. `to_visit` begins with one address.
2. `while` repeats as long as there are addresses left *and* we're under the limit.
3. `.pop(0)` takes the first address out of the notebook.
4. We knock, and note that we've been there.
5. `.extend(...)` adds all the links we found to the end of the notebook.

It works. We gave it **one** address, and it found all the others by itself. That's crawling.

## 5. The trap: going in circles

Look at that output again. It visited `/soup` twice, `/pie` twice and `/home` three times. There are only four pages!

The pie page links back to home, so the crawler starts all over again. Only the limit of 8 stopped it. Without the limit, it would never end.

The cure is to skip any house we've already been to:

```python
def crawl_once(first_address, max_pages):
    to_visit = [first_address]
    visited = []
    while to_visit and len(visited) < max_pages:
        address = to_visit.pop(0)
        if address in visited:
            continue
        page = request(address)
        visited.append(address)
        to_visit.extend(find_links(page))
    return visited

crawl_once("/home", max_pages=8)
```
```text
knock: /home
knock: /bread
knock: /soup
knock: /pie
```

`continue` means "skip the rest, and go on with the next one". Four pages, four knocks, and it stops by itself.

## 6. The bigger trap: the web has no end

Our pretend web has four pages. The real one has many billions, and nearly every page links to others. A crawler that follows *everything* never finishes.

```mermaid
flowchart TD
    a["A recipe page"]:::good --> b["Another recipe"]:::good
    a --> c["The site's shop"]:::bad
    a --> d["A video site"]:::bad
    d --> e["Millions of videos"]:::bad
    c --> f["Thousands of products"]:::bad
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

After two steps, most of these pages have nothing to do with recipes. So a sensible crawler has rules:

| Rule | On the street | Why |
|---|---|---|
| Never visit twice | Cross off each house | Or it goes in circles |
| A limit | "Forty houses, then home" | The web has no end |
| Stay in certain places | "Only this street" | Or it wanders off |
| Wait between requests | Don't run from door to door | Too many requests can overload a site |
| Read `robots.txt` | Read the sign on the gate | The owner says where robots are welcome |

This also explains why `robots.txt` exists. A person visits a few pages. A crawler can ask for thousands, without anyone watching. So site owners needed a way to talk to *programs*.

## 7. Who uses crawlers?

- **Search engines.** This is the best-known use. A search engine can only show you pages it already knows. Its crawlers walk from link to link, all the time, and it makes a huge index from what they find. When you search, it looks in that index. It doesn't run around the web while you wait.
- **AI companies.** They collect text to train models. This is one reason you hear about crawlers so often now. Some of them ask for so much that sites have trouble keeping up.
- **Archives.** They keep copies of old pages.
- **Site owners.** They check their own site for broken links.

A crawler isn't good or bad. It depends on how it behaves and what the pages are used for.

## 8. Words that get mixed up

| Word | What it means | On the street |
|---|---|---|
| **HTTP request** | Asking for one thing | One knock |
| **Bot** or **robot** | Any program that does something online by itself | Any visitor who isn't a person |
| **Crawler** or **spider** | A bot that follows links to find pages | "Who else should I visit?" |
| **Scraper** | A program that takes particular information out of pages | Copying out only the recipe |
| **API** | An entrance made for programs, with tidy answers | A side door with a price list |

**Crawling is about *finding* pages. Scraping is about *taking things out* of them.** Many programs do both.

"Spider" comes from the picture of a spider walking over a web. It's the same thing as a crawler.

## 9. Is MindMapper a crawler?

**No.** Here is the difference:

| | A crawler | MindMapper |
|---|---|---|
| Who chooses the next page? | The links on the last page | A search, and later an agent |
| Does it follow links? | Yes, that's its whole job | No |
| How many pages? | Often thousands or more | At most 40 per run (`max_pages`) |
| Making requests | Yes | Yes |
| Being polite | It should be | Yes |

```mermaid
flowchart TD
    subgraph crawler["A crawler"]
        c1["Page"]:::input --> c2["Its links"]:::input --> c3["More pages"]:::input
        c3 --> c2
    end
    subgraph ours["MindMapper"]
        m1["A topic"]:::input --> m2["search:<br/>a short list"]:::work --> m3["fetch:<br/>one chosen page"]:::work --> m4["read:<br/>the text"]:::good
    end
    classDef input fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef good fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef bad fill:#fee2e2,stroke:#dc2626,color:#111827
```

Each part of our code has its place in this guide:

- `polite_get` makes **one request**, after a pause.
- `fetch` gets **one page**, the one it was told to get.
- `search` uses an **API**. Wikipedia has done the finding for us.
- `read` does the **scraping**: it takes the article's text out of the page.

**So why do we follow the rules for crawlers?** Because MindMapper is still a **bot**: a program asks for the pages, and no person is watching each click. That's why it gives its name, waits, and reads `robots.txt`.

**And Scrapy?** It's a ready-made crawler. It brings the notebook, the loop and the good manners. That's useful when you want to follow links through hundreds of pages. We don't do that yet, which is one reason to stay with `httpx`.

## 10. What a crawler does *not* do

- **It doesn't understand what it reads.** It finds links and collects pages. Whether a page is any good is a separate question.
- **It doesn't find everything.** A page that nobody links to stays hidden from it.
- **It can't open locked doors.** Pages behind a login are out of reach.
- **It doesn't get permission by reading `robots.txt`.** What you may do with a page depends on its licence and terms.

## 11. Cheat sheet

| Question | Answer |
|---|---|
| What is an HTTP request? | Asking for one thing and getting one answer |
| What is a crawler? | A program that repeats: get a page, find its links, visit those |
| What do they have in common? | A crawler is *made of* requests |
| What is the difference? | Who chooses the next page. For a crawler, the links do |
| What does every crawler need? | A notebook, a list of places it has been, limits, and manners |
| Is MindMapper a crawler? | No. It's a polite bot that gets chosen pages |

### Quick questions (optional)

1. You open a news site in your browser and read one article. Is your browser a crawler?
2. A program downloads 500 addresses from a list you typed. Is it a crawler?
3. In `crawl_once`, what would happen if `/pie` linked to a page that isn't in `web`?
4. Later, suppose MindMapper's agent reads a page, sees an interesting link, and chooses to fetch it. Is it a crawler then?

**Answers.**

1. No. You chose the page, and your browser doesn't go on to other articles by itself.
2. Not really. It makes many requests, but it doesn't find new addresses. It's still a bot, so it should still be polite.
3. `web[address]` would stop with a `KeyError`. On the real web you'd get a 404, and a good crawler notes it and goes on.
4. It comes close. It would be following a link, but only one that it picked for a reason. People sometimes call that "focused crawling". The limits and the list of allowed sites then matter even more.

## 12. Further reading

- MDN, how HTTP works: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview
- MDN, what a crawler is: https://developer.mozilla.org/en-US/docs/Glossary/Crawler
- Google, how its search crawls: https://developers.google.com/search/docs/fundamentals/how-search-works
- The `robots.txt` standard: https://www.rfc-editor.org/rfc/rfc9309.html
- Our version of all this: [lecture 03](lectures/03-getting-pages/0-overview.md)
