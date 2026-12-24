"""Draw the share images: one 1280x640 card per repository (Settings > Social preview) and the portfolio's og-card.

    python scripts/build_social.py --repos ~/path/to/clones [--only safetrail og]

Same black, red and cream as pajiala99.github.io. Every picture on a card is a real screenshot from that repository.
Needs Google Chrome; the fonts come from Google Fonts.
"""
import argparse
import html
import subprocess
import tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400..700&family=JetBrains+Mono:wght@500..700&family=Outfit:wght@400..900&display=block');
*{box-sizing:border-box;margin:0}
html,body{width:%(w)dpx;height:%(h)dpx;overflow:hidden}
body{position:relative;background:radial-gradient(900px 560px at 12%% -20%%,rgba(210,43,54,.34),transparent 66%%),
 radial-gradient(760px 520px at 104%% 112%%,rgba(240,122,42,.14),transparent 62%%),#100E0F;
 color:#F3EDE6;font:500 28px/1.42 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.text{position:absolute;left:72px;top:0;bottom:0;width:%(tw)dpx;display:flex;flex-direction:column;justify-content:center;padding-bottom:36px}
.eyebrow{font:600 19px/1.3 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:#F07A2A}
h1{font:800 %(fs)dpx/1.0 Outfit,sans-serif;letter-spacing:-.022em;margin:20px 0 22px}
p{color:#CBC2BA;text-wrap:balance}
.by{position:absolute;left:72px;bottom:46px;display:flex;align-items:center;gap:13px;font:600 21px/1 Outfit,sans-serif;color:#F3EDE6}
.hp{width:38px;height:38px;border:2px solid #D22B36;border-radius:10px;display:grid;place-items:center;color:#EE4E58;font:800 16px/1 Outfit,sans-serif}
.shot{position:absolute;border-radius:16px;box-shadow:0 0 0 1px rgba(243,237,230,.18),0 30px 80px rgba(0,0,0,.55);object-fit:cover;background:#181516}
.phone{border-radius:30px;box-shadow:0 0 0 7px #211D1F,0 0 0 8px rgba(243,237,230,.22),0 30px 80px rgba(0,0,0,.6)}
.red{color:#D22B36}
.bars{position:absolute;right:72px;top:118px;width:500px;padding:34px 36px;border-radius:20px;background:#181516;box-shadow:0 0 0 1px rgba(243,237,230,.16),0 30px 80px rgba(0,0,0,.5)}
.bars .said{font:800 66px/1 Outfit,sans-serif;letter-spacing:-.02em;margin:10px 0 26px}
.bars .cap{font:500 18px/1.4 'JetBrains Mono',monospace;color:#A39991}
.row{display:grid;grid-template-columns:118px 1fr 82px;align-items:center;gap:16px;font:600 22px/1 Inter;margin-top:20px;color:#CBC2BA}
.row:first-of-type{color:#F3EDE6}.row i{height:10px;border-radius:6px;background:#2A2527;display:block;overflow:hidden}
.row b{display:block;height:100%%;border-radius:6px;background:#D22B36}.row span:last-child{text-align:right;font-variant-numeric:tabular-nums}
"""
TEAM = "Hardik Pajiala and team"


def shot(path: Path, left: int, top: int, width: int, height: int, focus: str = "0 0", cls: str = "") -> str:
    return (f'<img class="shot {cls}" src="{path.resolve().as_uri()}" '
            f'style="left:{left}px;top:{top}px;width:{width}px;height:{height}px;object-position:{focus}">')


def words(eyebrow: str, title: str, line: str, by: str = "Hardik Pajiala") -> str:
    return (f'<div class="text"><div class="eyebrow">{html.escape(eyebrow)}</div><h1>{title}</h1>'
            f'<p>{html.escape(line)}</p></div><div class="by"><span class="hp">HP</span>{by}</div>')


def prediction_bars() -> str:
    """The live demo's real output for the held-out "Hello" clip (ishara/docs/browser-demo-hello.jpg)."""
    rows = "".join(f'<div class="row"><span>{w}</span><i><b style="width:{p}%"></b></i><span>{p}%</span></div>'
                   for w, p in (("Hello", 96.6), ("Giraffe", 0.1), ("Man", 0.1), ("Green", 0.1)))
    return ('<div class="bars"><div class="cap">a clip it never trained on</div><div class="said">Hello</div>'
            f'{rows}</div>')


def cards(r: Path) -> dict:
    phone = r / "BIOS-SafeTrail/docs/screenshots/phone"
    return {
        "safetrail": (560, 84, words("First place · BIOS 2026", "SafeTrail",
                      "Warns trekkers before they walk into danger, and keeps their SOS safe when there's no signal.", TEAM)
                      + shot(phone / "10-landslide-alert.png", 700, 72, 246, 533, cls="phone")
                      + shot(phone / "13-sos-pending-offline.png", 978, 72, 246, 533, cls="phone")),
        "ishara": (560, 96, words("Runs in your browser", "Ishara",
                   "Reads 315 words of Indian Sign Language from a webcam and speaks them aloud.", TEAM) + prediction_bars()),
        "pramaan": (500, 84, words("AI agent", "PRAMAAN",
                    "Investigates a job offer for fraud. Fixed rules decide the verdict, and every finding quotes its source.", TEAM)
                    + shot(r / "pramaan/docs/app-verdict.png", 628, 92, 820, 512)),
        "parchi": (500, 96, words("Serverless on AWS", "Parchi",
                   "Drop in a bill: a chain of AWS services reads it, checks it, files it and emails you.", TEAM)
                   + shot(r / "parchi/docs/screenshots/dashboard.png", 628, 72, 760, 782)),
        "slotwise": (500, 90, words("Constraint solver · Java", "SlotWise",
                     "Builds clash-free timetables for a whole department, or proves that none can exist.", TEAM)
                     + shot(r / "academic-timetable-generator/docs/screenshots/timetable-batch.png", 628, 92, 860, 534)),
        "jagah": (520, 100, words("Computer vision", "Jagah",
                  "Spots library seats held by a bag or a bottle with nobody there.")
                  + shot(r / "Jagah-ELC/docs/seat-held.jpg", 690, 84, 518, 460)),
        "maryada": (500, 92, words("Live call monitor", "Maryada",
                    "Checks loan-recovery calls against the RBI's conduct rules while the call is happening.", TEAM)
                    + shot(r / "maryada/docs/img/live-monitor.png", 628, 92, 860, 538)),
        "cricket": (500, 72, words("PySpark · Delta Lake · ML", "Cricket win probability",
                    "Two million real balls turned into every team's chance of winning, ball by ball.")
                    + shot(r / "cricket-winprob-lakehouse/docs/asia-cup-final-card.png", 606, 53, 620, 533)),
        "og": (640, 118, '<div class="text" style="padding-bottom:66px"><div class="eyebrow">Backend · Data engineering · ML &amp; AI</div>'
               '<h1><span class="red">HARDIK</span><br>PAJIALA</h1><p>I build the whole system, not one layer of it.</p></div>'
               '<div class="by" style="color:#CBC2BA;font-size:23px"><span class="hp">HP</span>First place, BIOS 2026 · pajiala99.github.io</div>'
               + shot(phone / "10-landslide-alert.png", 890, 64, 230, 499, cls="phone")),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repos", type=Path, required=True, help="folder that holds the cloned repositories")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "assets/social")
    ap.add_argument("--only", nargs="*", help="card names; default: all")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, (text_w, font, body) in cards(args.repos).items():
        if args.only and name not in args.only:
            continue
        w, h = (1200, 627) if name == "og" else (1280, 640)
        page = f"<!doctype html><meta charset=utf-8><style>{CSS % dict(w=w, h=h, tw=text_w, fs=font)}</style><body>{body}"
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / f"{name}.html"
            src.write_text(page, encoding="utf-8")
            target = args.out / f"{name}.png"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                            f"--user-data-dir={tmp}/profile", f"--window-size={w},{h}", "--force-device-scale-factor=1",
                            "--virtual-time-budget=6000", f"--screenshot={target}", src.as_uri()],
                           check=True, capture_output=True)
        print(f"{target}  {target.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
