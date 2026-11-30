"""Render "Signal rooom Weekly" as a branded HTML email (inline styles, email-safe tables).

Usage: python3 scripts/newsletter.py weekly.json > weekly.html

weekly.json:
{
  "date": "Nov 30, 2026",
  "intro": "The week in one sentence.",
  "signals": [{"title": "...", "body": "... (may contain <a href> links)"}],
  "eu":      [{"name": "...", "url": "...", "amount": "...", "stage": "...", "country": "...", "what": "..."}],
  "us":      [{"name": "...", "url": "...", "amount": "...", "stage": "...", "country": "...", "what": "..."}],
  "hiring":  [{"name": "...", "careers": "...", "amount": "...", "stage": "...", "what": "..."}],
  "read":    [{"title": "...", "url": "...", "note": "..."}],
  "number":  "auto"
}
"number": "auto" adds a "Number of the week" block computed from data/deals.json (latest Les Pepites Tech
week: total raised, rounds, share in AI & software, previous week for comparison). Omit it to skip the block.
Text fields are escaped, except "body" and "intro", which may contain simple <a href> and <b> tags.
"""
import json, sys, html, pathlib, datetime

SITE = "https://signalrooom.github.io"
LINKEDIN = "https://www.linkedin.com/in/juliette-hombert-b2036a231/"
BG, CARD, INK, MUTED, FAINT, LINE = "#f6f4f0", "#fffdfa", "#111214", "#6b6a68", "#9a9894", "#e4e0d9"
BLUE, PINK, YELLOW = "#2b47ff", "#d6336c", "#e3b100"
C = {"signals": "#c99a00", "eu": "#e8551c", "us": "#2b47ff", "hiring": "#0b8a8f", "read": "#b7791f"}
SANS = "'Helvetica Neue',Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
e = html.escape


def head(key, a, b):
    return (f'<tr><td style="padding:36px 0 6px">'
            f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr>'
            f'<td style="font:300 26px/1.1 {SANS};color:{INK};letter-spacing:-.5px;border-bottom:1px solid {C[key]};padding-bottom:12px">'
            f'<span style="color:{C[key]};font-size:18px">&#9679;</span>&nbsp; {e(a)} '
            f'<span style="font:italic 400 28px/1 {SERIF};color:{C[key]}">{e(b)}</span></td></tr></table></td></tr>')


def row(inner):
    return f'<tr><td style="padding:16px 0;border-bottom:1px solid {LINE}">{inner}</td></tr>'


def deal(d, key, link_field="url", cta=None):
    name = e(d["name"])
    url = d.get(link_field)
    title = f'<a href="{e(url)}" style="color:{INK};text-decoration:none">{name}&nbsp;<span style="color:{FAINT}">&#8599;&#xFE0E;</span></a>' if url and not cta else name
    meta = " &middot; ".join(e(x) for x in [d.get("stage"), d.get("country")] if x)
    out = (f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr>'
           f'<td style="font:500 17px/1.35 {SANS};color:{INK}">{title}</td>'
           f'<td align="right" style="font:500 15px/1.35 {SANS};color:{C[key]};white-space:nowrap;padding-left:12px">{e(d.get("amount", ""))}</td></tr></table>'
           f'<div style="font:400 15px/1.55 {SANS};color:{MUTED};padding-top:4px">{e(d.get("what", ""))}</div>')
    if meta:
        out += f'<div style="font:400 13px/1.5 {SANS};color:{FAINT};padding-top:4px">{meta}</div>'
    if cta and url:
        out += (f'<div style="padding-top:10px"><a href="{e(url)}" style="display:inline-block;font:500 13.5px/1 {SANS};color:{C[key]};'
                f'text-decoration:none;border:1px solid {C[key]};border-radius:999px;padding:8px 14px">{cta} &#8599;&#xFE0E;</a></div>')
    return row(out)


def number_block():
    src = json.loads((pathlib.Path(__file__).resolve().parent.parent / "data/deals.json").read_text())
    weeks = sorted(src["weeks"], key=lambda x: x["start"])
    if not weeks:
        return ""
    last, prev = weeks[-1], (weeks[-2] if len(weeks) > 1 else None)
    deals = [d for d in src["deals"] if d["week"] == last["start"]]
    ai = sum(1 for d in deals if d["sector"] == "AI & software")
    fmt = lambda v: f"€{v / 1000:.2f}B" if v >= 1000 else (f"€{v:.0f}M" if v >= 100 else f"€{v:.1f}M".replace(".0M", "M"))
    day = datetime.date.fromisoformat(last["start"]).strftime("%b %-d")
    text = f"raised by French startups in the week of {day}, across {len(deals)} rounds"
    if deals:
        text += f", {round(100 * ai / len(deals))}% of them in AI &amp; software"
    text += "."
    if prev:
        text += f" The week before: {fmt(prev['total'])}."
    return (f'<tr><td style="padding-top:28px"><table role="presentation" width="100%" cellspacing="0" cellpadding="0"><tr>'
            f'<td style="border-top:1px solid {BLUE};border-bottom:1px solid {LINE};padding:18px 0">'
            f'<div style="font:500 11px/1.4 {SANS};letter-spacing:1.6px;text-transform:uppercase;color:{BLUE}">Number of the week</div>'
            f'<div style="font:300 52px/1.05 {SANS};color:{INK};letter-spacing:-2px;padding-top:8px">{fmt(last["total"])}</div>'
            f'<div style="font:400 15px/1.55 {SANS};color:{MUTED};padding-top:6px">{text}</div>'
            f'<div style="padding-top:10px;font:500 14px/1.5 {SANS}"><a href="{SITE}/#data" style="color:{BLUE};text-decoration:none">'
            f'See the trend in the Data rooom &#8594;</a></div></td></tr></table></td></tr>')


