"""Parse every README.md revision since 2024-06 and print, per commit, the
Available Images table rows (image name + beta/preview flag + labels)."""
import re, subprocess, sys, json

repo, commits_file, out = sys.argv[1], sys.argv[2], sys.argv[3]
commits = [l.split() for l in open(commits_file) if l.strip()]
commits.reverse()  # oldest first
timeline = []
for h, date in commits:
    txt = subprocess.run(['git', '-C', repo, 'show', f'{h}:README.md'],
                         capture_output=True, text=True).stdout
    sec = txt.split('## Available Images', 1)[1].split('\n## ', 1)[0] if '## Available Images' in txt else ''
    rows = []
    for line in sec.splitlines():
        if not line.startswith('|') or line.startswith('| Image') or line.startswith('| --') or line.startswith('|--'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        name = re.sub(r'<br>.*', '', cells[0])
        flag = 'beta' if re.search(r'beta', name, re.I) else ('preview' if re.search(r'preview', line, re.I) else 'GA')
        name = re.sub(r'<sup>.*?</sup>|!\[beta\]\([^)]*\)|`beta`', '', name).strip()
        labels = re.findall(r'`([^`]+)`', line)
        link = re.findall(r'\[([A-Za-z0-9.\-]+)\]\s*\|?\s*$', line.split('![Endpoint')[0].rstrip(' |') + ' |')
        rows.append({'name': name, 'flag': flag, 'labels': labels, 'line': line[:200]})
    timeline.append({'commit': h, 'date': date, 'rows': rows})
json.dump(timeline, open(out, 'w'), indent=1)
prev = None
for t in timeline:
    s = sorted(f"{r['name']}[{r['flag']}]" for r in t['rows'])
    if s != prev:
        added = sorted(set(s) - set(prev or []))
        removed = sorted(set(prev or []) - set(s))
        print(t['date'][:10], t['commit'][:8], '+', added, '-', removed)
        prev = s
