"""Pull the Climbing tracking workbook from OneDrive and write data/climbing.json.

Reads every sheet named "Climbing <year>". In each sheet it looks for:
  - the sends table (header row containing "Route Name")
  - the goals table (header row containing "Name" and "Goal V-Points")
  - the team goal (cell under "Team Goal V-Points")
"""
import datetime as dt
import io
import json
import os
import re
import sys

import openpyxl
import requests

SHARE_URL = os.environ["ONEDRIVE_SHARE_URL"]
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "climbing.json")
UA = {"User-Agent": "Mozilla/5.0 (climbing-sync)"}


def is_xlsx(b):
    return b[:2] == b"PK"


def download():
    base = SHARE_URL.split("?")[0]
    tries = [
        base + "?download=1",
        SHARE_URL + ("&" if "?" in SHARE_URL else "?") + "download=1",
    ]
    s = requests.Session()
    for url in tries:
        r = s.get(url, headers=UA, allow_redirects=True, timeout=60)
        print(f"try {tries.index(url)}: status={r.status_code} type={r.headers.get('content-type')} bytes={len(r.content)} final_host={requests.utils.urlparse(r.url).netloc}")
        if r.ok and is_xlsx(r.content):
            return r.content
        # The share page sometimes carries a direct download URL in its HTML
        m = re.search(r'"(?:downloadUrl|FileGetUrl|@content\.downloadUrl)"\s*:\s*"([^"]+)"', r.text or "")
        if m:
            durl = m.group(1).encode().decode("unicode_escape")
            r2 = s.get(durl, headers=UA, timeout=60)
            print(f"  embedded url: status={r2.status_code} bytes={len(r2.content)}")
            if r2.ok and is_xlsx(r2.content):
                return r2.content
    sys.exit("Could not download the workbook as .xlsx")


def norm(v):
    return str(v).strip().lower() if v is not None else ""


def find(ws, pred):
    for row in ws.iter_rows():
        for c in row:
            if pred(c):
                return c
    return None


def as_date(v):
    if isinstance(v, dt.datetime):
        return v.date().isoformat()
    if isinstance(v, dt.date):
        return v.isoformat()
    if isinstance(v, (int, float)):  # Excel serial
        return (dt.date(1899, 12, 30) + dt.timedelta(days=int(v))).isoformat()
    if isinstance(v, str) and v.strip():
        for f in ("%m/%d/%Y", "%Y-%m-%d", "%m/%d/%y"):
            try:
                return dt.datetime.strptime(v.strip(), f).date().isoformat()
            except ValueError:
                pass
    return None


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# Older sheets (2026) have no Type column. Estimate it so the Bouldering and
# Sport/Trad breakdowns work; a Type typed into the sheet always wins.
YDS_IN_NAME = re.compile(r"\b(5\.\d{1,2}(?:[abcd](?:/[abcd])?)?[+-]?)")
HALF_POINT_SPORT = {2.5: "5.10a", 3.5: "5.10c", 4.5: "5.11a", 5.5: "5.11c", 8.5: "5.12c", 11.5: "5.13c"}


def infer_type(send):
    m = YDS_IN_NAME.search(send.get("route") or "")
    g = send.get("grade")
    if m:
        send["type"] = "Sport"
        send.setdefault("gradeText", m.group(1))
    elif g in HALF_POINT_SPORT:
        send["type"] = "Sport"
        send.setdefault("gradeText", HALF_POINT_SPORT[g])
    elif g is not None:
        send["type"] = "Boulder"
        label = "VB" if g < 0.5 else "V0" if g < 1 else f"V{int(g)}" if g == int(g) else None
        if label:
            send.setdefault("gradeText", label)
    else:
        return
    send["typeEstimated"] = True


