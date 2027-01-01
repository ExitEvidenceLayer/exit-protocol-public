#!/usr/bin/env python3
"""Compare EXIT's public claims with the live service (standard library only; read-only; one GET per document).

  python3 -I claims_check.py --repo DIR [--live-dir DIR] [--now EPOCH]

Checks (each a named boolean; the exit code is 0 only when all hold):
  api_description_version   the repository's openapi.json info.version equals the live https://api.exit-protocol.io/openapi.json version
  live_rows_match_flags     every STATUS.md table row whose status says LIVE and names a reader has its live_* flag true on the status
                            route, and every true live_* flag has such a row (a route that is live but undocumented is also a mismatch)
  free_period_wording       when the status route reports a continuation with no end date, no sentence of the homepage or the roadmap may say
                            the service is open "until"/"to" the first period's end without also saying it continues; STATUS.md's free-API row
                            must say the service continues
  sitemap_not_behind_pages  every sitemap <lastmod> is not earlier than the HTTP Last-Modified date of the page it names (the file's time on
                            the server: a redeploy that rewrote the file counts as a change), and not in the future. v3 (4 Nov): every
                            <url> entry is accounted for (XML parse, any element order); a page date that cannot be read is a mismatch, never
                            a skip (one HEAD request per page); an entry without <lastmod> fails unless UNDATED_OK names the check that covers
                            it (only /log/); no dated entry checked at all fails; sitemap_coverage in the output states what was checked.
                            v4 (21 Nov): an undated entry listed in UNDATED_FRESH (only /control-map/, rebuilt every night after the
                            00:30 UTC anchor) passes only when its page's HTTP Last-Modified is at most 26 hours old and not in the future;
                            an unreadable date is a mismatch; v5 (29 Dec): the daily page, the role page (at most 26 hours) and the weekly
                            report (at most 8 days) are listed there too; v6 (31 Dec): the control events page (at most 26 hours) too; v7 (1 Jan 2027): the
                            two network pages, /network-changes/ (at most 26 hours) and /network-days/ (one file a day, at most 30 hours)
  status_client_row_version the STATUS.md row "Public script/agent client" names the API description version it describes, and that
                            version equals the repository's openapi.json info.version (the sentence about the copy, checked against the copy —
                            added 2 November after that sentence was found a version behind); when exit_mcp.py is in the checkout, the row's
                            "(N tools, server X)" must also match the MCP server's own tool list and version; since 10 Nov the server versions the row names are
                            compared. This guards against accidental drift by the row's own author, not against deliberate hiding. The description
                            cell is lightly normalised (HTML entities decoded, NFKC, and U+00AD, U+200B-U+200D, U+2060, U+FEFF, backslashes,
                            "*", "_" and backticks removed; inline HTML tags, links and other invisible characters are not removed). In that
                            text every three-part X.Y.Z number must equal exit_mcp.py's server version, wherever it stands, and every digit
                            before "tool(s)" with up to three words or an ASCII hyphen between is read as a tool count and must equal it. The
                            strict "server X" form and the "(N tools, server X.Y.Z)" tuple are read on the raw cell. Only one row whose raw
                            label contains "script/agent client" is allowed, and a row naming a
                            server fails when exit_mcp.py is absent (the sentinel had skipped it: it fetched only
                            STATUS.md, openapi.json and this file)
  spec_version_matches      STATUS.md's "(SPEC.txt) is version X" equals the version in the first line of the live log/SPEC.txt (added 3 Nov
                            after STATUS still said 1.4 while the specification was 1.5)
  reanchor_wording          when the live log/runs.json shows a heartbeat run (outcome HEARTBEAT_*), no sentence of STATUS.md (or ROADMAP.md
                            when present in the checkout) may say that re-anchoring an unchanged root has not been needed yet (added 3 Nov)
  readme_hash_table         every SHA-256 value (64 hexadecimal characters) in README.md equals the sha256 of the file named in backticks
                            before it on the same line, read from the checkout; a value with no file before it, a file outside the checkout
                            or missing from it, and a README with no file hash at all are mismatches; every file named in the README's
                            `shasum -a 256 ...` and `Get-FileHash ...` commands must have a value listed; when README.md pins
                            tools/exit_log_verify.py, exit_evidence.py's VERIFIER_SHA256 must equal it (added 14 Nov: the table had stayed
                            stale for three commits, 2-10 Nov). No network read: it compares the README with the files of the same checkout
                            (the sentinel fetches both from the same commit), not with any other copy, such as the agent tools package
  api_md_schema_ids         every schema id written in full in docs/API.md (exit.<name>/<number>) is named by the live API description
                            (https://api.exit-protocol.io/openapi.json, the bytes check 1 read; no second read), and at the newest version
                            the description names for that schema; a docs/API.md with no such id is a mismatch. Short forms of earlier
                            versions ("`/4`") and policy ids are not read. It compares the text with the description, not with the answers
                            the service sends, which need a key (added 14 Nov: on 2 Nov docs/API.md and the description said
                            contract schema /3 while the service answered /4)
                            Historical ids must be written in docs/API.md in short form ("`/4`"): written in full, an older id fails
These three are the last rules added for now: a public claim is checked here only when it was found wrong on the public surface.
DIR for --repo is a checkout (or a folder holding STATUS.md, openapi.json, exit_mcp.py, README.md, the files README.md lists and docs/API.md). --live-dir replaces every network read with files of the same
names under that folder (early-access.json, openapi.json, index.html, ROADMAP.html, sitemap.xml, headers.json, SPEC.txt, runs.json) — used by
the tests only."""
import hashlib, html, json, os, re, sys, time, unicodedata, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

