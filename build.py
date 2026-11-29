"""Builds Twistlet's public pages (GitHub Pages: https://jguars.github.io/twistlet-site/). Run: python3 build.py

Source: the legal drafts in the Twistlet repo (web/content/legal/*.md). Same approach as Sorai's site: the provider
is Batyr Ovezmyradov (the App Store seller) and the contact is a working mailbox until twistlet.app exists (K-109)."""
import html, pathlib, re, sys

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "../Twistlet/web/content/legal")
OUT = pathlib.Path(__file__).parent
CONTACT = "arslanovichg@gmail.com"
DEV = "Batyr Ovezmyradov"
UPDATED = "29 November 2026"

CSS = """
:root{--bg:#0B0B0F;--panel:#14141B;--ink:#F3F1EC;--ink2:#A3A3A3;--accent:#FFB547;--line:#26262F}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
main{max-width:720px;margin:0 auto;padding:44px 22px 72px}
h1{font-size:38px;line-height:1.15;margin:0 0 6px;letter-spacing:-.02em}h2{font-size:22px;margin:34px 0 8px}
.muted{color:var(--ink2)}a{color:var(--accent)}
nav{display:flex;flex-wrap:wrap;gap:16px;margin-bottom:34px;font-size:15px}nav a{text-decoration:none}
nav .brand{color:var(--ink);font-weight:700;margin-right:auto}
.card{background:var(--panel);border-radius:16px;padding:16px 20px;margin:16px 0}
table{border-collapse:collapse;width:100%;font-size:15px;margin:12px 0}th,td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:left;vertical-align:top}
ul,ol{padding-left:22px}footer{margin-top:56px;font-size:14px;color:var(--ink2)}
"""
PAGES = [("index.html", "Support"), ("privacy.html", "Privacy"), ("terms.html", "Terms"),
         ("community-guidelines.html", "Community Guidelines"), ("dmca.html", "Copyright"),
         ("creator-agreement.html", "Creator Agreement")]

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])_(.+?)_(?!\w)", r"<i>\1</i>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"(?<![\w.])([\w.+-]+@[\w-]+\.[\w.]+)", r'<a href="mailto:\1">\1</a>', t)
    return t

def md(text):
    out, para, lst, table = [], [], None, []
    def flush():
        nonlocal para, lst, table
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if lst: out.append(f"<{lst[0]}>" + "".join(f"<li>{inline(i)}</li>" for i in lst[1]) + f"</{lst[0]}>"); lst = None
        if table:
            rows = [r for r in table if not re.fullmatch(r"\|?[\s:|-]+\|?", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            h = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
            b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"); table = []
    for line in text.splitlines():
        s = line.strip()
        if not s: flush(); continue
        if s.startswith("|"): table.append(s); continue
        m = re.match(r"(#{1,3}) (.*)", s)
        if m: flush(); n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        m = re.match(r"([-*]|\d+\.) (.*)", s)
        if m:
            kind = "ol" if m.group(1)[0].isdigit() else "ul"
            if para: flush()
            if lst and lst[0] != kind: flush()
            lst = lst or (kind, []); lst[1].append(m.group(2)); continue
        if lst: flush()
        para.append(s)
    flush()
    return "\n".join(out)

def clean(name, text):
    text = re.sub(r"(?m)^_DRAFT[^\n]*_\s*$", f"_Last updated: {UPDATED}_", text)
    text = re.sub(r"[\w.]+@twistlet\.app", CONTACT, text)
    text = text.replace("Use the form at twistlet.app/dmca or email", "Email")
    text = text.replace("See our DMCA Policy at twistlet.app/dmca.", "See our [Copyright Policy](dmca.html).")
    text = text.replace("[Name], Twistlet, [address],", f"{DEV},")
    if name == "terms":
        text = re.sub(r"(?ms)^## \d+\. Disputes\n.*?(?=^## )", "", text)  # placeholder clause, as on Sorai's pages
        n = iter(range(1, 100))
        text = re.sub(r"(?m)^## \d+\. ", lambda _: f"## {next(n)}. ", text)
    left = re.findall(r"\[[A-Z][^\]]*\](?!\()", text)
    if left: sys.exit(f"{name}: unfilled placeholder(s) {left}")
    return text

SUPPORT = f"""# Twistlet
_Micro-dramas: full stories in one-minute vertical episodes._

## Help and contact
Write to {CONTACT}. We usually answer within two working days.

## Common questions
**How do coins work?** The first episodes of every series are free. Later episodes unlock with coins, which you can buy
in the app or earn with the daily check-in (Profile › Daily check-in). With auto-unlock on, the next episode unlocks
by itself when you have enough coins.

**What is VIP?** An auto-renewing subscription (weekly, monthly or yearly) that unlocks every episode of every series.
Payment is charged to your Apple ID. Cancel any time in Settings › your name › Subscriptions, at least 24 hours before
the period ends.

**I bought coins but don't see them.** Open Profile and tap Restore purchases. If they still don't appear, write to us
with the date of the purchase.

**Refunds.** Purchases are made through Apple. Request a refund at reportaproblem.apple.com.

**How do I report a series or block a creator?** In the player, tap ⋯ › Report. You can also block the creator there;
their series are then hidden from you. We review reports within 24 hours.

**How do I delete my account?** Profile › Delete account. Your profile, coins, unlocked episodes and list are deleted.
Active subscriptions must be cancelled separately in your Apple ID settings.

**I make series. Can I publish on Twistlet?** Yes. Write to us and we'll send you an invite to Twistlet Studio.

Twistlet is provided by {DEV}. See the Privacy Policy, Terms of Use and Community Guidelines.
"""

def render(path, title, body):
    nav = '<nav><a class="brand" href="./">Twistlet</a>' + "".join(
        f'<a href="{p}">{t}</a>' for p, t in PAGES[1:4]) + "</nav>"
    links = " · ".join(f'<a href="{p}">{t}</a>' for p, t in PAGES[1:])
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark"><title>{html.escape(title)} · Twistlet</title><style>{CSS}</style></head><body><main>{nav}
{body}
<footer>© 2026 {DEV} · <a href="mailto:{CONTACT}">{CONTACT}</a><br>{links}</footer></main></body></html>"""
    (OUT / path).write_text(doc, encoding="utf-8")

render("index.html", "Support", md(clean("support", SUPPORT)))
for path, title in PAGES[1:]:
    name = path.removesuffix(".html")
    render(path, title, md(clean(name, (SRC / f"{name}.md").read_text(encoding="utf-8"))))
print("built", ", ".join(p for p, _ in PAGES))
