import json, os, urllib.request

def fetch():
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
    weeks{contributionDays{contributionCount weekday}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": q, "variables": {"u": os.environ["GH_USER"]}}).encode(),
        {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

def build(weeks, dur=24):
    W, H = len(weeks) * 14 + 30, 150
    cells, targets = [], []
    for x, w in enumerate(weeks):
        for d in w["contributionDays"]:
            px, py = 15 + x * 14, 35 + d["weekday"] * 14
            n = d["contributionCount"]
            color = "#161b22" if not n else "#0e4429" if n < 3 else "#1f6f5f" if n < 7 else "#45ffca"
            cells.append((px, py, color, n))
            if n: targets.append((px, py))
    step = max(1, len(targets) // 40)
    targets = targets[::step][:40]
    hit = {p: 0.05 + 0.85 * i / max(1, len(targets)) for i, p in enumerate(targets)}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" rx="10" fill="#0d1117"/>',
         '<text x="15" y="20" fill="#45ffca" font-family="monospace" font-size="12">&gt; DROP ZONE : subhu339</text>']
    for px, py, color, n in cells:
        t = hit.get((px, py))
        a = "" if t is None else (f'<animate attributeName="fill" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
             f'values="{color};#ff9f43;#30363d" keyTimes="0;{t:.4f};{t+0.02:.4f}"/>')
        s.append(f'<rect x="{px}" y="{py}" width="11" height="11" rx="2" fill="{color}">{a}</rect>')
    s.append(f'<circle cx="{W/2}" cy="83" fill="none" stroke="#58a6ff" stroke-width="2" opacity="0.6">'
             f'<animate attributeName="r" values="{W/2};60" dur="{dur}s" repeatCount="indefinite"/></circle>')
    if targets:
        pts = [(x + 5.5, y + 5.5) for x, y in targets]
        times = [0] + [hit[p] for p in targets] + [1]
        pos = [pts[0]] + pts + [pts[-1]]
        s.append('<g stroke="#ff4d4d" stroke-width="1.5" fill="none"><circle r="9"/>'
                 '<path d="M-14 0H-5M5 0H14M0 -14V-5M0 5V14"/>'
                 f'<animateTransform attributeName="transform" type="translate" dur="{dur}s" repeatCount="indefinite" '
                 f'values="{";".join(f"{x},{y}" for x, y in pos)}" keyTimes="{";".join(f"{t:.4f}" for t in times)}"/></g>')
    s.append('</svg>')
    return "".join(s)

if __name__ == "__main__":
    os.makedirs("dist", exist_ok=True)
    open("dist/battle.svg", "w").write(build(fetch()))
