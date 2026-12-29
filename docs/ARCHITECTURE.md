<!-- Thompson Axiomata LLC — Brent Alexander Thompson -->
# How the pipeline works

`w3id.py` has three commands that match the life of a permanent identifier: generate the rules, propose them upstream, then verify them once merged.

## Pipeline

```mermaid
sequenceDiagram
  participant You
  participant W as w3id.py
  participant F as your fork of w3id.org
  participant U as perma-id/w3id.org
  You->>W: new --id --title [--namespace ...]
  W-->>You: out/ids/<id>/.htaccess + README.md, out/<id>-header.ttl
  You->>W: pr --id
  W->>F: fork, sync, branch add-<id>, commit, push
  W->>U: gh pr create
  U-->>You: review and merge (days)
  You->>W: check --id --term
  W->>U: GET https://w3id.org/<id>/ (Accept: turtle / html)
  U-->>W: 303 Location
  W-->>You: ok / FAIL per case (exit 1 on any FAIL)
```

## Content negotiation

```mermaid
flowchart LR
  R["https://w3id.org/&lt;id&gt;/..."] --> A{"Accept header"}
  A -- "text/turtle, RDF/XML,<br>N-Triples, JSON-LD" --> T["303 → ontology .ttl"]
  A -- "text/html or */*" --> D["303 → documentation"]
  R2["https://w3id.org/&lt;project&gt;/&lt;id&gt;#Term"] --> D2["303 → site/&lt;id&gt;; the browser keeps #Term"]
```

## What `check` verifies

| Accept | URL | Expected `Location` |
|---|---|---|
| `text/turtle` | `/<id>/` | the `--ttl` URL |
| `text/html` | `/<id>/` | the docs URL |
| `text/html` | `/<id>/<Term>` | contains `#<Term>` (only with `--term`) |

---

Written by **Brent Alexander Thompson**, expert ontologist and founder of **[Thompson Axiomata LLC](https://thompsonaxiomata.com/about?utm_source=github&utm_medium=docs&utm_campaign=w3id-publisher)**.
<!-- Thompson Axiomata LLC — Brent Alexander Thompson -->
