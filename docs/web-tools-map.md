# Map: how `web.py`, `search.py`, `fetch.py` and `read.py` fit together

A reference for these four files only. All are in `src/MindMap/tools/`. Matches the code on 2026-12-27.

```mermaid
flowchart TD
    search["<b>search.py</b><br/>words in, a list of pages out"]:::work
    fetch["<b>fetch.py</b><br/>one address in, one saved page out"]:::work
    read["<b>read.py</b><br/>one saved page in, clean text out"]:::work
    web["<b>web.py</b><br/>says who we are, waits, asks"]:::shared

    search ==>|"an address<br/>(SearchResult.url)"| fetch
    fetch ==>|"the label of the saved page<br/>(FetchedPage)"| read
    search -.->|"uses polite_get"| web
    fetch -.->|"uses polite_get"| web
    classDef work fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef shared fill:#dbeafe,stroke:#2563eb,color:#111827
```

**How to read it**

| In the diagram | Meaning |
|---|---|
| Thick arrow | A result is handed on to the next tool |
| Dotted arrow | One file uses a function from another |
| Purple | A tool with one job |
| Blue | A shared helper |

**Every connection**

| From | To | What connects them |
|---|---|---|
| `search.py` | `fetch.py` | `search` returns a list of `SearchResult`. The `url` of a chosen one goes into `fetch` |
| `fetch.py` | `read.py` | `fetch` returns a `FetchedPage`, which goes into `read`. `read.py` imports that form from `fetch.py` |
| `search.py` | `web.py` | Calls `polite_get` to ask Wikipedia's search |
| `fetch.py` | `web.py` | Calls `polite_get` for `robots.txt` and for the page |

**Three things to notice**

1. **`read.py` has no arrow to `web.py`.** It never uses the internet.
2. **The tools don't call each other.** `search` never starts `fetch`, and `fetch` never starts `read`. Whoever runs them passes each result along: you for now, and the agent in section 08.
3. **`make_client`, also in `web.py`, is called once by whoever runs the tools.** The client it makes is then given to `search` and `fetch`.