def parse_sheet(ws):
    season = {"sends": [], "goals": {}, "teamGoal": None}

    hdr = find(ws, lambda c: norm(c.value) == "route name")
    if hdr:
        cols = {}
        # read the log's own columns only: stop at the first blank header cell, so the
        # grade, sender and crag lists to the right never leak into the sends
        for c in ws[hdr.row]:
            if c.column < hdr.column:
                continue
            if c.value is None:
                break
            cols[norm(c.value)] = c.column
        blank_run = 0
        for r in range(hdr.row + 1, ws.max_row + 1):
            row = {k: ws.cell(r, col).value for k, col in cols.items()}
            if not row.get("route name") and not row.get("sender"):
                blank_run += 1
                if blank_run > 5:
                    break
                continue
            blank_run = 0
            # 2026 sheets store points in "V-Grade"; 2027+ have "Grade" (text like
            # V3 or 5.11b) plus a "V-Points" formula column
            points_col = "v-points" if "v-points" in cols else "v-grade"
            send = {
                "route": str(row.get("route name") or "").strip(),
                "grade": num(row.get(points_col)),
                "sender": str(row.get("sender") or "").strip(),
                "location": str(row.get("location") or "").strip(),
                "date": as_date(row.get("date")),
                "video": str(row.get("video link") or "").strip() or None,
            }
            if row.get("grade") not in (None, ""):
                g = row.get("grade")
                send["gradeText"] = (f"{g:g}" if isinstance(g, float) else str(g)).strip()
            if row.get("type"):
                send["type"] = str(row.get("type")).strip().title()
            if send["grade"] is None and send.get("gradeText"):
                send["unscored"] = True
            if not send.get("type"):
                infer_type(send)
            link = ws.cell(r, cols["video link"]).hyperlink if "video link" in cols else None
            if link and link.target:
                send["video"] = link.target
            # keep any extra columns added later (Grade, Indoor/Outdoor, Flash, ...)
            for k, v in row.items():
                if k not in ("route name", "v-grade", "v-points", "grade", "type", "sender", "location", "date", "video link") and v not in (None, ""):
                    send[k] = v if isinstance(v, (int, float, str, bool)) else str(v)
            if send["sender"]:
                season["sends"].append(send)

    g = find(ws, lambda c: norm(c.value) == "goal v-points")
    if g:
        name_col = None
        for c in ws[g.row]:
            if norm(c.value) == "name":
                name_col = c.column
        if name_col:
            for r in range(g.row + 1, g.row + 50):
                n = ws.cell(r, name_col).value
                if not n:
                    break
                season["goals"][str(n).strip()] = num(ws.cell(r, g.column).value)

    # Crag List with a Region column beside it: crag -> region
    cl = find(ws, lambda c: norm(c.value) == "crag list")
    if cl and norm(ws.cell(cl.row, cl.column + 1).value) == "region":
        season["regions"] = {}
        for r in range(cl.row + 1, ws.max_row + 1):
            crag, region = ws.cell(r, cl.column).value, ws.cell(r, cl.column + 1).value
            if crag and region:
                season["regions"][" ".join(str(crag).split())] = str(region).strip()

    t = find(ws, lambda c: norm(c.value) == "team goal v-points")
    if t:
        for r in range(t.row + 1, t.row + 6):
            v = num(ws.cell(r, t.column).value)
            if v is not None:
                season["teamGoal"] = v
                break
    return season


# Crag names that mean the same place. Left side is matched case-insensitively.
CRAG_ALIASES = {
    "bronaugh": "Bronaugh Wall",
    "gallery": "The Gallery",
    "boneyard": "The Boneyard",
}


def tidy_crags(seasons):
    """Merge crag names that differ only by capitalization or spacing, plus
    the explicit aliases above, across every season."""
    counts = {}
    for season in seasons.values():
        for s in season["sends"]:
            loc = " ".join((s.get("location") or "").split())
            if loc:
                counts.setdefault(loc.lower(), {}).setdefault(loc, 0)
                counts[loc.lower()][loc] += 1
    best = {k: max(v.items(), key=lambda kv: (kv[1], kv[0] != kv[0].lower()))[0] for k, v in counts.items()}
    for season in seasons.values():
        for s in season["sends"]:
            key = " ".join((s.get("location") or "").split()).lower()
            if key:
                s["location"] = CRAG_ALIASES.get(key, best[key])


def main():
    content = download()
    wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True)
    seasons = {}
    for ws in wb.worksheets:
        m = re.fullmatch(r"\s*climbing\s+(\d{4})\s*", ws.title, re.I)
        if m:
            seasons[m.group(1)] = parse_sheet(ws)
            print(f"{ws.title}: {len(seasons[m.group(1)]['sends'])} sends, goals={seasons[m.group(1)]['goals']}, teamGoal={seasons[m.group(1)]['teamGoal']}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    old = None
    if os.path.exists(OUT):
        with open(OUT) as f:
            old = json.load(f)
            old.pop("updated", None)
    # Archive: keep every season already saved, even if its sheet was renamed or
    # deleted from the workbook. Seasons still in the workbook are refreshed.
    merged = dict((old or {}).get("seasons", {}))
    for y in sorted(set(merged) - set(seasons)):
        print(f"Climbing {y}: not in workbook, keeping archived copy ({len(merged[y].get('sends', []))} sends)")
    merged.update(seasons)
    tidy_crags(merged)
    # regions: newest sheet wins; keep earlier ones that were saved before
    regions = dict((old or {}).get("regions", {}))
    for y in sorted(merged):
        regions.update(merged[y].pop("regions", {}) or {})
    data = {"seasons": dict(sorted(merged.items()))}
    if regions:
        data["regions"] = dict(sorted(regions.items()))
    if old == data:
        print("No changes")
        return
    data["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
