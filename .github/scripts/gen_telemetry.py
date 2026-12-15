import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = "sahil-exe-17"
OUT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

THEMES = {
    "dark": {"bg": "#080808", "in": "#030303", "st": "#242424", "t1": "#FFFFFF", "t2": "#D4D4D4", "t3": "#737373", "bar_bg": "#171717"},
    "light": {"bg": "#FFFFFF", "in": "#F7F7F7", "st": "#D4D4D4", "t1": "#000000", "t2": "#262626", "t3": "#525252", "bar_bg": "#E5E5E5"},
}


def gh_get(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "sahil-exe-17-telemetry"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def rel_time(iso_str: str) -> str:
    dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    diff = int((datetime.now(timezone.utc) - dt).total_seconds())
    if diff < 3600:
        return f"{max(1, diff // 60)}m ago"
    if diff < 86400:
        return f"{diff // 3600}h ago"
    return f"{diff // 86400}d ago"


def main():
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=12")
    non_forks = [r for r in repos if not r.get("fork")]
    latest = non_forks[0] if non_forks else repos[0]
    repo_name = latest["name"]
    pushed_ago = rel_time(latest["pushed_at"])

    try:
        commits = gh_get(f"https://api.github.com/repos/{USERNAME}/{repo_name}/commits?per_page=1")
        msg = commits[0]["commit"]["message"].splitlines()[0][:58]
    except Exception:
        msg = "Active development"

    # Aggregate top languages across recent non-fork repos
    lang_totals = {}
    for r in non_forks[:10]:
        try:
            langs = gh_get(r["languages_url"])
            for k, v in langs.items():
                lang_totals[k] = lang_totals.get(k, 0) + v
        except Exception:
            pass

    total_bytes = sum(lang_totals.values()) or 1
    top_langs = sorted(lang_totals.items(), key=lambda x: x[1], reverse=True)[:5]

    for mode, t in THEMES.items():
        # 1. active-{mode}.svg
        active_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="76" viewBox="0 0 1180 76" role="img" aria-label="Active Signal">
  <rect width="1180" height="76" rx="14" fill="{t["bg"]}" stroke="{t["st"]}" stroke-width="1.5"/>
  <circle cx="28" cy="38" r="4" fill="{t["t1"]}"><animate attributeName="opacity" values="1;0.15;1" dur="1.4s" repeatCount="indefinite"/></circle>
  <text x="44" y="33" font-family="{FONT_MONO}" font-size="9.5" font-weight="800" letter-spacing="1.8" fill="{t["t3"]}">ACTIVE SIGNAL // LAST PUSHED</text>
  <text x="44" y="54" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{t["t1"]}">{html.escape(repo_name)}</text>
  <line x1="290" y1="18" x2="290" y2="58" stroke="{t["st"]}" stroke-width="1"/>
  <text x="312" y="33" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="1.6" fill="{t["t3"]}">LATEST COMMIT</text>
  <text x="312" y="54" font-family="{FONT_MONO}" font-size="13" fill="{t["t2"]}">&quot;{html.escape(msg)}&quot;</text>
  <text x="1152" y="43" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["t1"]}">{html.escape(pushed_ago)} · LIVE</text>
</svg>'''
        with open(os.path.join(OUT_DIR, f"active-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(active_svg)

        # 2. langs-{mode}.svg
        bars = []
        bx = 26
        bar_total_w = 1128
        shades = [t["t1"], t["t2"], t["t3"], t["st"], t["t3"]]
        legend = []
        lx = 26
        for idx, (lname, bcount) in enumerate(top_langs):
            pct = (bcount / total_bytes) * 100
            bw = max(12, (bcount / total_bytes) * bar_total_w)
            bars.append(f'<rect x="{bx:.1f}" y="52" width="{bw:.1f}" height="12" rx="3" fill="{shades[idx % len(shades)]}"/>')
            bx += bw + 3
            legend.append(
                f'<rect x="{lx}" y="82" width="8" height="8" rx="2" fill="{shades[idx % len(shades)]}"/>'
                f'<text x="{lx + 15}" y="90" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["t1"]}">{html.escape(lname.upper())} <tspan fill="{t["t3"]}">{pct:.1f}%</tspan></text>'
            )
            lx += max(150, len(lname) * 9 + 85)

        langs_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="112" viewBox="0 0 1180 112" role="img" aria-label="Language Velocity Bar">
  <rect width="1180" height="112" rx="16" fill="{t["bg"]}" stroke="{t["st"]}" stroke-width="1.5"/>
  <text x="26" y="34" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" letter-spacing="2" fill="{t["t1"]}">CODE VELOCITY // TOP LANGUAGES</text>
  <text x="1154" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t["t3"]}">LIVE REPOSITORY TELEMETRY</text>
  <rect x="26" y="52" width="1128" height="12" rx="4" fill="{t["bar_bg"]}"/>
  {"".join(bars)}
  {"".join(legend)}
</svg>'''
        with open(os.path.join(OUT_DIR, f"langs-{mode}.svg"), "w", encoding="utf-8") as f:
            f.write(langs_svg)

    print("Generated active and langs SVGs successfully.")


if __name__ == "__main__":
    main()