SITE = 'https://exit-protocol.io'; API = 'https://api.exit-protocol.io'
ROW_FLAGS = {                     # STATUS.md row label fragment -> live_* flags on /v0/early-access
    'Any Solana token mint': ('live_mint_research',), 'Ethereum own-contract reader': ('live_contract_research',),
    'Issuer freeze status': ('live_freeze_research',), 'SPL Governance realm and proposals': ('live_governance_research', 'live_governance_proposals'),
    'LayerZero V2 pathway and peer': ('live_layerzero_research', 'live_layerzero_peer'), 'Launch facts of a pump.fun mint': ('live_launch_facts',)}
ROW_VERSION = re.compile(r'version (\d{4}-\d{2}-\d{2}\.(?:[a-z][a-z-]*\.)?\d+(?:\.[a-z][a-z-]*\.\d+)*)')
UNDATED_OK = {'/log/': 'anchor_within_26h and run_within_26h of the log sentinel (the daily run rewrites /log/ at 00:30 UTC)'}
UNDATED_FRESH = {'/control-map/': 26 * 3600,           # v4: rebuilt every night after the daily anchor; its own Last-Modified is checked here
                 '/control-map/daily/': 26 * 3600, '/control-map/roles/': 26 * 3600, '/control-events/': 26 * 3600, '/control-diff/': 8 * 86400,
                 '/network-changes/': 26 * 3600, '/network-days/': 30 * 3600}   # v5: pages that a daily or a weekly job writes
UNTIL = re.compile(r'(open|runs|available)\s+(until|to|through)\s+24\s+November\s+2026', re.I)
HEX64 = re.compile(r'(?<![0-9A-Za-z])[0-9A-Fa-f]{64}(?![0-9A-Za-z])')          # a SHA-256 value as README.md writes it
TICKED_FILE = re.compile(r'`([A-Za-z0-9_./][A-Za-z0-9_./-]*\.[A-Za-z0-9]+)`')     # a file name in backticks: no spaces, has an extension
HASH_COMMANDS = re.compile(r'`(?:shasum -a 256|Get-FileHash -Algorithm SHA256)\s+([^`]+)`')
SCHEMA_ID = re.compile(r'(?<![\w.-])exit\.([a-z0-9]+(?:-[a-z0-9]+)*)/(\d+)(?![\w/]|\.\d)')   # a schema id written in full: exit.<name>/<n>


