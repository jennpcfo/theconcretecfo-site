"""Quick checks on the site files. Run: python3 tests/test_site.py  (standard library only).

What it checks: no request to Google or Facebook unless the pixel is turned on, the booking links
open in a new tab, no bracketed placeholders show on the landing page, the privacy page is final
(no draft banner or brackets, an effective date, Do Not Track, the pixel and its opt-out), every pixel page links to it,
no page promises a call we would start or uses accountant, auditor, CPA or financial advisor wording, the Meta Pixel is on without automatic scanning, the share image is 1200x630, and every file the pages
point to exists.
"""

import os
import re
import struct
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
BOOK = "https://calendar.app.google/cr1Dg2MzEfuiEjfXA"

failures = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


def read(name):
    with open(os.path.join(SITE, name), encoding="utf-8") as fh:
        return fh.read()


def without_comments(html):
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


pages = {name: read(name) for name in ("index.html", "check.html", "privacy.html", "tools.html", "late-truck.html", "groundwork.html")}

for name, html in pages.items():
    check("fonts.googleapis" not in html and "gstatic" not in html, f"{name}: no Google Fonts")
    check("facebook" not in html.lower() or name == "privacy.html", f"{name}: nothing from Facebook in the page")
    check(re.search(r'src="https?://', html) is None, f"{name}: no scripts or images from other sites")
    # Every local file the page points to exists.
    for ref in re.findall(r'(?:href|src)="(/[^"?#]*)"', html):
        if ref in ("/", "/check", "/privacy", "/tools", "/late-truck", "/groundwork"):
            continue
        check(os.path.exists(os.path.join(SITE, ref.lstrip("/"))), f"{name}: {ref} exists")

for name in ("index.html", "check.html"):
    html = pages[name]
    check('og:image" content="https://theconcretecfo.com/og.png"' in html, f"{name}: share image tag")
    check("twitter:card" in html, f"{name}: Twitter card tag")
    check('<script src="/t.js"></script>' in html and '<script src="/config.js"></script>' in html,
          f"{name}: loads config.js and t.js")
    # check.html builds its button from the BOOK_URL setting.
    anchors = re.findall(r"<a [^>]*(?:" + re.escape(BOOK) + r"|\$\{BOOK_URL)[^>]*>", html)
    check(len(anchors) >= 1, f"{name}: has booking links")
    for a in anchors:
        check('target="_blank"' in a and 'rel="noopener"' in a and "data-cta=" in a,
              f"{name}: booking link opens in a new tab and is labelled")

index = pages["index.html"]
check(re.search(r"\[[A-Z][A-Z ]+\]", without_comments(index)) is None, "index.html: no bracketed placeholders showing")
# Meta's Business Tools Terms: a notice on every page that runs the pixel, linking to the privacy page (2026-12-10).
for name in ("index.html", "check.html", "tools.html", "late-truck.html", "groundwork.html"):
    check('<a href="/privacy">Privacy, cookies and ad choices</a>' in pages[name] and "<footer" in pages[name],
          f"{name}: footer links to /privacy (pixel notice)")
# Leads book their own call: no page promises a call or text we would start (Jenn, 2026-12-10).
check("quick call about your results" not in pages["check.html"] and "We never call or text you first" in pages["check.html"],
      "check.html: the phone field promises only a call the lead books")
for name, html in pages.items():
    text = re.sub(r"<[^>]+>", " ", without_comments(html))
    check(re.search(r"\b(accountants?|auditors?|CPA|financial advis[eo]r)\b", text, re.I) is None,
          f"{name}: no accountant, auditor, CPA or financial advisor wording")
check('<a class="home" href="/">Home</a>' in pages["check.html"], "check.html: a Home link back to the landing page")
# Free tools (2026-12-08): a header link on the home page, a page listing every calculator, and the Late Truck Cost.
check('<a href="/tools"' in index, "index.html: Free tools link in the header")
tools = pages["tools.html"]
for path in ("/check", "/late-truck"):
    check(f'<a href="{path}">' in tools, f"tools.html: lists {path}")
