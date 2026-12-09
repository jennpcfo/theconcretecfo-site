"""One-off restyle (Jenn, 2026-12-09): The Concrete CFO site moves to Pour Profit's look, charcoal and gold with
Big Shoulders Display, Public Sans and IBM Plex Mono, labelled "from Pour Profit CFO Group". Words, numbers and how the
tools work are unchanged. Reads each page from git HEAD, so it can be run again while the look is being tuned.
Run from the repo root: python3 tools/restyle_pour_profit.py"""
import re, subprocess

CHAR = dict(bg="#080909", bg2="#0b0d0d", surface="#111313", surface2="#161919", surface3="#1f2222",
            ink="#f1f1ec", soft="#b9bbb5", faint="#8a8e8b", line="#353938",
            gold="#e0a51e", goldhi="#ffd35f", golddeep="#9d6809", tint="#34270c", goldink="#12110c", good="#8fd19e")

def head(path):
    return subprocess.run(["git", "show", "HEAD:" + path], capture_output=True, text=True, check=True).stdout

# ---------------------------------------------------------------- fonts
def fonts(s):
    s = s.replace('<link rel="preload" href="/fonts/red-hat-text.woff2" as="font" type="font/woff2" crossorigin>',
                  '<link rel="preload" href="/fonts/public-sans-1.woff2" as="font" type="font/woff2" crossorigin>')
    s = s.replace('<link rel="preload" href="/fonts/red-hat-display.woff2" as="font" type="font/woff2" crossorigin>',
                  '<link rel="preload" href="/fonts/big-shoulders-display-1.woff2" as="font" type="font/woff2" crossorigin>')
    s = s.replace("'Red Hat Display'", "'Big Shoulders Display'").replace('"Red Hat Display"', '"Big Shoulders Display"')
    s = s.replace("'Red Hat Text'", "'Public Sans'").replace('"Red Hat Text"', '"Public Sans"')
    s = s.replace('<meta name="theme-color" content="#0b1f4b">', '<meta name="theme-color" content="#080909">')
    return s

# ---------------------------------------------------------------- inline-style pages: map each colour by what it paints
BG = {"#ffffff": CHAR["surface"], "#fff": CHAR["surface"], "#0b1f4b": CHAR["bg2"], "#070f26": CHAR["bg"],
      "#f3f5fa": CHAR["surface2"], "#e8ecf7": CHAR["surface2"], "#23356a": CHAR["surface3"], "#0f1d44": CHAR["surface3"],
      "#22305a": CHAR["surface3"], "#24366a": CHAR["surface3"], "#e0115f": CHAR["gold"], "#b00d4b": CHAR["golddeep"],
      "#ffb547": CHAR["gold"], "#fff3dd": CHAR["tint"], "#fde7ef": CHAR["tint"], "#3a0f24": CHAR["tint"],
      "#3a2a08": CHAR["tint"], "#e2f6ec": "#13251a", "#0b3324": "#13251a", "#dbe1ee": CHAR["line"], "#dbe1f2": CHAR["line"]}
FG = {"#0b1f4b": CHAR["ink"], "#070f26": CHAR["ink"], "#23356a": CHAR["ink"], "#22305a": CHAR["ink"], "#24366a": CHAR["soft"],
      "#ffffff": CHAR["ink"], "#fff": CHAR["ink"], "#4a5a80": CHAR["soft"], "#5a6a99": CHAR["faint"], "#7d8bb3": CHAR["faint"],
      "#8fa3d9": CHAR["faint"], "#c9d2ea": CHAR["soft"], "#dbe1f2": CHAR["soft"], "#dbe1ee": CHAR["soft"], "#e8ecf7": CHAR["ink"],
      "#a9b4d0": CHAR["soft"], "#b8c0d6": CHAR["soft"], "#e0115f": CHAR["goldhi"], "#ff4d8d": CHAR["goldhi"],
      "#b00d4b": CHAR["gold"], "#8a0a3a": CHAR["goldhi"], "#ffb547": CHAR["goldhi"], "#f5a623": CHAR["goldhi"],
      "#3a2a08": CHAR["ink"], "#a15c00": CHAR["goldhi"], "#0a7a4b": CHAR["good"], "#4fd69a": CHAR["good"]}
