# Thompson Axiomata LLC — Brent Alexander Thompson
"""w3id-publisher (TA-W3ID-001): generate ids/<id>/ for w3id.org and open the PR.

  python w3id.py new --id myonto --title "My Ontology"     # everything else comes from DEFAULTS
  python w3id.py pr  --id thompson-axiomata   # once per project; needs git + gh (signed in)
  python w3id.py check --id myonto [--term ClassName]   # after merge: verify the live 303s
"""
import argparse, json, pathlib, re, shutil, subprocess, sys, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OUT, WORK, UPSTREAM = HERE / "out" / "ids", HERE / "work" / "w3id.org", "perma-id/w3id.org"

# Used by `new` when a flag is omitted. {id} becomes the --id value.
DEFAULTS = {
    "namespace": "https://w3id.org/thompson-axiomata/{id}#",
    "site": "https://thompsonaxiomata.com/ns/",
    "version": "1.0.0",
    "creator": "Brent Thompson",
    "maintainer": "Brent Thompson",
    "org": "Thompson Axiomata LLC",
    "email": "brent@thompsonaxiomata.com",
    "github": "TheAlgoDev",
}


def run(*cmd, cwd=None):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, cwd=cwd, check=True, text=True, capture_output=True).stdout.strip()


def live(url, accept):
    """True if url answers 200, and RDF requests do not get a web page."""
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "w3id-publisher"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status == 200 and (accept == "text/html" or r.headers.get_content_type() != "text/html")
    except OSError:
        return False


def new(a):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.id):
        sys.exit("id must be lowercase letters, digits and hyphens")
    a.namespace = a.namespace.replace("{id}", a.id)
    if a.namespace[-1:] not in ("#", "/"):
        sys.exit("namespace must end with # or /")
    a.iri = a.namespace.rstrip("#")
    if not re.fullmatch(r"[0-9][A-Za-z0-9._-]*", a.version):
        sys.exit("version must look like 1.0.0")
    shared = re.fullmatch(r"https://w3id\.org/([a-z0-9][a-z0-9-]*)/" + a.id + "#", a.namespace)
    if shared and not a.site.endswith("/"):
        sys.exit("site must end with /")
    if shared and (a.ttl or a.docs):
        sys.exit("a shared namespace uses --site, not --ttl and --docs")
    if shared:
        a.ttl, a.docs = f"{a.site}{a.id}.ttl", a.site + a.id
    if not (a.ttl and a.docs) and (a.namespace.endswith("/") or "//w3id.org/" in a.namespace):
        sys.exit("this namespace needs --ttl and --docs: only a # namespace on your own host can be its own target")
    a.ttl, a.docs = a.ttl or a.iri, a.docs or a.iri
    for url in (a.iri, a.ttl, a.docs):
        if not re.fullmatch(r"https://[^\s%$#\\\"<>]+", url):
            sys.exit(f"not a usable https URL: {url}")
    project = shared[1] if shared else a.id
    dest = OUT / project
    dest.mkdir(parents=True, exist_ok=True)
    vals = {k: v for k, v in vars(a).items() if isinstance(v, str)}
    vals["w3id"] = a.iri if shared else f"https://w3id.org/{a.id}/"
    (OUT.parent / f"{a.id}.json").write_text(json.dumps(vals, indent=2), encoding="utf-8")
    if shared:
        vals.update(id=project, title=f"{a.org or project} ontologies", namespace=f"https://w3id.org/{project}/<ontology>#")
    vals["who"] = a.maintainer + (f" ({a.org})" if a.org else "")
    for name in (".htaccess", "README.md"):
        text = (HERE / "template" / ("project" if shared else "") / name).read_text(encoding="utf-8").split("\n", 1)[1]  # drop template header
        for k, v in vals.items():
            text = text.replace("{{%s}}" % k, v)
        (dest / name).write_text(text, encoding="utf-8", newline="\n")
    (OUT.parent / f"{project}.json").write_text(json.dumps(vals, indent=2), encoding="utf-8")
    header = dest.parent.parent / f"{a.id}-header.ttl"
    version_iri = f"    owl:versionIRI <{a.iri}/{a.version}> ;\n" if shared else ""
    header.write_text(f"""@prefix : <{a.namespace}> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix vann: <http://purl.org/vocab/vann/> .

<{a.iri}> a owl:Ontology ;
    dcterms:title {json.dumps(a.title, ensure_ascii=False)} ;
    dcterms:creator {json.dumps(a.creator, ensure_ascii=False)} ;
    owl:versionInfo "{a.version}" ;
{version_iri}    vann:preferredNamespaceUri "{a.namespace}" .
""", encoding="utf-8", newline="\n")
    print(f"Wrote {header}. Its IRI, prefix and creator must match your ontology file.")
    print(f"Wrote {dest}. Review it, then: python w3id.py pr --id {project}"
          + (" (once; later ontologies need no new registration)" if shared else ""))