class Live:
    def __init__(self, live_dir=None):
        self.dir = live_dir; self.headers = {}
        if live_dir:
            p = os.path.join(live_dir, 'headers.json'); self.headers = json.load(open(p)) if os.path.exists(p) else {}

    def get(self, url, name):
        if self.dir:
            if name.startswith('headers:'):                       # a HEAD-like lookup: fixtures carry only the headers
                return b'', self.headers.get(name, {})
            with open(os.path.join(self.dir, name), 'rb') as fh:
                return fh.read(), self.headers.get(name, {})
        req = urllib.request.Request(url, headers={'User-Agent': 'exit-claims-check/1', 'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read(), {k.lower(): v for k, v in r.headers.items()}

    def head(self, url, name):
        """Headers only (v3): a page's date needs no body, and a cut-short body must not turn into a skipped check."""
        if self.dir:
            return self.headers[name]                             # KeyError when the fixture has no headers for the page: unreadable
        req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'exit-claims-check/1', 'Cache-Control': 'no-cache'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return {k.lower(): v for k, v in r.headers.items()}


def status_rows(md):
    rows = []
    for line in md.splitlines():
        if line.startswith('|') and line.count('|') >= 4 and not set(line) <= set('|-: '):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) >= 2 and cells[0] not in ('Surface',):
                rows.append((cells[0], cells[1], cells[2] if len(cells) > 2 else ''))
    return rows


def readme_hashes(repo):
    """Check 8: the SHA-256 values README.md lists, against the files of the same checkout. Returns {'rows': [...], 'problems': [...]}."""
    root = os.path.realpath(repo); rows, problems = [], []
    with open(os.path.join(root, 'README.md'), encoding='utf-8') as fh:
        text = fh.read()
    for no, line in enumerate(text.splitlines(), 1):
        for m in HEX64.finditer(line):
            value = m.group(0).lower(); before = list(TICKED_FILE.finditer(line[:m.start()]))
            if not before:
                problems.append('README.md line %d: the SHA-256 %s... names no file before it on its line' % (no, value[:8])); continue
            name = before[-1].group(1); row = {'line': no, 'file': name, 'readme': value, 'actual': None}; rows.append(row)
            path = os.path.realpath(os.path.join(root, name))
            if name.startswith('/') or '..' in name.split('/') or not path.startswith(root + os.sep):
                problems.append('README.md line %d names %s, which is outside the checkout' % (no, name)); continue
            if not os.path.isfile(path):
                problems.append('README.md line %d lists %s, which is not in the checkout, so its value was not checked' % (no, name)); continue
            with open(path, 'rb') as fh:
                row['actual'] = hashlib.sha256(fh.read()).hexdigest()
            if row['actual'] != value:
                problems.append('README.md line %d lists %s as %s...; the file in the checkout is %s...' % (no, name, value[:8], row['actual'][:8]))
    if not rows:
        problems.append('README.md lists no file SHA-256')
    listed = {r['file'] for r in rows}
    for m in HASH_COMMANDS.finditer(text):                   # a file the reader is told to hash must have a value to compare with
        for name in re.split(r'[\s,]+', m.group(1).strip()):
            if name and name not in listed:
                problems.append('README.md tells readers to hash %s but lists no SHA-256 for it' % name)
    pins = sorted({r['readme'] for r in rows if r['file'] == 'tools/exit_log_verify.py'})
    ev = os.path.join(root, 'exit_evidence.py')
    if pins:
        if not os.path.isfile(ev):
            problems.append('README.md pins tools/exit_log_verify.py, but exit_evidence.py is not in the checkout, so its pin was not compared')
        else:
            with open(ev, encoding='utf-8') as fh:
                pin = re.search(r"^VERIFIER_SHA256\s*=\s*['\"]([0-9a-fA-F]{64})['\"]", fh.read(), re.M)
            if not pin:
                problems.append('exit_evidence.py has no VERIFIER_SHA256 to compare with the README pin')
            elif [pin.group(1).lower()] != pins:
                problems.append('README.md pins tools/exit_log_verify.py as %s; exit_evidence.py VERIFIER_SHA256 is %s...' % (', '.join(p[:8] + '...' for p in pins), pin.group(1)[:8]))
    return {'rows': rows, 'problems': problems}


def api_md_schema_ids(repo, live_api):
    """Check 9: the schema ids docs/API.md writes in full, against every string (keys and values) of the live API description.
    Returns {'rows': [...], 'live_not_in_docs': [...], 'problems': [...]}."""
    with open(os.path.join(repo, 'docs', 'API.md'), encoding='utf-8') as fh:
        text = fh.read()
    live, todo = {}, [live_api]
    while todo:
        o = todo.pop()
        if isinstance(o, dict):
            todo.extend(o.keys()); todo.extend(o.values())
        elif isinstance(o, list):
            todo.extend(o)
        elif isinstance(o, str):
            for m in SCHEMA_ID.finditer(o):
                live.setdefault(m.group(1), set()).add(int(m.group(2)))
    rows, problems = [], []
    for no, line in enumerate(text.splitlines(), 1):
        for m in SCHEMA_ID.finditer(line):
            name, version = m.group(1), int(m.group(2)); named = ['exit.%s/%d' % (name, v) for v in sorted(live.get(name, ()))]
            rows.append({'line': no, 'id': m.group(0), 'live': named})
            if not named:
                problems.append('docs/API.md line %d names %s; the live API description names no exit.%s schema' % (no, m.group(0), name))
            elif version != max(live[name]):
                problems.append('docs/API.md line %d says %s; the live API description names %s' % (no, m.group(0), ', '.join(named)))
    if not rows:
        problems.append('docs/API.md names no schema id in full (exit.<name>/<number>)')
    in_docs = {r['id'].rsplit('/', 1)[0] for r in rows}
    return {'rows': rows, 'problems': problems,
            'live_not_in_docs': sorted('exit.%s/%d' % (n, max(v)) for n, v in live.items() if 'exit.' + n not in in_docs)}


def main(argv):
    args = dict(zip(argv[1::2], argv[2::2]))
    repo = args.get('--repo') or '.'; live = Live(args.get('--live-dir')); now = float(args.get('--now') or time.time())
    out = {'format': 'exit.claims-check/1', 'run_at': datetime.fromtimestamp(now, timezone.utc).isoformat(), 'checks': {}, 'mismatches': []}
    def miss(check, text):
        out['checks'][check] = False; out['mismatches'].append({'check': check, 'detail': text})
    # 1. API description version
    live_api = None; live_tried = False           # the live description as check 1 read it; check 9 reuses these bytes
    try:
        repo_v = json.load(open(os.path.join(repo, 'openapi.json')))['info']['version']
        live_tried = True                         # check 1 reached its live read; check 9 names which of the two cases it was
        live_api = json.loads(live.get(API + '/openapi.json', 'openapi.json')[0]); live_v = live_api['info']['version']
        out['api_description'] = {'repository': repo_v, 'live': live_v}
        out['checks']['api_description_version'] = repo_v == live_v
        if repo_v != live_v: miss('api_description_version', 'repository %s, live %s' % (repo_v, live_v))
    except Exception as e:
        miss('api_description_version', 'unreadable: ' + type(e).__name__)
    # 2. LIVE rows vs flags
    try:
        ea = json.loads(live.get(API + '/v0/early-access', 'early-access.json')[0]); flags = {k: v for k, v in ea.items() if k.startswith('live_')}
        md = open(os.path.join(repo, 'STATUS.md'), encoding='utf-8').read(); rows = status_rows(md)
        out['checks']['live_rows_match_flags'] = True; covered = set()
        for label, status, _ in rows:
            for frag, fl in ROW_FLAGS.items():
                if frag.lower() in label.lower():
                    covered |= set(fl); is_live = 'LIVE' in status.upper()
                    for f in fl:
                        if is_live and not flags.get(f): miss('live_rows_match_flags', 'STATUS row "%s" says LIVE but %s is %r' % (label, f, flags.get(f)))
                        if not is_live and flags.get(f): miss('live_rows_match_flags', 'STATUS row "%s" is not LIVE but %s is true' % (label, f))
        for f, v in flags.items():
            if v and f not in covered: miss('live_rows_match_flags', 'live flag %s true but no STATUS row documents it' % f)
        out['live_flags'] = flags
    except Exception as e:
        miss('live_rows_match_flags', 'unreadable: ' + type(e).__name__)
    # 3. free-period wording
    try:
        cont = ea.get('continuation') or {}; continuing = bool(cont.get('enabled_at')) and cont.get('ends_at') is None
        out['continuation'] = {'enabled_at': cont.get('enabled_at'), 'ends_at': cont.get('ends_at'), 'continuing': continuing}
        out['checks']['free_period_wording'] = True
        if continuing:
            for name, url in (('index.html', SITE + '/'), ('ROADMAP.html', SITE + '/ROADMAP.html')):
                text = re.sub(r'<[^>]+>', ' ', live.get(url, name)[0].decode('utf-8', 'replace'))
                for sentence in re.split(r'(?<=[.!?])\s+', text):
                    if UNTIL.search(sentence) and 'continu' not in sentence.lower():   # "runs to 24 November; access then continues" is correct wording
                        miss('free_period_wording', '%s says "%s" without saying the service continues' % (name, UNTIL.search(sentence).group(0)))
            free_rows = [s + ' ' + b for l, s, b in rows if '30-day free' in l.lower() or 'free first api' in l.lower()]
            if not free_rows or not any('continu' in r.lower() for r in free_rows): miss('free_period_wording', 'STATUS.md free-API row does not say the service continues')
    except Exception as e:
        miss('free_period_wording', 'unreadable: ' + type(e).__name__)
    # 4. sitemap vs pages (v3: every entry accounted for; an unreadable page date or an uncovered undated entry is a mismatch)
    try:
        sm = live.get(SITE + '/sitemap.xml', 'sitemap.xml')[0].decode(); out['checks']['sitemap_not_behind_pages'] = True; out['sitemap'] = []
        if '<!DOCTYPE' in sm or '<!ENTITY' in sm:
            raise ValueError('DOCTYPE in sitemap')
        name_of = lambda e: e.tag.rsplit('}', 1)[-1]  # noqa: E731
        urls = [u for u in ET.fromstring(sm) if name_of(u) == 'url']
        cov = out['sitemap_coverage'] = {'entries': len(urls), 'dated_checked': 0, 'undated_allowed': {}, 'undated_fresh': {}}
        for u in urls:
            f = {name_of(c): (c.text or '').strip() for c in u}; loc, lastmod = f.get('loc', ''), f.get('lastmod')
            if not loc.startswith(SITE):
                miss('sitemap_not_behind_pages', 'an entry without an exit-protocol.io <loc>: %r' % loc[:80]); continue
            path = loc[len(SITE):] or '/'
            if not lastmod:
                if path in UNDATED_OK:
                    cov['undated_allowed'][path] = UNDATED_OK[path]; out['sitemap'].append({'path': path, 'lastmod': None, 'covered_by': UNDATED_OK[path]})
                elif path in UNDATED_FRESH:
                    try:
                        page_mod = parsedate_to_datetime(live.head(loc, 'headers:' + path)['last-modified'])
                        age = now - page_mod.timestamp()
                    except Exception as e:
                        miss('sitemap_not_behind_pages', '%s: undated, and the page Last-Modified is unreadable (%s)' % (path, type(e).__name__)); continue
                    cov['undated_fresh'][path] = {'page_last_modified': page_mod.isoformat(), 'age_hours': round(age / 3600, 2), 'limit_hours': UNDATED_FRESH[path] / 3600}
                    out['sitemap'].append({'path': path, 'lastmod': None, 'page_last_modified': page_mod.isoformat()})
                    if age > UNDATED_FRESH[path] or age < -300:
                        miss('sitemap_not_behind_pages', '%s is undated and its page Last-Modified %s is %.1f hours old (limit %d)' % (path, page_mod.isoformat(), age / 3600, UNDATED_FRESH[path] // 3600))
                else:
                    miss('sitemap_not_behind_pages', '%s has no <lastmod> and no other check covers it' % path)
                continue
            lm = datetime.fromisoformat(lastmod).replace(tzinfo=timezone.utc)
            if lm.timestamp() > now + 86400: miss('sitemap_not_behind_pages', '%s lastmod %s is in the future' % (path, lastmod))
            try:
                page_mod = parsedate_to_datetime(live.head(loc, 'headers:' + path)['last-modified'])
            except Exception as e:
                miss('sitemap_not_behind_pages', '%s: the page Last-Modified is unreadable (%s)' % (path, type(e).__name__))
                out['sitemap'].append({'path': path, 'lastmod': lastmod, 'page_last_modified': None}); continue
            cov['dated_checked'] += 1; out['sitemap'].append({'path': path, 'lastmod': lastmod, 'page_last_modified': page_mod.isoformat()})
            if page_mod.date() > lm.date(): miss('sitemap_not_behind_pages', '%s changed %s but the sitemap says %s' % (path, page_mod.date(), lastmod))
        if not cov['dated_checked']: miss('sitemap_not_behind_pages', 'no dated sitemap entry was checked')
    except Exception as e:
        miss('sitemap_not_behind_pages', 'unreadable: ' + type(e).__name__)
    # 5. the status row about the client/API copy, checked against the copy itself (and the MCP server file when present)
    try:
        crow = [(l, st, b) for l, st, b in rows if 'script/agent client' in l.lower()]
        if not crow: miss('status_client_row_version', 'no STATUS row names the public script/agent client')
        else:
            cell = crow[0][2]; m = ROW_VERSION.search(cell)
            out['client_row'] = {'version_in_row': m.group(1) if m else None, 'repository_openapi_version': repo_v, 'files_checked': False}
            out['checks']['status_client_row_version'] = True
            if len(crow) > 1:                           # 10 Nov (L-528): one client row; a second one (a commented-out copy included) is never left unread
                miss('status_client_row_version', 'STATUS.md has %d rows naming the public script/agent client; only one is allowed' % len(crow))
            if not m: miss('status_client_row_version', 'the client row names no API description version')
            elif m.group(1) != repo_v: miss('status_client_row_version', 'the client row says version %s; the repository copy is %s' % (m.group(1), repo_v))
            mcp = os.path.join(repo, 'exit_mcp.py'); tm = re.search(r'\((\d+) tools?, server v?(\d+\.\d+\.\d+)\)', cell)
            strict_re = r'(?i)\bserver\b[\s:*`]*(?:version[\s:*`]*)?v?(\d+(?:\.\d+)+(?:-[0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*)?)'
            strict = re.findall(strict_re, cell)
            # 10 Nov (L-528, round 3, frozen by the loop brake): values, not positions, against accidental drift (not deliberate hiding). Light
            # normalisation: entities, NFKC, and the listed characters removed (see the docstring). Every three-part X.Y.Z number is a server version
            # claim wherever it stands, and every digit before "tool(s)" (up to three words between) is a tool count claim; each must equal exit_mcp.py.
            seen = re.sub('[\u00ad\u200b-\u200d\u2060\ufeff\\\\*_`]', '', unicodedata.normalize('NFKC', html.unescape(cell)))
            triples = re.findall(r'(?<!\d)(?<!\d\.)(\d+\.\d+\.\d+)(?!\.?\d)', seen)
            named = sorted(set(strict) | set(triples)); out['client_row']['row_servers_named'] = named
            tool_claims = [t.group(1) for t in re.finditer(r'(?i)(?<![\w.-])(\d+)(?:[\s-]+[a-z][\w/]*){0,3}?[\s-]*tools?\b', seen)]
            if named and not os.path.exists(mcp):       # a row that names a server is checked against exit_mcp.py, or fails
                miss('status_client_row_version', 'the client row names server %s, but exit_mcp.py is not in the checkout, so it was not checked' % ', '.join(named))
            elif os.path.exists(mcp) and named:
                src = open(mcp, encoding='utf-8').read(); sv = re.search(r'"serverInfo":\s*\{[^}]*"version":\s*"([^"]+)"', src)
                n = len(set(re.findall(r'\{\s*"name":\s*"(exit_[a-z0-9_]+)",\s*"description"', src)))   # every tool entry (TOOLS = [...] and TOOLS.extend([...])) starts name, description
                out['client_row'].update({'files_checked': True, 'mcp_server_version': sv.group(1) if sv else None, 'mcp_tools': n, 'row_tools': int(tm.group(1)) if tm else None, 'row_server': tm.group(2) if tm else None, 'row_servers_named': named, 'row_tool_counts_named': sorted(set(tool_claims))})
                for v in named:
                    if not sv or v != sv.group(1): miss('status_client_row_version', 'the client row says server %s; exit_mcp.py says %s' % (v, sv.group(1) if sv else None))
                told = [x for x in tool_claims if int(x) != n]
                if not tm: miss('status_client_row_version', 'the client row names a server but not as "(N tools, server X.Y.Z)", so its tool count was not checked')
                elif told: miss('status_client_row_version', 'the client row says %s tools; exit_mcp.py lists %d' % (told[0], n))
    except Exception as e:
        miss('status_client_row_version', 'unreadable: ' + type(e).__name__)
    # 6. log specification version
    try:
        spec = live.get(SITE + '/log/SPEC.txt', 'SPEC.txt')[0].decode('utf-8', 'replace')
        sv = re.search(r'specification, version (\d+\.\d+)', spec.split('\n', 1)[0]); st = re.findall(r'\(SPEC\.txt\) is version (\d+\.\d+)', md)
        out['spec'] = {'live': sv.group(1) if sv else None, 'status_md': st}; out['checks']['spec_version_matches'] = True
        if not sv: miss('spec_version_matches', 'the live SPEC.txt names no version in its first line')
        elif not st: miss('spec_version_matches', 'STATUS.md names no log specification version')
        elif any(v != sv.group(1) for v in st): miss('spec_version_matches', 'STATUS.md says %s; SPEC.txt is %s' % (', '.join(st), sv.group(1)))
    except Exception as e:
        miss('spec_version_matches', 'unreadable: ' + type(e).__name__)
    # 7. re-anchoring wording
    try:
        runs = json.loads(live.get(SITE + '/log/runs.json', 'runs.json')[0]).get('runs', [])
        beats = [r.get('at') for r in runs if str(r.get('outcome') or '').startswith('HEARTBEAT')]
        out['checks']['reanchor_wording'] = True; out['heartbeat_runs'] = len(beats)
        if beats:
            bad = re.compile(r're-anchor\w*[^.|]{0,200}?not (?:yet )?(?:been )?needed|NOT YET NEEDED[^.|\n]{0,160}re-anchor', re.I)
            texts = {'STATUS.md': md}
            if os.path.exists(os.path.join(repo, 'ROADMAP.md')): texts['ROADMAP.md'] = open(os.path.join(repo, 'ROADMAP.md'), encoding='utf-8').read()
            for name, t in texts.items():
                m = bad.search(t)
                if m: miss('reanchor_wording', '%s says re-anchoring is not needed yet, but %d heartbeat run(s) exist: "%s"' % (name, len(beats), m.group(0)[:120]))
    except Exception as e:
        miss('reanchor_wording', 'unreadable: ' + type(e).__name__)
    # 8. README file hashes vs the files of the same checkout (13 Nov, outside review: the table stayed stale for three commits)
    try:
        rh = readme_hashes(repo); out['readme_hashes'] = rh['rows']; out['checks']['readme_hash_table'] = True
        for p in rh['problems']: miss('readme_hash_table', p)
    except Exception as e:
        miss('readme_hash_table', 'unreadable: ' + type(e).__name__)
    # 9. schema ids in docs/API.md vs the live API description (14 Nov: docs/API.md had said contract schema /3 on 2 Nov)
    try:
        if not isinstance(live_api, dict):
            miss('api_md_schema_ids', 'unreadable: ' + ('the live API description was not read' if live_tried else
                 'check 1 stopped at the repository openapi.json, before any live read') + ' (see api_description_version)')
        else:
            si = api_md_schema_ids(repo, live_api); out['api_md_schema_ids'] = {'rows': si['rows'], 'live_not_in_docs': si['live_not_in_docs']}
            out['checks']['api_md_schema_ids'] = True
            for p in si['problems']: miss('api_md_schema_ids', p)
    except Exception as e:
        miss('api_md_schema_ids', 'unreadable: ' + type(e).__name__)
    out['ok'] = all(out['checks'].values()) and not out['mismatches']
    print(json.dumps(out, indent=1, sort_keys=True)); return 0 if out['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