def render(w):
    p = []
    p.append(f'<!-- buttondown-editor-mode: fancy --><!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             f'<meta name="color-scheme" content="light"><title>Signal rooom Weekly</title></head>'
             f'<body style="margin:0;padding:0;background:{BG}">'
             f'<div style="display:none;max-height:0;overflow:hidden">{e(w.get("preheader", ""))}</div>'
             f'<table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:{BG}"><tr><td align="center" style="padding:32px 16px">'
             f'<table role="presentation" width="600" cellspacing="0" cellpadding="0" style="width:100%;max-width:600px">')
    # header
    p.append(f'<tr><td style="font:500 11px/1.4 {SANS};letter-spacing:1.6px;text-transform:uppercase;color:{MUTED}">'
             f'// The weekly VC &amp; tech brief &middot; {e(w["date"])}</td></tr>'
             f'<tr><td style="padding-top:14px;font:300 54px/1 {SANS};color:{INK};letter-spacing:-2px">Signal '
             f'<span style="font:italic 400 60px/1 {SERIF};letter-spacing:-1px;color:{BLUE}">r<span style="color:{BLUE}">o</span>'
             f'<span style="color:#6f82ff">o</span><span style="color:#aab5ff">o</span>m</span></td></tr>'
             f'<tr><td style="padding-top:10px">'
             f'<div style="height:3px;line-height:3px;font-size:0;background:{BLUE};border-radius:3px;width:62%;margin-left:30%">&nbsp;</div>'
             f'<div style="height:3px;line-height:3px;font-size:0;background:{PINK};border-radius:3px;width:46%;margin:7px 0 0 40%">&nbsp;</div>'
             f'<div style="height:3px;line-height:3px;font-size:0;background:{YELLOW};border-radius:3px;width:56%;margin:7px 0 0 34%">&nbsp;</div></td></tr>')
    # intro card
    p.append(f'<tr><td style="padding-top:28px"><table role="presentation" width="100%" cellspacing="0" cellpadding="0" '
             f'style="background:{CARD};border:1px solid {LINE};border-radius:14px"><tr><td style="padding:20px 22px;font:300 20px/1.4 {SANS};color:{INK};letter-spacing:-.2px">'
             f'{w["intro"]}</td></tr></table></td></tr>')
    if w.get("number") == "auto":
        p.append(number_block())
    if w.get("signals"):
        p.append(head("signals", "What's", "emerging"))
        for s in w["signals"]:
            p.append(row(f'<div style="font:500 17px/1.35 {SANS};color:{INK}">{e(s["title"])}</div>'
                         f'<div style="font:400 15px/1.6 {SANS};color:{MUTED};padding-top:6px">{s["body"]}</div>'))
    if w.get("eu"):
        p.append(head("eu", "Europe", "rounds"))
        p += [deal(d, "eu") for d in w["eu"]]
    if w.get("us"):
        p.append(head("us", "Big US", "rounds"))
        p += [deal(d, "us") for d in w["us"]]
    if w.get("hiring"):
        p.append(head("hiring", "They raised,", "they'll hire"))
        p += [deal(d, "hiring", "careers", "See open roles") for d in w["hiring"]]
        p.append(f'<tr><td style="padding:14px 0 0;font:400 14px/1.5 {SANS}"><a href="{SITE}/#jobs" style="color:{C["hiring"]};text-decoration:none">'
                 f'All startups that are hiring on the job board &#8594;</a></td></tr>')
    if w.get("read"):
        p.append(head("read", "Read", "& listen"))
        for r in w["read"]:
            p.append(row(f'<a href="{e(r["url"])}" style="font:500 16px/1.4 {SANS};color:{INK};text-decoration:none">{e(r["title"])}&nbsp;<span style="color:{FAINT}">&#8599;&#xFE0E;</span></a>'
                         + (f'<div style="font:400 14.5px/1.55 {SANS};color:{MUTED};padding-top:4px">{e(r["note"])}</div>' if r.get("note") else "")))
    # CTA + footer
    p.append(f'<tr><td align="left" style="padding:36px 0 8px"><a href="{SITE}" style="display:inline-block;color:{INK};border:1px solid {LINE};'
             f'font:500 15px/1 {SANS};text-decoration:none;border-radius:999px;padding:13px 20px">Read the daily brief &#8594;</a>'
             f'&nbsp;&nbsp;<a href="{SITE}/#data" style="display:inline-block;color:{INK};border:1px solid {LINE};font:500 15px/1 {SANS};'
             f'text-decoration:none;border-radius:999px;padding:13px 20px">Data rooom</a></td></tr>'
             f'<tr><td style="padding-top:28px;border-top:1px solid {LINE};font:400 13px/1.6 {SANS};color:{FAINT}">'
             f'<span style="font:300 18px/1 {SANS};color:{INK}">Signal <span style="font:italic 400 20px/1 {SERIF};color:{BLUE}">rooom</span></span><br><br>'
             f'Written by <a href="{LINKEDIN}" style="color:{INK};text-decoration:none">Juliette Hombert</a>. '
             f'Forward it to a friend who should read it. Amounts as announced, from public sources.<br>'
             f'<a href="{{{{ unsubscribe_url }}}}" style="color:{FAINT}">Unsubscribe</a></td></tr>'
             f'</table></td></tr></table></body></html>')
    return "".join(p)


if __name__ == "__main__":
    sys.stdout.write(render(json.load(open(sys.argv[1]))))