def pr(a):
    src = OUT / a.id
    if not (src / ".htaccess").exists():
        sys.exit(f"Run 'new' first: {src} missing")
    meta = json.loads((src.parent.parent / f"{a.id}.json").read_text(encoding="utf-8"))
    for url, accept in ((meta["ttl"], "text/turtle"), (meta["docs"], "text/html")):
        if not live(url, accept):
            sys.exit(f"Not live yet, so nothing was submitted: {url}")
    user = run("gh", "api", "user", "-q", ".login")
    run("gh", "repo", "fork", UPSTREAM, "--clone=false")
    run("gh", "repo", "sync", f"{user}/w3id.org")
    if not WORK.exists():
        run("git", "clone", "--depth", "1", f"https://github.com/{user}/w3id.org", str(WORK))
    run("git", "fetch", "--depth", "1", "origin", "master", cwd=WORK)
    branch = f"add-{a.id}"
    run("git", "checkout", "-B", branch, "origin/master", cwd=WORK)
    dest = WORK / "ids" / a.id
    verb = "Update" if dest.exists() else "Add"
    shutil.copytree(src, dest, dirs_exist_ok=True)
    run("git", "add", f"ids/{a.id}", cwd=WORK)
    run("git", "commit", "-m", f"{verb} /{a.id}/ redirects", cwd=WORK)
    run("git", "push", "-f", "-u", "origin", branch, cwd=WORK)
    body = (f"{verb}s `https://w3id.org/{a.id}/` for the {meta['title']}.\n\n"
            f"- RDF clients (Turtle, RDF/XML, N-Triples, JSON-LD) → 303 to {meta['ttl']}\n"
            f"- Browsers and terms → 303 to {meta['docs']}\n\n"
            f"Namespace: {meta.get('namespace', f'https://w3id.org/{a.id}/')}\nCreator: {meta.get('creator', meta['maintainer'])}\n"
            f"Maintainer: {meta['maintainer']} (GitHub @{meta['github']})")
    print(run("gh", "pr", "create", "--repo", UPSTREAM, "--head", f"{user}:{branch}",
              "--title", f"{verb} /{a.id}/", "--body", body))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def check(a):
    """Request the live id like an RDF client and a browser; expect 303 to the right targets."""
    saved = OUT.parent / f"{a.id}.json"
    meta = json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else {"ttl": ".ttl", "docs": ""}
    opener, base, failed = urllib.request.build_opener(NoRedirect), meta.get("w3id", f"https://w3id.org/{a.id}/"), 0
    cases = [("text/turtle", base, meta["ttl"]), ("text/html", base, meta["docs"])]
    if base.endswith("/"):
        cases += [("text/html", base + a.term, "#" + a.term)] if a.term else []
    else:  # shared project: test the released copy too
        cases.append(("text/turtle", f"{base}/{meta['version']}", f"{meta['docs']}/{meta['version']}.ttl"))
    for accept, url, expect in cases:
        try:
            r = opener.open(urllib.request.Request(url, headers={"Accept": accept}), timeout=15)
            status, loc = r.status, r.headers.get("Location", "")
        except urllib.error.HTTPError as e:
            status, loc = e.code, e.headers.get("Location", "")
        ok = status == 303 and expect in loc
        failed += not ok
        if ok and not live(loc, accept):
            ok, loc = False, f"{loc} (target not live)"
            failed += 1
        print(f"{'ok  ' if ok else 'FAIL'} {status} {accept:<12} {url} -> {loc or '-'}")
    sys.exit(1 if failed else 0)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
n = sub.add_parser("new")
for k in ("id", "title"):
    n.add_argument(f"--{k}", required=True)
for k, v in DEFAULTS.items():
    n.add_argument(f"--{k}", default=v, help="default: %(default)s")
for k in ("ttl", "docs"):
    n.add_argument(f"--{k}", default="", help="only for a standalone id or your own domain")
sub.add_parser("pr").add_argument("--id", required=True)
c = sub.add_parser("check")
c.add_argument("--id", required=True)
c.add_argument("--term", default="", help="a class name to test the term redirect (standalone ids)")
a = p.parse_args()
{"new": new, "pr": pr, "check": check}[a.cmd](a)
# Thompson Axiomata LLC — Brent Alexander Thompson