LINE = {"#dbe1ee": CHAR["line"], "#dbe1f2": CHAR["line"], "#e8ecf7": CHAR["line"], "#c9d2ea": CHAR["line"],
        "#b8c0d6": CHAR["line"], "#5a6a99": CHAR["line"], "#23356a": CHAR["line"], "#22305a": CHAR["line"], "#f3f5fa": CHAR["line"],
        "#ffffff": CHAR["soft"], "#fff": CHAR["soft"], "#e0115f": CHAR["gold"], "#ffb547": CHAR["gold"], "#0b1f4b": CHAR["line"]}

HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")
def mapdecl(prop, val):
    p = prop.strip().lower()
    table = BG if p in ("background", "background-color") else FG if p in ("color", "fill", "stroke", "text-decoration-color") \
        else LINE if p.startswith("border") or p.startswith("outline") else None
    if table is None: return val
    return HEX.sub(lambda m: table.get(m.group(0).lower(), m.group(0)), val)

def mapcss(css):
    out = re.sub(r"([a-zA-Z-]+)(\s*:\s*)([^;{}\"]+)", lambda m: m.group(1) + m.group(2) + mapdecl(m.group(1), m.group(3)), css)
    # a gold button keeps dark lettering, as on pourprofitcfo.com
    def fixbtn(decls):
        if re.search(r"background(-color)?\s*:\s*" + CHAR["gold"], decls):
            decls = re.sub(r"(?<![-\w])color\s*:\s*" + CHAR["ink"], "color: " + CHAR["goldink"], decls)
        return decls
    return fixbtn(out)

def inline_page(s):
    s = re.sub(r'style="([^"]*)"', lambda m: 'style="' + mapcss(m.group(1)) + '"', s)
    s = re.sub(r"(<style>)(.*?)(</style>)", lambda m: m.group(1) + "\n".join(mapcss(l) for l in m.group(2).split("\n")) + m.group(3), s, flags=re.S)
    return s

PAGE_CSS = """
body{background:#080909 !important}
h1,h2{font-family:"Big Shoulders Display","Arial Narrow",sans-serif;text-transform:uppercase;letter-spacing:.012em;line-height:.98 !important}
h3{font-family:"Public Sans",Arial,sans-serif}
a{color:#ffd35f}a:hover{color:#e0a51e}
"""

# the Pour Profit-style wordmark: emblem, THE CONCRETE CFO, FROM POUR PROFIT CFO GROUP
WORDMARK = ('<a href="/" aria-label="The Concrete CFO, home" style="display: grid; grid-template-columns: 44px auto; '
            'column-gap: 12px; align-items: center; text-decoration: none; line-height: 0.95">'
            '<img src="/emblem-128.png" alt="" width="44" height="44" style="grid-row: 1 / 3; width: 44px; height: 44px">'
            '<span style="font-family: \'Big Shoulders Display\', sans-serif; font-weight: 900; font-size: 22px; letter-spacing: 0.05em; '
            'color: #f1f1ec; align-self: end; white-space: nowrap">THE CONCRETE CFO</span>'
            '<span style="font-family: \'IBM Plex Mono\', monospace; font-weight: 600; font-size: 10.5px; letter-spacing: 0.16em; '
            'color: #ffd35f; align-self: start; padding-top: 5px; white-space: nowrap">FROM POUR PROFIT CFO GROUP</span></a>')

def header_inline(s):
    # the old two-line name block becomes the wordmark
    s = re.sub(r'<div style="display: flex; flex-direction: column">\s*<span[^>]*>The Concrete CFO</span>\s*<span[^>]*>by Pour Profit CFO Group</span>\s*</div>',
               WORDMARK, s)
    # header band: like pourprofitcfo.com's (near-black, a hairline underneath)
    s = re.sub(r'<header style="background: #0b0d0d; color: #f1f1ec; padding: 16px 5vw">',
               '<header style="background: rgba(8,9,9,.96); color: #f1f1ec; padding: 14px 5vw; border-bottom: 1px solid #353938">', s)
    # nav links: grey, like pourprofitcfo.com; the call button gold
    s = s.replace('style="color: #f1f1ec; font-weight: 700; text-decoration: none; font-size: 16px; white-space: nowrap"',
                  'style="color: #b9bbb5; font-weight: 600; text-decoration: none; font-size: 15px; white-space: nowrap"')
    s = s.replace('style="color: #f1f1ec; border: 2px solid #b9bbb5; border-radius: 999px; padding: 8px 18px; font-weight: 700; text-decoration: none; font-size: 16px; white-space: nowrap"',
                  'style="color: #12110c; background: linear-gradient(180deg, #ffd35f, #e0a51e); border-radius: 8px; padding: 10px 16px; font-weight: 700; text-decoration: none; font-size: 14px; white-space: nowrap"')
    return s

