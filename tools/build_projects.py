"""Build projects.json for the Agentic OS app from Obsidian project status notes.

Usage: python3 build_projects.py OUT.json NOTE.md [NOTE.md ...]
A note has YAML front matter (project, status, updated), a **Goal:** line,
a "## Done" bullet list and a "## Next" checkbox list.
"""
import json, re, sys

def clean(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)
    t = re.sub(r'`(.+?)`', r'\1', t)
    t = re.sub(r"\bCharlie's\b", 'your', t)
    t = re.sub(r'\bCharlie publishes\b', 'you publish', t)
    t = re.sub(r'\bCharlie\b', 'You', t)
    t = t.strip()
    return t[:1].upper() + t[1:]

def parse(path):
    s = open(path, encoding='utf-8').read()
    fm, body = {}, s
    m = re.match(r'---\n(.*?)\n---\n', s, re.S)
    if m:
        body = s[m.end():]
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1); fm[k.strip()] = v.strip()
    goal = re.search(r'\*\*Goal:\*\*\s*(.+)', body)
    sections, cur = {}, None
    for line in body.splitlines():
        h = re.match(r'##\s+(.+)', line)
        if h: cur = h.group(1).strip().lower(); sections[cur] = []; continue
        if cur and re.match(r'\s*- ', line): sections[cur].append(line.strip()[2:])
    nxt = []
    for item in sections.get('next', []):
        c = re.match(r'\[( |x|X)\]\s*(.+)', item)
        done, text = (c.group(1).lower() == 'x', c.group(2)) if c else (False, item)
        owner = ''
        o = re.match(r'(\w+):\s*(.+)', clean(text))
        if o and o.group(1) in ('You', 'Claude'): owner, text = o.group(1), o.group(2)
        nxt.append({'text': clean(text), 'owner': owner, 'done': done})
    return {'name': fm.get('project', path), 'status': clean(fm.get('status', '')), 'updated': fm.get('updated', ''),
            'goal': clean(goal.group(1)) if goal else '', 'done': [clean(x) for x in sections.get('done', [])],
            'next': nxt, 'rules': clean(' '.join(l for l in body.split('## Rules')[1].strip().splitlines())) if '## Rules' in body else ''}

out = sys.argv[1]
json.dump({'projects': [parse(p) for p in sys.argv[2:]]}, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