late = pages["late-truck.html"]
check("fetch(" not in late and "localStorage" not in late, "late-truck.html: nothing sent or kept, the numbers stay on the page")
check("s.crew * wage * (1 + s.burden)" in late and "SEASON_MONTHS = 8" in late, "late-truck.html: crew x pay x (1 + taxes and comp), 8-month season")
check('href="/check"' in late and 'href="/tools"' in late, "late-truck.html: points to the free check and the tools list")
gw = pages["groundwork.html"]
check("12 months of bank and credit card statements" in gw and "calendar.app.google" in gw, "groundwork.html: what to send, and the booking link")
check("$2,000" not in gw and "1,500" not in gw, "groundwork.html: no price on the site (covered on the call)")
for name in ("index.html", "tools.html", "late-truck.html"):
    check('href="/groundwork"' in pages[name], f"{name}: links to the Groundwork page")
check('id="show"' in late and "Show my cost" in late, "late-truck.html: a Show my cost button (Jenn: no submit button before)")
check('id="wage" inputmode="decimal" value="25"' in late, "late-truck.html: pay starts filled in at $25, not an empty box with a hint")
for name in ("tools.html", "late-truck.html", "groundwork.html"):
    check('<script src="/t.js"></script>' in pages[name] and '<script src="/config.js"></script>' in pages[name], f"{name}: usage counts")
    check('<link rel="canonical"' in pages[name] and 'og:image" content="https://theconcretecfo.com/og.png"' in pages[name], f"{name}: canonical and share image tags")
OC = "https://pourprofitcfo.com/overhead-check/"
check("one or two crews" in index and OC in index and 'href="https://pourprofitcfo.com/"' in index,
      "index.html: Groundwork for one or two crews; the crews answer and the footer link to Pour Profit")
check("r.crews >= 3" in pages["check.html"] and OC in pages["check.html"] and "outgrown Groundwork" in pages["check.html"],
      "check.html: three or more crews are pointed to the Overhead Check")
check(index.count('href="/check"') == 4, "index.html: four Find my number links to /check (hero, under the video, steps, footer)")
check('<source src="/video/get-out-of-bed-cost-v2.mp4" type="video/mp4">' in index and 'kind="captions"' in index,
      "index.html: the video, with captions")
for f in ("get-out-of-bed-cost-v2.mp4", "get-out-of-bed-cost-v2.vtt", "get-out-of-bed-cost-poster-v2.jpg"):
    check(os.path.exists(os.path.join(SITE, "video", f)), f"site/video/{f} exists")
check(BOOK in index and index.count(BOOK) == 3, "index.html: three booking links")

check_html = pages["check.html"]
check(f"const BOOK_URL = '{BOOK}'" in check_html, "check.html: booking link setting")
check('id="f-website" name="website"' in check_html and 'tabindex="-1"' in check_html
      and 'autocomplete="off"' in check_html, "check.html: hidden honeypot field")
check("keepalive: true" in check_html and "'/api/lead'" in check_html, "check.html: lead sent with keepalive")
check("localStorage.getItem('gob')" in check_html, "check.html: still saves progress under 'gob'")

privacy = pages["privacy.html"]
check("DRAFT" not in privacy and "[" not in without_comments(privacy).split("<main")[1], "privacy.html: final (2026-12-10 legal research): no draft banner, no brackets")
check("noindex" not in privacy and "Effective date: December 10, 2026" in privacy, "privacy.html: indexable, with an effective date")
check("Do Not Track" in privacy and 'href="https://optout.aboutads.info"' in privacy and "Meta Pixel" in privacy,
      "privacy.html: Do Not Track statement, Meta Pixel disclosure and an ad opt-out link")
check("We do not call or text you to sell" in privacy and "including a call" not in privacy,
      "privacy.html: only calls the lead books")
check("<script" not in privacy, "privacy.html: no scripts")

config = read("config.js")
check(re.search(r'pixelId:\s*"3047858032273185"', config) is not None, "config.js: Meta Pixel on (Jenn, 2026-12-04)")
check("'autoConfig', false" in read("t.js"), "t.js: pixel without automatic scanning")
check("connect.facebook.net" in read("t.js"), "t.js: pixel snippet present for when it is turned on")

with open(os.path.join(SITE, "og.png"), "rb") as fh:
    head = fh.read(24)
check(head[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", head[16:24]) == (1200, 630), "og.png: 1200x630 PNG")

for f in ("fonts/big-shoulders-display-1.woff2", "fonts/public-sans-1.woff2", "fonts/ibm-plex-mono-2.woff2", "fonts/OFL.txt", "emblem-128.png"):
    check(os.path.exists(os.path.join(SITE, f)), f"{f} exists")

if failures:
    print(f"\n{len(failures)} check(s) failed")
    sys.exit(1)
print("\nall site checks passed")
