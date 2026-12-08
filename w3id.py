# Thompson Axiomata LLC — Brent Alexander Thompson
"""w3id-publisher (TA-W3ID-001): generate ids/<id>/ for w3id.org and open the PR.

  python w3id.py new --id myonto --title "My Ontology" --ttl URL --docs URL --email you@example.org \\
      --maintainer "Your Name" --github yourname
  python w3id.py pr  --id myonto     # needs git + gh (signed in); forks perma-id/w3id.org
"""
import argparse, json, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
OUT, WORK, UPSTREAM = HERE / "out" / "ids", HERE / "work" / "w3id.org", "perma-id/w3id.org"


def run(*cmd, cwd=None):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, cwd=cwd, check=True, text=True, capture_output=True).stdout.strip()


def new(a):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.id):
        sys.exit("id must be lowercase letters, digits and hyphens")
    dest = OUT / a.id
    dest.mkdir(parents=True, exist_ok=True)
    vals = {k: v for k, v in vars(a).items() if isinstance(v, str)}
    vals["who"] = a.maintainer + (f" ({a.org})" if a.org else "")
    for name in (".htaccess", "README.md"):
        text = (HERE / "template" / name).read_text(encoding="utf-8").split("\n", 1)[1]  # drop template header
        for k, v in vals.items():
            text = text.replace("{{%s}}" % k, v)
        (dest / name).write_text(text, encoding="utf-8", newline="\n")
    (dest.parent.parent / f"{a.id}.json").write_text(json.dumps(vals, indent=2), encoding="utf-8")
    print(f"Wrote {dest}. Review it, then: python w3id.py pr --id {a.id}")


def pr(a):
    src = OUT / a.id
    if not (src / ".htaccess").exists():
        sys.exit(f"Run 'new' first: {src} missing")
    meta = json.loads((src.parent.parent / f"{a.id}.json").read_text(encoding="utf-8"))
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
            f"Maintainer: {meta['maintainer']} (GitHub @{meta['github']})")
    print(run("gh", "pr", "create", "--repo", UPSTREAM, "--head", f"{user}:{branch}",
              "--title", f"{verb} /{a.id}/", "--body", body))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
n = sub.add_parser("new")
for k in ("id", "title", "ttl", "docs", "email"):
    n.add_argument(f"--{k}", required=True)
n.add_argument("--maintainer", required=True, help="person responsible for the id")
n.add_argument("--github", required=True, help="maintainer's GitHub username (w3id.org requires it)")
n.add_argument("--org", default="", help="organization shown beside the maintainer")
sub.add_parser("pr").add_argument("--id", required=True)
a = p.parse_args()
{"new": new, "pr": pr}[a.cmd](a)
# Thompson Axiomata LLC — Brent Alexander Thompson