# ---------------------------------------------------------------- class-based tool pages (check, tools, late truck)
TOOL_ROOT = (":root{color-scheme:dark;\n --bg:#080909;--ink:#f1f1ec;--soft:#b9bbb5;\n --line:#353938;--panel:#161919;--navy:#111313;--mag:#e0a51e;\n"
             " --mag-soft:#34270c;--ok:#8fd19e;--warn:#ffd35f}")
TOOL_EXTRA = """
/* Pour Profit look (2026-12-09): headings in Big Shoulders, gold buttons with dark lettering, dark panels outlined */
h1,h2{font-family:"Big Shoulders Display","Arial Narrow",sans-serif;text-transform:uppercase;letter-spacing:.012em;font-weight:900}
h1{line-height:1}
.brand{display:inline-flex;align-items:center;gap:10px;font-family:"Big Shoulders Display",sans-serif;letter-spacing:.05em;text-transform:uppercase}
.brand img{width:34px;height:34px}
.top{background:rgba(8,9,9,.96);border-bottom:1px solid var(--line)}
.home{color:var(--soft)}
.go{background:linear-gradient(180deg,#ffd35f,#e0a51e);color:#12110c}
.big.main,.cta,.before,.gw{border:1px solid var(--line)}
.big.main{background:#161919}
.per button.sel{background:var(--mag);color:#12110c}
.sbar i.pay,.dot.pay,.c-pay{background:#d9d9d2 !important}
.c-fixed{background:#f2948a}.c-mat{background:#8a8e8b}.c-help{background:#8bbcff}.c-drive{background:#b79cf0}.c-fees{background:#5c615e}
.v-break{background:#34270c}.v-real{background:#13251a}.note.warn{background:#34270c}
"""
def tool_page(s):
    s = re.sub(r":root\{color-scheme:light dark;.*?--warn:light-dark\(#a15c00,#ffb547\)\}", TOOL_ROOT, s, flags=re.S)
    s = s.replace("light-dark(#fff3dd,#3a2a08)", "#34270c").replace("light-dark(#e2f6ec,#0b3324)", "#13251a")
    s = s.replace(".big.main b{color:#ff4d8d}", ".big.main b{color:#ffd35f}")
    s = s.replace(".before b{color:#ffb547}", ".before b{color:#ffd35f}").replace(".gw .eb{color:#ffb547", ".gw .eb{color:#ffd35f")
    s = s.replace("#c9d2ea", "#b9bbb5").replace("color:#dbe1f2", "color:#b9bbb5").replace("color:#fff", "color:#f1f1ec")
    s = s.replace("border:2px solid #fff", "border:2px solid #b9bbb5")
    s = s.replace("</style>", TOOL_EXTRA + "</style>", 1)
    s = s.replace('<a class="brand" href="/">The Concrete CFO</a>', '<a class="brand" href="/"><img src="/emblem-128.png" alt="" width="34" height="34">The Concrete CFO</a>')
    # any inline colours inside these pages too
    s = re.sub(r'style="([^"]*)"', lambda m: 'style="' + mapcss(m.group(1)) + '"', s)
    return s

for name in ["index", "groundwork", "privacy", "check", "tools", "late-truck"]:
    path = f"site/{name}.html"
    s = fonts(head(path))
    if name in ("check", "tools", "late-truck"):
        s = tool_page(s)
    else:
        s = inline_page(s)
        s = header_inline(s)
        s = s.replace("</style>", PAGE_CSS + "</style>", 1)
        if name == "privacy":   # its header is class-styled: same wordmark idea, in CSS
            s = s.replace(">by Pour Profit CFO Group<", ">From Pour Profit CFO Group<")
            s = s.replace("</style>", ".brand{text-transform:uppercase;letter-spacing:.05em}.by{font-family:'IBM Plex Mono',monospace;font-weight:600;font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:#ffd35f !important;padding-top:4px}\nheader{border-bottom:1px solid #353938}\n</style>", 1)
    open(path, "w").write(s)
    left = sorted(set(m.lower() for m in HEX.findall(s)))
    print(name, "colours left:", " ".join(left))
