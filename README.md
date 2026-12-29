<!-- Copyright © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. All rights reserved. -->
<p align="center"><img src=".github/brand-mark.svg" width="72" alt="Thompson Axiomata"></p>

# w3id-publisher

<p align="center"><b>by <a href="https://thompsonaxiomata.com/about?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Brent Alexander Thompson</a> · <a href="https://thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Thompson Axiomata LLC</a></b><br><a href="https://thompsonaxiomata.com/services/permanent-identifiers?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Permanent IRI service</a> · <a href="https://thompsonaxiomata.com/services?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Services</a> · <a href="https://learn.thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Learn</a> · <a href="https://demo.thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Demos</a> · <a href="https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher">Book a call</a></p>

**Give any ontology a permanent, content-negotiated IRI on [w3id.org](https://w3id.org/) in two commands: one to generate the redirect rules, one to open the registration pull request.**

<p align="center"><img src="docs/demo-output.png" width="860" alt="w3id.py new generating the .htaccess for the PV-Collada ontology"></p>

## Why it matters

Ontology IRIs end up inside data, papers, APIs and partner systems. If they point at a GitHub repo or a company domain, they break the day the files move. [w3id.org](https://w3id.org/), run by the W3C Permanent Identifier Community Group, gives you a stable address that redirects to wherever the ontology lives now. When hosting changes, you update one `.htaccess` file and every IRI ever published keeps working.

This repo is the Thompson Axiomata standard (TA-W3ID-001) for doing that the same way every time, for client and public ontologies.

## How it works

<p align="center"><img src="docs/how-it-works.png" width="860" alt="Publish the ontology, register an .htaccess on w3id.org, and w3id.org 303-redirects RDF clients to Turtle and browsers to the docs"></p>

| Request to `https://w3id.org/<id>/...` | Answer |
|---|---|
| `Accept: text/turtle`, `application/rdf+xml`, `application/n-triples` or `application/ld+json` | `303` to your Turtle file |
| `/<id>/ClassName` from a browser | `303` to `<docs>#ClassName` |
| Anything else | `303` to your documentation |

`303 See Other` is what w3id.org recommends for ontology IRIs (the IRI names a concept; the redirect points at a document about it). Never `301`: browsers cache it for good.

## Quickstart

Needs Python 3.9+ (standard library only). `pr` also needs `git` and the [GitHub CLI](https://cli.github.com/) signed in (`gh auth login`).

```bash
git clone https://github.com/thompson-axiomata/w3id-publisher && cd w3id-publisher

# 1. Generate the header to paste into your ontology, and the project's redirect rules
python w3id.py new --id myonto --title "My Ontology"

# 2. Publish the ontology at https://thompsonaxiomata.com/ns/myonto

# 3. Once per project: review out/ids/thompson-axiomata/, then open the PR to perma-id/w3id.org
python w3id.py pr --id thompson-axiomata

# 4. After it merges, for every ontology
python w3id.py check --id myonto
```

Every ontology lives under one registered project: `https://w3id.org/thompson-axiomata/<id>#Term`. After that registration merges, a new ontology needs steps 1, 2 and 4 only. If the site ever moves, one rule changes and no IRI does.

`pr` stops if the ontology is not live. It then forks `perma-id/w3id.org` to your account (once), syncs the fork, commits `ids/<id>/` on branch `add-<id>` in `work/w3id.org`, pushes and opens the pull request. Rerun it after edits to update the same PR; it titles the PR "Update" when the id already exists upstream.

### Options (`new`)

Only `--id` and `--title` are required. The defaults are in `DEFAULTS` at the top of `w3id.py`. **If you are not Brent Thompson, change them there or pass the flags.**

| Flag | Default | Meaning |
|---|---|---|
| `--id` | required | Lowercase letters, digits, hyphens |
| `--title` | required | Ontology name used in comments, README and the PR |
| `--namespace` | `https://w3id.org/thompson-axiomata/{id}#` | Namespace of the ontology's terms; must end in `#` or `/` |
| `--site` | `https://thompsonaxiomata.com/ns/` | Where the ontologies are hosted: `<site><id>` for people, `<site><id>.ttl` for software |
| `--version` | `1.0.0` | `owl:versionInfo`, and the released copy at `https://w3id.org/thompson-axiomata/<id>/<version>` |
| `--creator` | Brent Thompson | `dcterms:creator` in the header, and the creator shown in the registration |
| `--ttl` | from `--site` | Standalone ids only: HTTPS URL RDF clients are sent to |
| `--docs` | from `--site` | Standalone ids only: HTTPS URL browsers are sent to; terms add `#Term` |
| `--maintainer`, `--org` | Brent Thompson, Thompson Axiomata LLC | Who is responsible for the identifier |
| `--email`, `--github` | brent@thompsonaxiomata.com, TheAlgoDev | Contact details; w3id.org requires the GitHub username |

For a standalone id, pass `--namespace https://w3id.org/<id>/` with `--ttl` and `--docs`. For a client, change the project in `--namespace` and pass `--site`.

`out/<id>-header.ttl` holds the matching `owl:Ontology` block. The tool does not edit your ontology file.

## Checklist before you open the PR

1. **Targets are live.** Both URLs resolve over HTTPS. Reviewers check, and a dead target gets the PR parked.
2. **The name is free.** Browse [`ids/`](https://github.com/perma-id/w3id.org/tree/master/ids) upstream, including case variants. One top-level id per project.
3. **The ontology matches the registration.** Its `owl:Ontology` IRI, `@prefix` and `dcterms:creator` match `out/<id>-header.ttl`.
4. **Run w3id.org's own checks** (optional but fast): in `work/w3id.org`, `(cd tools/check && npm ci)` then `node tools/check/bin/w3id-check.js ids/<id>`.
5. **Only your directory changes.** The PR touches `ids/<id>/` and nothing else.

After merge (usually days, on the maintainers' schedule):

```bash
python w3id.py check --id <id> --term SomeClass
# ok   303 text/turtle  https://w3id.org/<id>/ -> ....ttl
# ok   303 text/html    https://w3id.org/<id>/ -> docs
# ok   303 text/html    https://w3id.org/<id>/SomeClass -> docs#SomeClass
```

`check` exits 1 on any miss, so it can run on a schedule or in CI to catch a broken target.

Then record the persistent IRI in your ontology's README and keep a copy of the `.htaccess` in that repo (for example `w3id/.htaccess`).

## Standalone ontologies

[Follow Brent Thompson’s photovoltaic optics example](docs/standalone-ontologies.md) to generate a registration, route class and version IRIs, and check a standalone ontology before submission.

## Worked example: PV-Collada

[`https://w3id.org/pvcollada/`](https://w3id.org/pvcollada/) is live. It was registered in [perma-id/w3id.org PR #6066](https://github.com/perma-id/w3id.org/pull/6066) for the [PV-Collada ontology](https://github.com/thompson-axiomata/pvcollada-onto), an OWL 2 model of the open [PV-Collada 2.0 schema](https://github.com/pvlib/pvcollada) from pvlib. The rules as merged are in [`examples/pvcollada/.htaccess`](examples/pvcollada/.htaccess); the template here is the same pattern updated to w3id.org's current rules (no `Options` line, term-level links).

## What's inside

| Path | Purpose |
|---|---|
| `w3id.py` | The pipeline: `new` (generate), `pr` (fork, branch, commit, push, open PR) and `check` (verify the live redirects) |
| `template/.htaccess` | Content-negotiation rules with the contact block w3id.org requires |
| `template/project/` | The same two files for a project that holds many ontologies (the default) |
| `template/README.md` | Identifier and contact README placed beside the rules |
| `examples/pvcollada/` | The live PV-Collada rules, as merged upstream |
| `docs/` | The figures on this page |

## Design notes

Diagrams of the rules and data flow are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Troubleshooting

- **500 on every URL under your id:** an `.htaccess` syntax error. Run w3id.org's checker or its [local Apache guide](https://github.com/perma-id/w3id.org/blob/master/docs/guides/local-server.md).
- **Browser gets Turtle:** some tools send `*/*` with RDF types first; test with explicit `Accept` headers as above.
- **`gh: not logged in`:** run `gh auth login` and retry `pr`.

> **Thompson Axiomata LLC** registers and maintains permanent identifiers for client and public ontologies, usually as part of an ontology engagement. [See the service](https://thompsonaxiomata.com/services/permanent-identifiers?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher) or [talk to Brent Alexander Thompson](https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher).

---

Created and maintained by **Brent Alexander Thompson**, expert ontologist and founder of **[Thompson Axiomata LLC](https://thompsonaxiomata.com/?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher)**: data governance, ontology and AI consulting. [Contact](https://thompsonaxiomata.com/contact?service=Ontology+Development&utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher) · [About](https://thompsonaxiomata.com/about?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher) · [Ontology Development](https://thompsonaxiomata.com/services/ontology-development?utm_source=github&utm_medium=readme&utm_campaign=w3id-publisher)

MIT licensed. © 2026 Thompson Axiomata LLC — Brent Alexander Thompson. w3id.org is operated by the W3C Permanent Identifier Community Group; this project is independent of it.
<!-- Thompson Axiomata LLC — Brent Alexander Thompson -->
