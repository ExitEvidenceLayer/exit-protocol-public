#!/usr/bin/env python3
"""Verify EXIT's public evidence log yourself. Python 3.9 or later, standard library only. It imports nothing from EXIT: the leaf
rule and the RFC 6962 / RFC 9162 Merkle algorithms are restated here, so the check is independent of EXIT's own code.

  python3 exit_log_verify.py proof BUNDLE [--tx TX.json | --rpc URL] [--notaries NOTARIES]
  python3 exit_log_verify.py log SOURCE [--rpc URL]
  python3 exit_log_verify.py leaf BINDING --log SOURCE [--rpc URL] [--event EVENT | --answer BODY]
  python3 exit_log_verify.py ots SOURCE [--bitcoin explorers | --bitcoin NODE_URL [--bitcoin-cookie FILE] | --bitcoin HEADERS]
  proof, log and leaf may add  --trust github,dns,site [--hub NOTARIES] [--dns-txt FILE]

proof  Checks one record: the record and its salt give the leaf, the audit path leads to the stated root, and the anchor transaction
       on Solana carries exactly that tree size and root in an EXIT-ROOT-v1 memo, signed by the stated notary key. TX.json is a
       getTransaction reply (encoding jsonParsed) you fetched yourself from any provider; --rpc fetches it at finalized commitment.
       --notaries is notaries.json from the log (file or URL); the signer must be listed there.
log    Checks the whole log: every root in roots.json is the Merkle root of the first N published leaves, every consistency proof
       shows that each tree extends the previous one (nothing removed or rewritten), and every anchor names a published root. With
       --rpc it also fetches every anchor transaction and checks its memo and signer.
leaf   Checks a private record you hold (a binding {record, salt} that EXIT gave your account, for example in a watch change or a
       webhook): it recomputes the leaf, finds it in the published leaves, computes the audit path from those leaves (no private
       bundle is published or needed), checks it against the first anchored root that contains it, and with --rpc checks that
       anchor's transaction and signer (notaries.json of the same log). BINDING may also be the saved value of an answer's
       X-EXIT-Log-Binding header. --answer BODY is a local file with the exact response body bytes you received; it must hash to
       the record's result_sha256. --event EVENT is the full watch event (all parts) for a radar binding.
ots    Checks the OpenTimestamps proofs of the anchor memos (SPEC.txt section 4a): every entry of SOURCE/ots.json is the
       statement and proof served under its name, the statement is the memo of exactly that anchor in anchors.json and
       roots.json lists its size and root, the proof parses under the strict rules of exit_ots_verify.py with the
       statement's SHA-256 as its file digest, and its status, Bitcoin heights and pending calendars equal what ots.json
       lists. With --bitcoin it also checks every Bitcoin attestation against the block header at its height:
       "explorers" asks two public explorers (a convenience, not independent), an http(s) URL is your own Bitcoin Core
       node (--bitcoin-cookie FILE: its .cookie file), any other value is a file of "<height> <160 hex>" header lines you
       trust. From Bitcoin height 981792 on the header must also stand in the header chain SOURCE/ots-headers.bin (or read from
       the explorers), which is checked from a pinned block by Bitcoin's own retarget rule; your own node checks that itself.
       Without --bitcoin the Bitcoin part is reported NOT CHECKED. Pending proofs are counted, never passed.
--trust github,dns,site  First requires the notary keys to be the same in three copies kept apart, and refuses (exit 1) before any
       other check when one copy is missing, malformed or lists other keys: the log's notaries.json (SOURCE/notaries.json, or --notaries,
       or https://exit-protocol.io/log/notaries.json for proof without --notaries), NOTARIES.md in the public repository
       github.com/ExitEvidenceLayer/exit-protocol-public (or --hub, a local or https copy), and the DNS TXT record
       _exit-notary.exit-protocol.io, read through DNS-over-HTTPS at dns.google, or from --dns-txt FILE holding what your own resolver
       printed for dig +short TXT _exit-notary.exit-protocol.io. When they agree, anchor signers are checked against that notaries.json.
       During a key change the copies are updated one after another and may disagree for a while; the check refuses until they agree.
       Agreement shows that the keys were not changed in one copy alone; it does not show who controls the copies.
BUNDLE, BINDING, NOTARIES and SOURCE may be local paths or https URLs; SOURCE is the log folder, e.g. https://exit-protocol.io/log/

Exit code 0 only if every check passed. What a passing check proves and does not prove is printed with the result."""
import base64
import hashlib
import http.client
import json
import re
import socket
import struct
import sys
import threading
import urllib.parse
import urllib.request
import urllib.error
import time
from datetime import datetime, timezone

DOMAIN = b'EXIT-LEAF-v1'
MEMO_PROGRAMS = ('MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr', 'Memo1UhkJRfHyvLMcVucJwxXeuD728EqVDDwQDxFMNo')
MEMO = re.compile(r'EXIT-ROOT-v1 ([0-9]+) ([0-9a-f]{64}) ([0-9]{4}-[0-9]{2}-[0-9]{2}) ([0-9]+)')
PROVES = ('The supplied record matches a leaf committed by the verified anchor no later than its block time, under the fetched chain evidence. This does not establish possession of the raw evidence bytes named in the record.')
NOT_PROVEN = ['that the chain state described by the evidence is true: check the evidence at its own slot or block',
              'that EXIT knew it earlier than the anchor: known_at is EXIT\'s own statement',
              'that leaf index order is chronological knowledge order (append-sequence/2 may admit late records)', 'that nothing was left out of the log', 'who controls any address', 'possession of all raw evidence bytes named by their hashes']


def _h(b):
    return hashlib.sha256(b).digest()


def load(src):
    if src.startswith('https://'):
        return json.loads(_get(src))
    with open(src, encoding='utf-8') as fh:
        return json.load(fh)


def load_binding(src):
    """A binding as JSON, or the saved value of an X-EXIT-Log-Binding header (base64url; a byte-order mark, the header name and
    surrounding quotes are tolerated). Raises ValueError with a reason when the file holds no usable binding."""
    if src.startswith('https://'):
        value = load(src)
    else:
        with open(src, 'rb') as fh:
            raw = fh.read()
        try:
            value = json.loads(raw)            # JSON in UTF-8, UTF-16 or UTF-32, with or without a byte-order mark
        except ValueError:
            value = None
        text = raw.decode(json.detect_encoding(raw)).lstrip('\ufeff').strip()
        if isinstance(value, str):             # a quoted header value is valid JSON text: use the string itself
            text, value = value.strip(), None
        if text.lower().startswith('x-exit-log-binding:'):
            text = text.split(':', 1)[1].strip()
        if len(text) >= 2 and text[0] == text[-1] and text[0] in '"\'':
            text = text[1:-1].strip()
        if value is None:
            try:
                value = json.loads(text)
            except ValueError:
                try:
                    value = json.loads(base64.urlsafe_b64decode(text + '=' * (-len(text) % 4)))
                except (ValueError, TypeError) as e:
                    raise ValueError('not a binding: neither JSON nor a base64url header value') from e
    if isinstance(value, dict) and value.get('status') == 'NOT_BOUND':
        raise ValueError('this answer was not bound to the log (NOT_BOUND %s)' % value.get('reason'))
    if not (isinstance(value, dict) and isinstance(value.get('record'), dict) and isinstance(value.get('salt'), str)):
        raise ValueError('not a binding: record and salt are required')
    return value


def leaf_data(record, salt_hex):
    body = json.dumps(record, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
    return _h(DOMAIN + bytes.fromhex(salt_hex) + body)


def mth(leaves):
    """RFC 6962 Merkle tree hash over leaf data: H(0x00||d) for leaves, H(0x01||l||r) for nodes, split at the largest power of
    two below n."""
    if not leaves:
        return _h(b'')
    if len(leaves) == 1:
        return _h(b'\x00' + leaves[0])
    k = 1
    while k << 1 < len(leaves):
        k <<= 1
    return _h(b'\x01' + mth(leaves[:k]) + mth(leaves[k:]))


def audit_path(m, leaves):
    """RFC 6962 section 2.1.1 PATH(m, D[n]) over leaf data, restated independently of EXIT's log code."""
    n = len(leaves)
    if n <= 1:
        return []
    k = 1
    while k << 1 < n:
        k <<= 1
    if m < k:
        return audit_path(m, leaves[:k]) + [mth(leaves[k:])]
    return audit_path(m - k, leaves[k:]) + [mth(leaves[:k])]


def included(index, size, data, path, root):
    """RFC 9162 section 2.1.3.2."""
    if not _nat(index) or not _nat(size) or not 0 <= index < size:
        return False
    fn, sn, r = index, size - 1, _h(b'\x00' + data)
    for p in path:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = _h(b'\x01' + p + r)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            r = _h(b'\x01' + r + p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == root


def consistent(first, second, first_root, second_root, path):
    """RFC 9162 section 2.1.4.2."""
    if not 0 < first <= second:
        return False
    if first == second:
        return path == [] and first_root == second_root
    if not path:
        return False
    if first & (first - 1) == 0:
        path = [first_root] + list(path)
    fn, sn = first - 1, second - 1
    while fn & 1:
        fn >>= 1
        sn >>= 1
    fr = sr = path[0]
    for c in path[1:]:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            fr = _h(b'\x01' + c + fr)
            sr = _h(b'\x01' + c + sr)
            if not fn & 1:
                while fn and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            sr = _h(b'\x01' + sr + c)
        fn >>= 1
        sn >>= 1
    return fr == first_root and sr == second_root and sn == 0


def fetch_tx(rpc, signature, attempts=5, sleep=time.sleep):
    """getTransaction at finalized commitment. A rate limit (HTTP 429) or a provider error is retried with backoff (honouring
    Retry-After up to 30 s); if every attempt fails, the result names the failure instead of crashing, and the anchor check
    reports it as not verified."""
    body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'getTransaction',
                       'params': [signature, {'encoding': 'jsonParsed', 'commitment': 'finalized',
                                              'maxSupportedTransactionVersion': 1}]}).encode()
    last = 'no attempt'
    for i in range(attempts):
        req = urllib.request.Request(rpc, data=body, headers={'Content-Type': 'application/json', 'User-Agent': 'exit-log-verify/1'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                reply = json.loads(r.read())
            if not isinstance(reply, dict) or reply.get('error') is not None:
                # A 200 response may still be a JSON-RPC provider failure. Do not mistake it for a missing transaction.
                err = reply.get('error') if isinstance(reply, dict) else None
                code = err.get('code') if isinstance(err, dict) else None
                last = 'JSON-RPC provider error' + (' %s' % code if type(code) is int else '')
                delay = min(30.0, 2.0 ** i)
            else:
                return reply
        except urllib.error.HTTPError as e:
            last = 'HTTP %d' % e.code
            if e.code != 429 and e.code < 500:
                break
            wait = e.headers.get('Retry-After') if e.headers else None
            delay = min(30.0, float(wait)) if wait and wait.replace('.', '', 1).isdigit() else min(30.0, 2.0 ** i)
        except (urllib.error.URLError, OSError, ValueError) as e:
            last = type(e).__name__
            delay = min(30.0, 2.0 ** i)
        if i + 1 < attempts:
            sleep(delay)
    return {'rpc_error': '%s after %d attempt(s); retry later or use another provider' % (last, attempts)}


NULL_RESULT = ('the provider returned no transaction (it may be missing, not finalized yet, or older than this provider keeps); '
               'check it with --rpc and a provider that keeps older transactions')


def check_anchor(tx, anchor, size, root_hex, notaries=None):
    """The anchor transaction must be the named one, succeed, carry exactly one EXIT-ROOT-v1 memo with this size and root, and be
    signed by the named notary key (listed in notaries.json when given)."""
    fail = lambda why: {'anchor_ok': False, 'why': why}
    integer = lambda x: type(x) is int and x >= 0
    if not isinstance(tx, dict):
        return fail('not a getTransaction result (missing, or not finalized yet)')
    if tx.get('rpc_error') or tx.get('error') is not None:
        return fail('RPC unavailable: provider error or request failure')
    if not isinstance(anchor, dict) or not integer(size):
        return fail('anchor size must be a non-negative integer (not boolean)')
    if not isinstance(root_hex, str) or not re.fullmatch('[0-9a-f]{64}', root_hex):
        return fail('anchor root must be a 32-byte lowercase hexadecimal hash')
    if ('size' in anchor and (not integer(anchor['size']) or anchor['size'] != size)) or ('root' in anchor and anchor['root'] != root_hex):
        return fail('published anchor names a different or malformed size or root')
    if not isinstance(anchor.get('signature'), str) or not anchor['signature']:
        return fail('published anchor signature is missing or malformed')
    keys = None
    if notaries is not None:
        if (not isinstance(notaries, dict) or not isinstance(notaries.get('notaries'), list)
                or any(not isinstance(n, dict) or not isinstance(n.get('public_key'), str) or not n['public_key']
                       for n in notaries['notaries'])):
            return fail('malformed notaries.json')
        keys = {n['public_key'] for n in notaries['notaries']}
    if 'result' in tx and tx['result'] is None:
        # LQ-031: a null result has three possible causes, as on the /log/ page (verify.js NULL_UNEXCUSED).
        return fail(NULL_RESULT)
    res = tx.get('result')
    if not isinstance(res, dict):
        return fail('not a getTransaction result (missing, or not finalized yet)')
    if any(not integer(x) for x in (res.get('slot'), res.get('blockTime'), anchor.get('slot'), anchor.get('block_time'))):
        return fail('anchor slot and block time must be non-negative integers (not boolean)')
    meta = res.get('meta')
    if not isinstance(meta, dict) or 'err' not in meta:
        return fail('transaction success metadata is missing or malformed')
    if meta['err'] is not None:
        return fail('the transaction failed')
    txn = res.get('transaction')
    if (not isinstance(txn, dict) or not isinstance(txn.get('signatures'), list) or not txn['signatures']
            or any(not isinstance(sig, str) or not sig for sig in txn['signatures'])):
        return fail('transaction signatures are missing or malformed')
    msg = txn.get('message')
    if (not isinstance(msg, dict) or not isinstance(msg.get('accountKeys'), list)
            or not isinstance(msg.get('instructions'), list)
            or any(not isinstance(k, dict) or not isinstance(k.get('pubkey'), str)
                   or type(k.get('signer')) is not bool for k in msg['accountKeys'])
            or any(not isinstance(i, dict) for i in msg['instructions'])):
        return fail('transaction message is malformed')
    signers = [k['pubkey'] for k in msg['accountKeys'] if k['signer'] is True]
    memos = [i.get('parsed') for i in msg['instructions'] if i.get('programId') in MEMO_PROGRAMS]
    hits = [MEMO.fullmatch(m) for m in memos if isinstance(m, str) and MEMO.fullmatch(m)]
    out = {'anchor_signature': (txn.get('signatures') or [None])[0], 'anchor_slot': res.get('slot'),
           'anchor_block_time_utc': None, 'signers': signers}
    if isinstance(res.get('blockTime'), int):
        try:
            out['anchor_block_time_utc'] = datetime.fromtimestamp(res['blockTime'], timezone.utc).isoformat()
        except (ValueError, OverflowError, OSError):
            return fail('anchor block time is outside the supported UTC range')
    problems = []
    if len(hits) != 1:
        problems.append('not exactly one EXIT-ROOT-v1 memo')
    else:
        m = hits[0]
        out['memo'] = m.group(0)
        if int(m.group(1)) != size or m.group(2) != root_hex:
            problems.append('the memo names another tree size or root')
        if int(m.group(4)) >= int(m.group(1)) and int(m.group(1)) > 0:
            problems.append('the memo\'s previous size is not smaller than its size')
    if out['anchor_signature'] != anchor.get('signature'):
        problems.append('this is not the named anchor transaction')
    if anchor.get('notary') not in signers:
        problems.append('the named notary key did not sign it')
    if keys is not None and anchor.get('notary') not in keys:
        problems.append('the signer is not in notaries.json')
    if anchor.get('slot') != res.get('slot') or anchor.get('block_time') != res.get('blockTime'):
        problems.append('slot or block time differs from the published anchor')
    out['anchor_ok'] = not problems
    out['why'] = '; '.join(problems) or None
    return out



def _nat(value):
    return type(value) is int and value >= 0


def _hex32(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value) is not None


def _list_document(doc, key):
    if not isinstance(doc, dict) or not isinstance(doc.get(key), list) or any(not isinstance(x, dict) for x in doc[key]):
        raise ValueError('malformed ' + key + ' document')
    return doc[key]


def _check_log_documents(leaves_doc, roots_doc, anchors_doc, notaries=None):
    leaves = _list_document(leaves_doc, 'leaves')
    roots = _list_document(roots_doc, 'roots')
    anchors = _list_document(anchors_doc, 'anchors')
    if any(not _nat(x.get('index')) or not _hex32(x.get('leaf')) for x in leaves):
        raise ValueError('leaf indexes must be non-negative integers; leaves must be SHA-256 hashes')
    if any(not _nat(x.get('size')) or not _nat(x.get('prev_size')) or not _hex32(x.get('root'))
           or not isinstance(x.get('consistency_from_prev'), list)
           or any(not _hex32(y) for y in x['consistency_from_prev']) for x in roots):
        raise ValueError('malformed root sizes, hash or consistency proof')
    if any(not _nat(x.get('size')) or not _nat(x.get('slot')) or not _nat(x.get('block_time'))
           or not _hex32(x.get('root')) or not isinstance(x.get('signature'), str) or not x['signature']
           or not isinstance(x.get('notary'), str) or not x['notary'] for x in anchors):
        raise ValueError('malformed anchor document')
    if notaries is not None:
        if any(not isinstance(x.get('public_key'), str) or not x['public_key'] for x in _list_document(notaries, 'notaries')):
            raise ValueError('malformed notaries document')


def cmd_proof(argv):
    b = load(argv[0])
    trusted = trust_gate(argv, argv[argv.index('--notaries') + 1] if '--notaries' in argv else SITE_NOTARIES)
    if trusted:
        notaries = trusted[0]
    else:
        notaries = load(argv[argv.index('--notaries') + 1]) if '--notaries' in argv else None
    out = {'leaf_index': b['leaf_index'], 'tree_size': b['tree_size'], 'root': b['root'], 'record': b['record']}
    if trusted:
        out['trust'] = trusted[1]
    out['inclusion_ok'] = included(b['leaf_index'], b['tree_size'], leaf_data(b['record'], b['salt']),
                                   [bytes.fromhex(x) for x in b['audit_path']], bytes.fromhex(b['root']))
    a = b.get('anchor') or {}
    if a.get('size') != b['tree_size'] or a.get('root') != b['root']:
        out.update(anchor_ok=False, why='the bundle\'s anchor names another tree')
    elif '--tx' in argv:
        out.update(check_anchor(load(argv[argv.index('--tx') + 1]), a, b['tree_size'], b['root'], notaries))
    elif '--rpc' in argv:
        out.update(check_anchor(fetch_tx(argv[argv.index('--rpc') + 1], a['signature']), a, b['tree_size'], b['root'], notaries))
    out['verified'] = bool(out['inclusion_ok'] and out.get('anchor_ok', False))
    out['proves'] = PROVES if out['verified'] else ('Inclusion in the stated root only; the anchor was not checked.'
                                                     if out['inclusion_ok'] and 'anchor_ok' not in out else 'Nothing: a check failed.')
    out['does_not_prove'] = NOT_PROVEN
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out['verified'] else 1


def cmd_log(argv):
    base = argv[0] if argv[0].endswith('/') else argv[0] + '/'
    leaves_doc, roots_doc, anchors_doc = load(base + 'leaves.json'), load(base + 'roots.json'), load(base + 'anchors.json')
    trusted = trust_gate(argv, base + 'notaries.json')
    notaries = trusted[0] if trusted else load(base + 'notaries.json')
    _list_document(notaries, 'notaries')
    if any(not isinstance(n.get('public_key'), str) or not n['public_key'] for n in notaries['notaries']):
        raise ValueError('malformed notaries document')
    _check_log_documents(leaves_doc, roots_doc, anchors_doc)
    leaves = [bytes.fromhex(x['leaf']) for x in leaves_doc['leaves']]
    problems, by_size = [], {}
    if [x['index'] for x in leaves_doc['leaves']] != list(range(len(leaves))):
        problems.append('leaf indexes are not 0..n-1 in order')
    for r in roots_doc['roots']:
        by_size[r['size']] = r['root']
        if r['size'] > len(leaves) or mth(leaves[:r['size']]).hex() != r['root']:
            problems.append('root at size %d is not the hash of the first %d leaves' % (r['size'], r['size']))
        if r['prev_size']:
            if r['prev_size'] not in by_size or not consistent(r['prev_size'], r['size'], bytes.fromhex(by_size[r['prev_size']]),
                                                                 bytes.fromhex(r['root']),
                                                                 [bytes.fromhex(x) for x in r['consistency_from_prev']]):
                problems.append('consistency proof %d -> %d fails' % (r['prev_size'], r['size']))
    anchors = []
    for a in anchors_doc['anchors']:
        if by_size.get(a['size']) != a['root']:
            problems.append('anchor %s names a root that is not in roots.json' % a['signature'][:12])
        if '--rpc' in argv:
            time.sleep(0.3)                              # pace public providers (one request per anchor)
            res = check_anchor(fetch_tx(argv[argv.index('--rpc') + 1], a['signature']), a, a['size'], a['root'], notaries)
            anchors.append({'size': a['size'], 'anchor_ok': res['anchor_ok'], 'why': res['why'], 'memo': res.get('memo')})
            if not res['anchor_ok']:
                problems.append('anchor %s: %s' % (a['signature'][:12], res['why']))
    out = {'leaves': len(leaves), 'roots_checked': len(roots_doc['roots']), 'anchors_listed': len(anchors_doc['anchors']),
           'anchors_fetched': anchors, 'problems': problems, 'verified': not problems,
           'proves': 'Every published root is built from the published leaves, and each tree extends the previous one.'
                     + (' Every anchor transaction carries its root.' if '--rpc' in argv else ' Anchors were not fetched.')
           if not problems else 'Nothing: a check failed.'}
    if trusted:
        out['trust'] = trusted[1]
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out['verified'] else 1


def event_digest(value):
    """Independent full-event reconstruction; no EXIT service imports. Lists must contain every consistent multipart part."""
    if isinstance(value,list):
        if not value:raise ValueError('empty event parts')
        count=value[0].get('parts');base={k:v for k,v in value[0].items() if k not in ('part','parts','objects','states')}
        if type(count) is not int or count!=len(value) or sorted(p.get('part') for p in value)!=list(range(1,count+1)):raise ValueError('incomplete or duplicate parts')
        ordered=sorted(value,key=lambda p:p['part'])
        if any(p.get('parts')!=count or {k:v for k,v in p.items() if k not in ('part','parts','objects','states')}!=base for p in ordered):raise ValueError('inconsistent event parts')
        objects=[o for p in ordered for o in p['objects']]
        value=dict(base,objects=objects,states=[[o['signal_id'],o['state_hash']] for o in objects])
    if not isinstance(value,dict) or 'part' in value or 'parts' in value:raise ValueError('complete event required')
    payload={k:v for k,v in value.items() if k not in ('log','webhook_id')}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def cmd_leaf(argv):
    try:
        b = load_binding(argv[0])
        leaf_data(b['record'], b['salt'])
    except (OSError, ValueError, UnicodeError, TypeError) as e:
        print(json.dumps({'verified': False, 'why': str(e) or type(e).__name__}, indent=1, sort_keys=True))
        return 1
    base = argv[argv.index('--log') + 1]
    base = base if base.endswith('/') else base + '/'
    trusted = trust_gate(argv, base + 'notaries.json')
    leaves_doc, roots_doc, anchors_doc = load(base + 'leaves.json'), load(base + 'roots.json'), load(base + 'anchors.json')
    d = leaf_data(b['record'], b['salt'])
    out = {'record': b['record'], 'leaf': d.hex(), 'leaf_matches_binding': d.hex() == b.get('leaf', d.hex())}
    if trusted:
        out['trust'] = trusted[1]
    if '--event' in argv:
        try:out['event_matches_binding']=event_digest(load(argv[argv.index('--event')+1]))==b['record'].get('result_sha256')
        except (ValueError,KeyError,TypeError,IndexError):out['event_matches_binding']=False
        if not out['event_matches_binding']:
            out.update(verified=False,why='event content does not match the committed record');print(json.dumps(out,indent=1,sort_keys=True));return 1
    if '--answer' in argv:
        try:
            with open(argv[argv.index('--answer') + 1], 'rb') as fh:
                out['answer_matches_binding'] = hashlib.sha256(fh.read()).hexdigest() == b['record'].get('result_sha256')
        except (OSError, IndexError):
            out['answer_matches_binding'] = False
        if not out['answer_matches_binding']:
            out.update(verified=False, why='the answer body does not match the committed record (use the exact bytes received)')
            print(json.dumps(out, indent=1, sort_keys=True))
            return 1
    _check_log_documents(leaves_doc, roots_doc, anchors_doc)
    leaves = [bytes.fromhex(x['leaf']) for x in leaves_doc['leaves']]
    if d not in leaves:
        out.update(verified=False, why='the leaf is not in the published log yet (it is appended at the next daily anchor)')
        try:
            known = datetime.fromisoformat(b['record']['known_at'].replace('Z', '+00:00'))
            # r1.6 (review R15-F4): judge against the date of this copy of the log (its newest anchor), not today's clock, so an
            # old downloaded copy never says 'will not be' about a leaf appended after the copy was taken
            times = [a['block_time'] for a in anchors_doc.get('anchors', []) if type(a.get('block_time')) is int]
            copy_time = datetime.fromtimestamp(max(times), timezone.utc) if times else datetime.now(timezone.utc)
            if (copy_time - known).total_seconds() > 8 * 86400:
                out['why'] = ('the leaf is not in this copy of the log, which is more than eight days newer than the record: a private '
                              'record that is not admitted within seven days is discarded, so it will not be appended')
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError, OSError):
            pass
        print(json.dumps(out, indent=1, sort_keys=True))
        return 1
    i = leaves.index(d)
    roots = {r['size']: r['root'] for r in roots_doc['roots']}
    anchored = [a for a in anchors_doc['anchors'] if a['size'] > i and roots.get(a['size']) == a['root']]
    if not anchored:
        out.update(verified=False, leaf_index=i, why='the leaf is in the log but no anchored root contains it yet')
        print(json.dumps(out, indent=1, sort_keys=True))
        return 1
    a = min(anchored, key=lambda x: x['size'])
    path = audit_path(i, leaves[:a['size']])
    out.update(leaf_index=i, tree_size=a['size'], root=a['root'], audit_path=[p.hex() for p in path],
               inclusion_ok=included(i, a['size'], d, path, bytes.fromhex(a['root'])))
    if '--rpc' in argv:
        out.update(check_anchor(fetch_tx(argv[argv.index('--rpc') + 1], a['signature']), a, a['size'], a['root'],
                                trusted[0] if trusted else load(base + 'notaries.json')))
    out['verified'] = bool(out['inclusion_ok'] and out['leaf_matches_binding'] and out.get('anchor_ok', '--rpc' not in argv))
    out['proves'] = PROVES if out['verified'] and '--rpc' in argv else ('Inclusion in an anchored root of the published log; '
                                                                       'the anchor transaction was not fetched.' if out['verified'] else 'Nothing: a check failed.')
    out['does_not_prove'] = NOT_PROVEN
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out['verified'] else 1


# --trust github,dns,site: the notary keys must be the same in three copies kept apart. Keyless and client-only: three public
# reads, no account. A missing, malformed or disagreeing copy refuses before any other check.
TRUST_SOURCES = ('dns', 'github', 'site')
SITE_NOTARIES = 'https://exit-protocol.io/log/notaries.json'
HUB_NOTARIES = 'https://raw.githubusercontent.com/ExitEvidenceLayer/exit-protocol-public/main/NOTARIES.md'
DNS_NAME = '_exit-notary.exit-protocol.io'
DOH = 'https://dns.google/resolve?name=' + DNS_NAME + '&type=TXT'
TRUST_LIMIT = 1 << 20
_KEY = re.compile('[1-9A-HJ-NP-Za-km-z]{32,44}')
_QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')


class TrustRefused(Exception):
    def __init__(self, report):
        Exception.__init__(self, 'notary keys refused')
        self.report = report


def _get(url, accept=None, limit=None):
    """HTTPS GET. A redirect away from https and a body over the limit are refused."""
    headers = {'User-Agent': 'exit-log-verify/1'}
    if accept:
        headers['Accept'] = accept
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        if not r.geturl().startswith('https://'):
            raise ValueError('redirected away from https')
        body = r.read() if limit is None else r.read(limit + 1)
    if limit is not None and len(body) > limit:
        raise ValueError('response larger than %d bytes' % limit)
    return body


def _read_file(src):
    with open(src, 'rb') as fh:
        body = fh.read(TRUST_LIMIT + 1)
    if len(body) > TRUST_LIMIT:
        raise ValueError('file larger than %d bytes' % TRUST_LIMIT)
    return body


def _keyset(keys, what):
    if not keys:
        raise ValueError(what + ' lists no key')
    if any(not isinstance(k, str) or not _KEY.fullmatch(k) for k in keys):
        raise ValueError(what + ' has a malformed key')
    if len(set(keys)) != len(keys):
        raise ValueError(what + ' lists a key twice')
    return set(keys)


def site_keys(doc):
    """Keys of the log's notaries.json."""
    if (not isinstance(doc, dict) or not isinstance(doc.get('notaries'), list)
            or any(not isinstance(n, dict) for n in doc['notaries'])):
        raise ValueError('notaries.json is malformed')
    return _keyset([n.get('public_key') for n in doc['notaries']], 'notaries.json')


def hub_keys(text):
    """Keys of the one table in NOTARIES.md whose header starts with 'Solana public key'; each row's first cell is one key in
    backticks. The table ends at the first line that does not start with '|'."""
    lines = text.splitlines()
    heads = [i for i, line in enumerate(lines) if re.match(r'\|\s*Solana public key\s*\|', line)]
    if len(heads) != 1:
        raise ValueError('NOTARIES.md has %s key table' % ('no' if not heads else 'more than one'))
    i = heads[0] + 1
    if i >= len(lines) or not re.fullmatch(r'\|(\s*:?-+:?\s*\|)+', lines[i].strip()):
        raise ValueError('NOTARIES.md key table has no header separator')
    keys = []
    for line in lines[i + 1:]:
        if not line.startswith('|'):
            break
        m = re.match(r'\|\s*`([^`]*)`\s*\|', line)
        if not m:
            raise ValueError('NOTARIES.md has a malformed key row')
        keys.append(m.group(1))
    return _keyset(keys, 'NOTARIES.md')


def _txt_string(data):
    """One TXT record as text: quoted character-strings are joined ("a" "b" gives ab); unquoted text is taken as it is."""
    data = data.strip()
    if not data.startswith('"'):
        return data
    if not re.fullmatch(r'"(?:[^"\\]|\\.)*"(?:\s+"(?:[^"\\]|\\.)*")*', data):
        raise ValueError('DNS TXT record is malformed')
    return ''.join(re.sub(r'\\(.)', r'\1', p) for p in _QUOTED.findall(data))


def txt_keys(records):
    """Exactly one TXT record at the name must be v=exit-notary1; its keys field is a comma-separated list."""
    ours = [r for r in records if r.split(';', 1)[0].strip() == 'v=exit-notary1']
    if not ours:
        raise LookupError('no v=exit-notary1 TXT record')
    if len(ours) > 1:
        raise ValueError('more than one v=exit-notary1 TXT record')
    fields = {}
    for part in ours[0].split(';'):
        part = part.strip()
        if not part:
            continue
        name, sep, value = part.partition('=')
        if not sep or name.strip() in fields:
            raise ValueError('DNS TXT record is malformed')
        fields[name.strip()] = value.strip()
    if 'keys' not in fields:
        raise ValueError('DNS TXT record has no keys field')
    return _keyset([k.strip() for k in fields['keys'].split(',')], 'DNS TXT record')


def doh_records(body):
    """TXT records at DNS_NAME from a DNS-over-HTTPS JSON answer, and whether the resolver reported DNSSEC validation (AD)."""
    doc = json.loads(body)
    if not isinstance(doc, dict) or type(doc.get('Status')) is not int:
        raise ValueError('DNS answer is malformed')
    if doc['Status'] == 3:
        raise LookupError('the name does not exist (NXDOMAIN)')
    if doc['Status'] != 0:
        raise ValueError('DNS lookup failed with status %d' % doc['Status'])
    answers = doc.get('Answer', [])
    if not isinstance(answers, list) or any(not isinstance(a, dict) for a in answers):
        raise ValueError('DNS answer is malformed')
    records = []
    for a in answers:
        if a.get('type') == 16 and isinstance(a.get('name'), str) and a['name'].rstrip('.').lower() == DNS_NAME:
            if not isinstance(a.get('data'), str):
                raise ValueError('DNS TXT record is malformed')
            records.append(_txt_string(a['data']))
    return records, doc.get('AD') is True


def trust_gate(argv, site_src):
    """None without --trust. Otherwise reads the three copies once each and returns (the site's notaries document, report) when
    their key sets are equal; raises TrustRefused when one is missing, malformed or different. The returned document is the one
    the caller checks anchor signers against, so the agreed keys and the checked keys are the same bytes."""
    if '--trust' not in argv:
        return None
    hub = argv[argv.index('--hub') + 1] if '--hub' in argv else HUB_NOTARIES
    dns_file = argv[argv.index('--dns-txt') + 1] if '--dns-txt' in argv else None
    found, problems, kept = {}, [], {'dnssec': None}

    def site():
        kept['doc'] = load(site_src)
        return site_keys(kept['doc'])

    def github():
        raw = _get(hub, limit=TRUST_LIMIT) if hub.startswith('https://') else _read_file(hub)
        return hub_keys(raw.decode('utf-8'))

    def dns():
        if dns_file is not None:
            return txt_keys([_txt_string(line) for line in _read_file(dns_file).decode('utf-8').splitlines() if line.strip()])
        records, kept['dnssec'] = doh_records(_get(DOH, accept='application/dns-json', limit=TRUST_LIMIT))
        return txt_keys(records)

    for name, read in (('site', site), ('github', github), ('dns', dns)):
        try:
            found[name] = read()
        except (LookupError, OSError, http.client.HTTPException) as e:
            problems.append('%s copy missing or unreachable (%s)' % (name, str(e) or type(e).__name__))
        except (ValueError, TypeError) as e:
            problems.append('%s copy malformed (%s)' % (name, str(e) or type(e).__name__))
    if not problems and not found['site'] == found['github'] == found['dns']:
        union = found['site'] | found['github'] | found['dns']
        for name in TRUST_SOURCES:
            if union - found[name]:
                problems.append('%s copy lacks %s' % (name, ', '.join(sorted(union - found[name]))))
    report = {'trust_ok': not problems, 'problems': problems,
              'sources': {'site': site_src, 'github': hub, 'dns': dns_file if dns_file is not None else DOH},
              'keys': {name: sorted(keys) for name, keys in found.items()}, 'dns_dnssec_validated': kept['dnssec']}
    if problems:
        raise TrustRefused(report)
    report['proves'] = ('The notary keys are the same in the log\'s notaries.json, NOTARIES.md in the public repository and the DNS TXT '
                        'record ' + DNS_NAME + ', as read in this run; any anchor signer checked in this run was checked against these keys.')
    report['does_not_prove'] = ['who controls the three copies: one party able to change all three can change all three',
                                'that the DNS answer was not altered unless dns_dnssec_validated is true, and then only as far as '
                                'you trust the resolver that reported it']
    return kept['doc'], report


# ---------------------------------------------------------------- OpenTimestamps library, restated from exit_ots_verify.py

MAGIC = b'\x00OpenTimestamps\x00\x00Proof\x00\xbf\x89\xe2\xe8\x84\xe8\x92\x94'
MAJOR_VERSION = 1
TAG_BITCOIN = bytes.fromhex('0588960d73d71901')
TAG_PENDING = bytes.fromhex('83dfe30d2ef90c8e')
PENDING_URI_ALLOW_LIST = ('https://alice.btc.calendar.opentimestamps.org', 'https://bob.btc.calendar.opentimestamps.org',
                          'https://finney.calendar.eternitywall.com', 'https://btc.calendar.catallaxy.com')
URI_CHARS = frozenset(b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._/:')
OP_APPEND, OP_PREPEND, OP_SHA256, OP_RIPEMD160 = 0xf0, 0xf1, 0x08, 0x03
OP_SHA1, OP_KECCAK256, OP_REVERSE, OP_HEXLIFY = 0x02, 0x67, 0xf2, 0xf3
BINARY_OPS = (OP_APPEND, OP_PREPEND)
UNARY_OPS = (OP_SHA256, OP_RIPEMD160, OP_SHA1, OP_KECCAK256, OP_REVERSE, OP_HEXLIFY)
STRICT_OPS = (OP_APPEND, OP_PREPEND, OP_SHA256, OP_RIPEMD160)
OP_NAMES = {OP_APPEND: 'append', OP_PREPEND: 'prepend', OP_SHA256: 'sha256', OP_RIPEMD160: 'ripemd160', OP_SHA1: 'sha1',
            OP_KECCAK256: 'keccak256', OP_REVERSE: 'reverse', OP_HEXLIFY: 'hexlify'}
MAX_FILE = 65536
MAX_DEPTH = 256
MAX_MSG = 4096
MAX_PAYLOAD = 8192
MAX_URI = 1000
MAX_HEIGHT = 2 ** 32 - 1
MAX_VARUINT_BYTES = 9
MAX_HASH_WORK = 1 << 18         # bytes hashed by the ops of one parse (a crafted proof cannot cost minutes of pure-Python RIPEMD)
USER_AGENT = 'Mozilla/5.0 (compatible)'     # generic: names nobody to the explorers, nodes or calendars
# Difficulty floor (DESIGN-OTS 7.1): the target of Bitcoin block 900000 (nBits 0x17023774, block hash
# 000000000000000000010538edbfd2d5b809a33dd83f284aeea41c6d0d96968a, read from two explorers on 18 Nov 2026). A header whose own
# target is easier than this is refused (NOT_CHECKED, never VERIFIED). Real difficulty fell below it on 27 Dec 2026 at height
# 981792 (F-227). The floor was not lowered: from that height on the header chain below takes its place.
FLOOR_BITS = 0x17023774
EXPLORERS = ('https://blockstream.info/api', 'https://mempool.space/api')
NET_TIMEOUT = 20
NET_LIMIT = 1 << 20
OTS_MEMO = re.compile(r'EXIT-ROOT-v1 ([0-9]+) ([0-9a-f]{64}) ([0-9]{4}-[0-9]{2}-[0-9]{2}) ([0-9]+)')
OTS_PROVES = ('The statement (the anchor memo) existed no later than Bitcoin block {height} (header time {time}). This is a second '
          'time bound only; OpenTimestamps needs no key, so it does not show who made the statement.')
OTS_NOT_PROVEN = ['who made the statement (OpenTimestamps is not an authority check)',
              'that the statement is true, or that the Solana anchor it names exists: check that with exit_log_verify.py',
              'that the header source reported the best chain (explorers mode: two public explorers, agreeing; headers mode: '
              'whatever chain your file came from)']


class OtsError(ValueError):
    """A proof, header or input that does not pass a check. Never caught silently."""


class NetDeadline(OtsError):
    """No complete reply within the wall-clock limit of one network call."""


class TooYoung(OtsError):
    """The block has too few confirmations yet: wait, nothing is wrong."""


class TooLarge(OtsError):
    """A reply over its byte limit."""


# ---------------------------------------------------------------- hashing

def sha256(b):
    return hashlib.sha256(b).digest()


def sha256d(b):
    return sha256(sha256(b))


def _ripemd160_py(msg):
    """RIPEMD-160 (Dobbertin, Bosselaers, Preneel 1996), for hosts whose OpenSSL has no ripemd160."""
    def rol(x, n):
        return ((x << n) | (x >> (32 - n))) & 0xffffffff
    fs = (lambda x, y, z: x ^ y ^ z, lambda x, y, z: (x & y) | (~x & z), lambda x, y, z: (x | ~y) ^ z,
          lambda x, y, z: (x & z) | (y & ~z), lambda x, y, z: x ^ (y | ~z))
    kl = (0x00000000, 0x5a827999, 0x6ed9eba1, 0x8f1bbcdc, 0xa953fd4e)
    kr = (0x50a28be6, 0x5c4dd124, 0x6d703ef3, 0x7a6d76e9, 0x00000000)
    rl = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 7, 4, 13, 1, 10, 6, 15, 3, 12, 0, 9, 5, 2, 14, 11, 8,
          3, 10, 14, 4, 9, 15, 8, 1, 2, 7, 0, 6, 13, 11, 5, 12, 1, 9, 11, 10, 0, 8, 12, 4, 13, 3, 7, 15, 14, 5, 6, 2,
          4, 0, 5, 9, 7, 12, 2, 10, 14, 1, 3, 8, 11, 6, 15, 13)
    rr = (5, 14, 7, 0, 9, 2, 11, 4, 13, 6, 15, 8, 1, 10, 3, 12, 6, 11, 3, 7, 0, 13, 5, 10, 14, 15, 8, 12, 4, 9, 1, 2,
          15, 5, 1, 3, 7, 14, 6, 9, 11, 8, 12, 2, 10, 0, 4, 13, 8, 6, 4, 1, 3, 11, 15, 0, 5, 12, 2, 13, 9, 7, 10, 14,
          12, 15, 10, 4, 1, 5, 8, 7, 6, 2, 13, 14, 0, 3, 9, 11)
    sl = (11, 14, 15, 12, 5, 8, 7, 9, 11, 13, 14, 15, 6, 7, 9, 8, 7, 6, 8, 13, 11, 9, 7, 15, 7, 12, 15, 9, 11, 7, 13, 12,
          11, 13, 6, 7, 14, 9, 13, 15, 14, 8, 13, 6, 5, 12, 7, 5, 11, 12, 14, 15, 14, 15, 9, 8, 9, 14, 5, 6, 8, 6, 5, 12,
          9, 15, 5, 11, 6, 8, 13, 12, 5, 12, 13, 14, 11, 8, 5, 6)
    sr = (8, 9, 9, 11, 13, 15, 15, 5, 7, 7, 8, 11, 14, 14, 12, 6, 9, 13, 15, 7, 12, 8, 9, 11, 7, 7, 12, 7, 6, 15, 13, 11,
          9, 7, 15, 11, 8, 6, 6, 14, 12, 13, 5, 14, 13, 13, 7, 5, 15, 5, 8, 11, 14, 14, 6, 14, 6, 9, 12, 9, 12, 5, 15, 8,
          8, 5, 12, 9, 12, 5, 14, 6, 8, 13, 6, 5, 15, 13, 11, 11)
    h = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0]
    data = bytes(msg) + b'\x80' + b'\x00' * ((55 - len(msg)) % 64) + struct.pack('<Q', (8 * len(msg)) & 0xffffffffffffffff)
    for off in range(0, len(data), 64):
        x = struct.unpack('<16I', data[off:off + 64])
        al, bl, cl, dl, el = h
        ar, br, cr, dr, er = h
        for j in range(80):
            r = j // 16
            t = (rol((al + (fs[r](bl, cl, dl) & 0xffffffff) + x[rl[j]] + kl[r]) & 0xffffffff, sl[j]) + el) & 0xffffffff
            al, el, dl, cl, bl = el, dl, rol(cl, 10), bl, t
            t = (rol((ar + (fs[4 - r](br, cr, dr) & 0xffffffff) + x[rr[j]] + kr[r]) & 0xffffffff, sr[j]) + er) & 0xffffffff
            ar, er, dr, cr, br = er, dr, rol(cr, 10), br, t
        t = (h[1] + cl + dr) & 0xffffffff
        h[1] = (h[2] + dl + er) & 0xffffffff
        h[2] = (h[3] + el + ar) & 0xffffffff
        h[3] = (h[4] + al + br) & 0xffffffff
        h[4] = (h[0] + bl + cr) & 0xffffffff
        h[0] = t
    return struct.pack('<5I', *h)


def ripemd160(msg):
    try:
        return hashlib.new('ripemd160', msg).digest()
    except (ValueError, TypeError):
        return _ripemd160_py(msg)


# ---------------------------------------------------------------- format

class Node:
    """One message of the proof tree: its attestations and its operations (op key -> child Node)."""
    __slots__ = ('msg', 'atts', 'ops')

    def __init__(self, msg):
        self.msg = msg
        self.atts = []          # (tag, value): ('bitcoin', height) | ('pending', uri) | ('unknown', (tag8, payload))
        self.ops = {}           # (op byte, arg bytes) -> Node


def att_key(att):
    """The reference client's order (notary.py __lt__): by tag bytes, then height / URI / payload within one tag."""
    kind, value = att
    if kind == 'bitcoin':
        return (TAG_BITCOIN, value)
    if kind == 'pending':
        return (TAG_PENDING, value)
    return (value[0], value[1])


def apply_op(op, msg, strict=True, work=None):
    tag, arg = op
    if msg is None:
        return None
    if len(msg) > MAX_MSG:
        raise OtsError('message too long for an op')
    if work is not None and tag in (OP_SHA256, OP_RIPEMD160, OP_SHA1, OP_KECCAK256):
        work[0] -= len(msg)
        if work[0] < 0:
            raise OtsError('hash work over %d bytes in one proof' % MAX_HASH_WORK)
    if tag == OP_APPEND:
        r = msg + arg
    elif tag == OP_PREPEND:
        r = arg + msg
    elif tag == OP_SHA256:
        r = sha256(msg)
    elif tag == OP_RIPEMD160:
        r = ripemd160(msg)
    elif strict:
        raise OtsError('op %s refused' % OP_NAMES.get(tag, hex(tag)))
    elif tag == OP_SHA1:
        r = hashlib.sha1(msg).digest()
    elif tag == OP_REVERSE:
        if not msg:
            raise OtsError('reverse of an empty message')
        r = msg[::-1]
    elif tag == OP_HEXLIFY:
        if not msg or len(msg) > MAX_MSG // 2:
            raise OtsError('hexlify message length')
        r = msg.hex().encode()
    else:
        return None             # keccak256 (lenient structure-only parse): no stdlib implementation, result unknown
    if not r or len(r) > MAX_MSG:
        raise OtsError('op result length')
    return r


class _Reader:
    def __init__(self, data):
        self.data, self.pos = data, 0

    def take(self, n):
        if n < 0 or self.pos + n > len(self.data):
            raise OtsError('truncated')
        b = self.data[self.pos:self.pos + n]
        self.pos += n
        return b

    def byte(self):
        return self.take(1)[0]

    def varuint(self):
        value, shift = 0, 0
        for _ in range(MAX_VARUINT_BYTES):
            b = self.byte()
            value |= (b & 0x7f) << shift
            if not b & 0x80:
                return value
            shift += 7
        raise OtsError('varuint too long')

    def varbytes(self, max_len, min_len=0):
        n = self.varuint()
        if n > max_len or n < min_len:
            raise OtsError('varbytes length out of range')
        return self.take(n)

    def eof(self):
        if self.pos != len(self.data):
            raise OtsError('trailing bytes')


def _parse_att(r, strict, allow_list):
    tag = r.take(8)
    payload = r.varbytes(MAX_PAYLOAD)
    p = _Reader(payload)
    if tag == TAG_PENDING:
        uri = p.varbytes(MAX_URI)
        if any(c not in URI_CHARS for c in uri):
            raise OtsError('pending URI has a character outside the reference set')
        p.eof()
        uri = uri.decode('ascii')
        if strict and uri not in allow_list:
            raise OtsError('pending URI not on the allow-list: %s' % uri)
        return ('pending', uri)
    if tag == TAG_BITCOIN:
        height = p.varuint()
        if height > MAX_HEIGHT:
            raise OtsError('block height too large')
        p.eof()
        return ('bitcoin', height)
    if strict:
        raise OtsError('unknown attestation tag %s' % tag.hex())
    return ('unknown', (tag, payload))


def parse_timestamp(r, msg, strict=True, allow_list=PENDING_URI_ALLOW_LIST, depth=0, work=None):
    """The reference deserializer (python-opentimestamps 0.5.0 core/timestamp.py Timestamp.deserialize), restated.
    work: [bytes left to hash] shared by the whole parse (MAX_HASH_WORK when not given)."""
    if depth >= MAX_DEPTH:
        raise OtsError('depth over %d' % MAX_DEPTH)
    if work is None:
        work = [MAX_HASH_WORK]
    node = Node(msg)

    def item(tag):
        if tag == 0x00:
            att = _parse_att(r, strict, allow_list)
            if att in node.atts:
                raise OtsError('repeated attestation')
            node.atts.append(att)
            return
        if tag in BINARY_OPS:
            op = (tag, r.varbytes(MAX_MSG, min_len=1))
        elif tag in UNARY_OPS:
            op = (tag, b'')
        else:
            raise OtsError('unknown op tag 0x%02x' % tag)
        if strict and tag not in STRICT_OPS:
            raise OtsError('op %s refused' % OP_NAMES[tag])
        if op in node.ops:
            raise OtsError('repeated op')
        node.ops[op] = parse_timestamp(r, apply_op(op, msg, strict, work), strict, allow_list, depth + 1, work)

    tag = r.byte()
    while tag == 0xff:
        item(r.byte())
        tag = r.byte()
    item(tag)
    return node


def _w_varuint(out, v):
    if v == 0:
        out.append(0)
        return
    while v:
        b = v & 0x7f
        v >>= 7
        out.append(b | 0x80 if v else b)


def _w_varbytes(out, b):
    _w_varuint(out, len(b))
    out += b


def _w_att(out, att):
    kind, value = att
    payload = bytearray()
    if kind == 'pending':
        _w_varbytes(payload, value.encode('ascii'))
        tag = TAG_PENDING
    elif kind == 'bitcoin':
        _w_varuint(payload, value)
        tag = TAG_BITCOIN
    else:
        tag, payload = value
    out += tag
    _w_varbytes(out, bytes(payload))


def _w_op(out, op):
    out.append(op[0])
    if op[0] in BINARY_OPS:
        _w_varbytes(out, op[1])


def serialize_timestamp(node, out=None):
    """The reference serializer (Timestamp.serialize): attestations sorted, then ops sorted, 0xff before every item but the last."""
    out = bytearray() if out is None else out
    if not node.atts and not node.ops:
        raise OtsError('empty timestamp')
    atts = sorted(node.atts, key=att_key)
    ops = sorted(node.ops.items(), key=lambda kv: kv[0])
    items = [('a', a) for a in atts] + [('o', o) for o in ops]
    for i, (kind, value) in enumerate(items):
        last = i == len(items) - 1
        if not last:
            out.append(0xff)
        if kind == 'a':
            out.append(0x00)
            _w_att(out, value)
        else:
            _w_op(out, value[0])
            serialize_timestamp(value[1], out)
    return out


def parse_file(data, strict=True, allow_list=PENDING_URI_ALLOW_LIST):
    """Returns (file digest, root Node). Strict mode also requires canonical bytes."""
    if not isinstance(data, (bytes, bytearray)) or len(data) > MAX_FILE:
        raise OtsError('proof file over %d bytes' % MAX_FILE)
    data = bytes(data)
    r = _Reader(data)
    if r.take(len(MAGIC)) != MAGIC:
        raise OtsError('not an OpenTimestamps proof (magic)')
    if r.byte() != MAJOR_VERSION:
        raise OtsError('unsupported major version')
    hash_op = r.byte()
    lengths = {OP_SHA256: 32, OP_SHA1: 20, OP_RIPEMD160: 20, OP_KECCAK256: 32}
    if hash_op not in lengths or (strict and hash_op != OP_SHA256):
        raise OtsError('file hash op refused')
    digest = r.take(lengths[hash_op])
    root = parse_timestamp(r, digest, strict, allow_list)
    r.eof()
    if strict and serialize_file(digest, root) != data:
        raise OtsError('non-canonical encoding (not the reference byte order)')
    return digest, root


def serialize_file(digest, root, hash_op=OP_SHA256):
    out = bytearray(MAGIC)
    out.append(MAJOR_VERSION)
    out.append(hash_op)
    out += digest
    serialize_timestamp(root, out)
    return bytes(out)


def merge(into, other):
    """Timestamp.merge of the reference library: union of attestations and ops, recursively. Same message required."""
    if into.msg != other.msg:
        raise OtsError('merge of timestamps for different messages')
    for a in other.atts:
        if a not in into.atts:
            into.atts.append(a)
    for op, child in other.ops.items():
        if op in into.ops:
            merge(into.ops[op], child)
        else:
            into.ops[op] = child


def leaves(node, path=()):
    """Yields (msg, attestation, path of ops) for every attestation in the tree."""
    for a in node.atts:
        yield node.msg, a, path
    for op, child in node.ops.items():
        yield from leaves(child, path + (op,))


def find_node(node, msg):
    """The first node whose message equals msg (depth first), or None."""
    if node.msg == msg:
        return node
    for child in node.ops.values():
        f = find_node(child, msg)
        if f is not None:
            return f
    return None


def tree_json(node):
    return {'msg': node.msg.hex() if node.msg is not None else None,
            'attestations': [{'bitcoin_height': v} if k == 'bitcoin' else {'pending': v} if k == 'pending' else
                             {'unknown_tag': v[0].hex()} for k, v in sorted(node.atts, key=att_key)],
            'ops': [dict({'op': OP_NAMES.get(op[0], hex(op[0]))}, **({'arg': op[1].hex()} if op[1] else {}),
                         then=tree_json(child)) for op, child in sorted(node.ops.items(), key=lambda kv: kv[0])]}


# ---------------------------------------------------------------- Bitcoin headers

def bits_to_target(bits):
    exp, mant = bits >> 24, bits & 0x007fffff
    if bits & 0x00800000 or mant == 0:
        raise OtsError('header nBits negative or zero')
    target = mant >> (8 * (3 - exp)) if exp <= 3 else mant << (8 * (exp - 3))
    if target <= 0 or target >= 1 << 256:
        raise OtsError('header nBits out of range')
    return target


FLOOR_TARGET = bits_to_target(FLOOR_BITS)


def check_header(header, block_hash_hex=None, floor_target=FLOOR_TARGET):
    """Checks an 80-byte header on its own. Returns (block hash hex, merkle root bytes, header time). Raises OtsError."""
    if not isinstance(header, (bytes, bytearray)) or len(header) != 80:
        raise OtsError('header is not 80 bytes')
    h = sha256d(bytes(header))
    hx = h[::-1].hex()
    if block_hash_hex is not None and hx != block_hash_hex:
        raise OtsError('sha256d(header) differs from the reported block hash')
    target = bits_to_target(int.from_bytes(header[72:76], 'little'))
    if int.from_bytes(h, 'little') > target:
        raise OtsError('header hash does not meet its own target')
    if floor_target is not None and target > floor_target:
        raise OtsError('header below difficulty floor')
    return hx, bytes(header[36:68]), int.from_bytes(header[68:72], 'little')


# ---------------------------------------------------------------- the header chain from a pinned block (F-227)
#
# From height PIN_HEIGHT on no fixed difficulty floor applies. A header counts there only when it stands in a chain that starts at
# the pinned block, in which every header names the hash of the one before, meets its own target, and carries the nBits that
# Bitcoin's own retarget rule gives. Two sources must name the same block hash at the end of the chain, six blocks below the
# lower of their tips. What this shows: work and the retarget rule from the pin on, and that two public sources name this chain.
# What it does not show: that the transactions in the blocks are valid, or that no heavier chain exists that both sources hide.
# Below PIN_HEIGHT the fixed floor stays as it was.
PIN_HEIGHT = 981792             # first block of a retarget period, 27 Dec 2026, read from two explorers on 31 Dec 2026
PIN_HASH = '00000000000000000001ccca3c473aaeff098227ccc95e14941237cd37284894'
PERIOD, PERIOD_SECONDS = 2016, 14 * 24 * 3600
LIMIT_TARGET = bits_to_target(0x1d00ffff)                   # Bitcoin's proof-of-work limit
CHAIN_DEPTH = 6                 # the chain ends this many blocks below the lower tip
CHAIN_BACK = 144                # confirmed end gap: the lower tip less six may stand this far below the stored end (a slow source);
                                # as a raw gap between the tip and the stored end that is 138 blocks. Further is a rollback
CHAIN_STEP = 1008               # headers added in one call of extend_chain at most
CHAIN_LIVE = 4032               # headers the command line reads from the explorers by itself at most (about 400 questions)
CHAIN_MAX = 80 * 2016 * 26 * 8  # bytes of a chain file (about eight years)


class ChainRefused(OtsError):
    """A header, a file or a source contradicts the chain: nothing is verified and nothing is replaced."""


class ChainUnavailable(Exception):
    """The chain does not reach the height, or no source answered. Not a refusal and never a verified result."""


def target_to_bits(target):
    """The compact form Bitcoin stores (arith_uint256::GetCompact for a positive value)."""
    size = (target.bit_length() + 7) // 8
    word = target << 8 * (3 - size) if size <= 3 else target >> 8 * (size - 3)
    if word & 0x800000:
        word, size = word >> 8, size + 1
    return size << 24 | word


def next_bits(bits, first_time, last_time):
    """nBits of the period after one that has nBits `bits` and whose first and last headers have these times."""
    span = min(max(last_time - first_time, PERIOD_SECONDS // 4), PERIOD_SECONDS * 4)
    return target_to_bits(min(bits_to_target(bits) * span // PERIOD_SECONDS, LIMIT_TARGET))


def _u32(header, at):
    return int.from_bytes(header[at:at + 4], 'little')


class HeaderChain:
    """80-byte headers from the pinned block on, each checked when it is added. bytes(data) is the stored form."""

    def __init__(self, data=b''):
        if len(data) % 80 or len(data) > CHAIN_MAX:
            raise ChainRefused('chain file is not a list of 80-byte headers')
        self.data, self.last_hash = bytearray(), None
        for i in range(0, len(data), 80):
            self.add(bytes(data[i:i + 80]))

    @property
    def height(self):
        return PIN_HEIGHT + len(self.data) // 80 - 1        # PIN_HEIGHT - 1 while empty

    def at(self, height):
        if type(height) is not int or not PIN_HEIGHT <= height <= self.height:
            raise ChainUnavailable('header chain ends at %d' % self.height)
        i = (height - PIN_HEIGHT) * 80
        return bytes(self.data[i:i + 80])

    def hash_at(self, height):
        return sha256d(self.at(height))[::-1].hex()

    def add(self, header):
        height = self.height + 1
        hx, _, when = check_header(header, None, None)
        if height == PIN_HEIGHT:
            if hx != PIN_HASH:
                raise ChainRefused('chain does not start at the pinned block')
        else:
            before = self.at(height - 1)
            if header[4:36][::-1].hex() != self.last_hash:
                raise ChainRefused('header %d does not follow the one before' % height)
            want = _u32(before, 72)
            if height % PERIOD == 0:
                want = next_bits(want, _u32(self.at(height - PERIOD), 68), _u32(before, 68))
            if _u32(header, 72) != want:
                raise ChainRefused('header %d has another difficulty than the retarget rule gives' % height)
            past = sorted(_u32(self.at(h), 68) for h in range(max(PIN_HEIGHT, height - 11), height))
            if len(past) == 11 and when <= past[5]:
                raise ChainRefused('header %d is not later than the median of the eleven before' % height)
        self.data += header
        self.last_hash = hx

    def copy(self):
        new = HeaderChain()
        new.data, new.last_hash = bytearray(self.data), self.last_hash
        return new


def extend_chain(chain, source):
    """Returns a longer checked chain, or the same object when there is nothing to add. The given chain is never changed. Both
    sources must name the same hash at the stored end and at the new end; a difference is ChainRefused, no usable answer is
    ChainUnavailable. The headers between come from one source: the links to the agreed end hash bind them. When the lower tip
    stands a little below the stored end, the agreement is asked at the highest confirmed block both can name. The gap is measured
    from the confirmed end, the lower tip less CHAIN_DEPTH; a gap over CHAIN_BACK is a rollback and is refused."""
    try:
        end = min(source.tip() - CHAIN_DEPTH, chain.height + CHAIN_STEP)
        if chain.last_hash is not None:
            if end < chain.height - CHAIN_BACK:
                raise ChainRefused('confirmed end %d stands more than %d blocks below the stored chain %d' % (end, CHAIN_BACK, chain.height))
            both = min(end, chain.height)
            if both < PIN_HEIGHT:
                raise ChainUnavailable('a source stands below the pinned block')
            if source.agreed_hash(both) != chain.hash_at(both):
                raise ChainRefused('the sources name another block at height %d than the stored chain' % both)
        if end <= chain.height:
            return chain
        want, new = source.agreed_hash(end), chain.copy()
        while new.height < end:
            for header in source.batch(new.height + 1, end):
                new.add(header)
        if new.last_hash != want:
            raise ChainRefused('the headers do not lead to the agreed block at height %d' % end)
        return new
    except ChainRefused:
        raise
    except (ValueError, OSError) as e:                      # OtsError is a ValueError, urllib.error.URLError an OSError
        raise ChainUnavailable('%s while the header chain was read' % ' '.join([type(e).__name__, *map(str, [getattr(e, 'code', None)] if type(getattr(e, 'code', None)) is int else [])]))


def chain_to(source, heights):
    """For a reader with the two explorers: makes source.chain reach the highest of these heights, from a given chain or from the
    pinned block. A stored chain is held against both explorers first, also when it is long enough."""
    high = max(heights, default=0)
    if high < PIN_HEIGHT:
        return
    chain = source.chain or HeaderChain()
    if high - chain.height > CHAIN_LIVE:
        raise ChainUnavailable('block %d lies %d headers past the chain given; a newer chain file is needed' % (high, high - chain.height))
    while True:
        longer = extend_chain(chain, source)
        done, chain = longer is chain or longer.height >= high, longer
        if done:
            break
    source.chain = chain


class HeaderFile:
    """--headers FILE: '<height> <hex>' per line. No tip is known, so confirmations are not checked."""
    name = 'headers file'
    chain = None

    def __init__(self, text):
        self.headers = {}
        for n, line in enumerate(text.splitlines(), 1):
            if not line.strip() or line.startswith('#'):
                continue
            parts = line.split()
            if len(parts) != 2 or not parts[0].isdigit() or not re.fullmatch(r'[0-9a-f]{160}', parts[1]):
                raise OtsError('headers file line %d malformed' % n)
            if int(parts[0]) in self.headers:
                raise OtsError('headers file repeats height %s' % parts[0])
            self.headers[int(parts[0])] = bytes.fromhex(parts[1])

    def header(self, height):
        if height not in self.headers:
            raise OtsError('no header for height %d in the headers file' % height)
        return None, self.headers[height]

    def tip(self):
        return None


def bounded_call(fn, seconds):
    """Runs fn() in a daemon thread and waits at most `seconds` (+1 s for its own deadline to fire first). A call still running
    then is abandoned (the daemon thread ends with its socket timeout and never holds the process) and NetDeadline is raised."""
    box = {}

    def target():
        try:
            box['value'] = fn()
        except BaseException as e:                          # handed to the caller below
            box['error'] = e
    t = threading.Thread(target=target, daemon=True)
    t.start()
    t.join(max(0.0, seconds) + 1.0)
    if t.is_alive():
        raise NetDeadline('no complete reply within %.1f s' % seconds)
    if 'error' in box:
        raise box['error']
    return box['value']


def _sock_timeout(resp, seconds):
    """Sets the socket timeout of a urllib response to the time left (best effort; fakes have no socket)."""
    try:
        resp.fp.raw._sock.settimeout(max(0.05, seconds))
    except AttributeError:
        pass


def read_body(resp, limit, end, clock=time.monotonic):
    """Reads the body until EOF with a wall-clock deadline `end` (clock value): read1 returns what has arrived, so a server that
    drips one byte at a time is cut at `end`, not at 4096 bytes or EOF. Over `limit` bytes raises TooLarge."""
    read = getattr(resp, 'read1', None) or resp.read
    body = b''
    while True:
        left = end - clock()
        if left <= 0:
            raise NetDeadline('reply not complete before the deadline')
        _sock_timeout(resp, left)
        try:
            chunk = read(4096)
        except socket.timeout:                              # the socket timeout was the time left: the deadline has passed
            raise NetDeadline('reply not complete before the deadline')
        if not chunk:
            break
        body += chunk
        if len(body) > limit:
            raise TooLarge('reply over %d bytes' % limit)
    return body


def _ots_get(url, opener, timeout=NET_TIMEOUT, data=None, headers=None, limit=NET_LIMIT):
    req = urllib.request.Request(url, data=data, headers=dict({'User-Agent': USER_AGENT}, **(headers or {})))
    end = time.monotonic() + timeout

    def work():
        with opener.open(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise OtsError('HTTP %d from %s' % (resp.status, url))
            return read_body(resp, limit, end)
    return bounded_call(work, timeout)


def _timeout_of(t):
    """None -> NET_TIMEOUT; a number; or a function giving the seconds left for this call (the job's run budget)."""
    if t is None:
        return NET_TIMEOUT
    return t() if callable(t) else t


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def default_opener():
    return urllib.request.build_opener(_NoRedirect)


def rpc_opener():
    """--rpc: no proxy from any environment (C5), so the Basic header goes only to the node named in the URL; no redirects."""
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect)


class Explorers:
    """--explorers: both Esplora APIs must give the same block hash and header bytes; the tip is the lower of the two.
    Headers by height and the tip are read once per instance (one instance per job run or CLI call)."""
    name = 'two public explorers, agreeing (not independent)'

    def __init__(self, opener=None, bases=EXPLORERS, timeout=None):
        self.opener = opener or default_opener()
        self.bases = bases
        self.timeout = timeout
        self._headers, self._tip = {}, None
        self.chain = None                                   # a HeaderChain, set by the caller

    def _text(self, url):
        return _ots_get(url, self.opener, timeout=_timeout_of(self.timeout)).decode('ascii').strip()

    def header(self, height):
        if height in self._headers:
            return self._headers[height]
        seen = []
        for base in self.bases:
            h = self._text('%s/block-height/%d' % (base, height))
            if not re.fullmatch(r'[0-9a-f]{64}', h):
                raise OtsError('explorer gave a malformed block hash')
            hx = self._text('%s/block/%s/header' % (base, h))
            if not re.fullmatch(r'[0-9a-f]{160}', hx):
                raise OtsError('explorer gave a malformed header')
            seen.append((h, hx))
        if len(set(seen)) != 1:
            raise OtsError('explorers disagree on block %d' % height)
        self._headers[height] = (seen[0][0], bytes.fromhex(seen[0][1]))
        return self._headers[height]

    def agreed_hash(self, height):
        """The block hash at this height, equal in both explorers. A difference raises ChainRefused."""
        seen = []
        for base in self.bases:
            h = self._text('%s/block-height/%d' % (base, height))
            if not re.fullmatch(r'[0-9a-f]{64}', h):
                raise OtsError('explorer gave a malformed block hash')
            seen.append(h)
        if len(set(seen)) != 1:
            raise ChainRefused('explorers disagree on block %d' % height)
        return seen[0]

    def batch(self, first, last):
        """Up to ten headers from `first` on, never past `last`, in order, built from the fields one explorer lists. The caller
        checks each one; the second explorer is asked only when the first gives no answer."""
        for n, base in enumerate(self.bases):
            try:
                rows = json.loads(_ots_get('%s/blocks/%d' % (base, min(last, first + 9)), self.opener, timeout=_timeout_of(self.timeout)))
                break
            except (OSError, ValueError):
                if n == len(self.bases) - 1:
                    raise
        try:
            by = {r['height']: r for r in rows}
            out = []
            while first + len(out) in by and first + len(out) <= last:
                r = by[first + len(out)]
                header = b''.join((r['version'].to_bytes(4, 'little', signed=r['version'] < 0), bytes.fromhex(r['previousblockhash'])[::-1],
                                   bytes.fromhex(r['merkle_root'])[::-1], r['timestamp'].to_bytes(4, 'little'),
                                   r['bits'].to_bytes(4, 'little'), r['nonce'].to_bytes(4, 'little')))
                if sha256d(header)[::-1].hex() != r['id']:
                    raise ChainRefused('listed fields of block %d do not give its hash' % r['height'])
                out.append(header)
        except (KeyError, TypeError, AttributeError, OverflowError, ValueError) as e:
            if isinstance(e, ChainRefused):
                raise
            raise OtsError('explorer gave a malformed block list')
        if not out:
            raise OtsError('explorer list does not hold block %d' % first)
        return out

    def tip(self):
        if self._tip is None:
            tips = []
            for base in self.bases:
                t = self._text(base + '/blocks/tip/height')
                if not t.isdigit():
                    raise OtsError('explorer gave a malformed tip height')
                tips.append(int(t))
            self._tip = min(tips)
        return self._tip


def _basic(userpass):
    return 'Basic ' + base64.b64encode(userpass.encode('utf-8')).decode('ascii')


class Rpc:
    """--rpc URL: the user's own Bitcoin Core node (JSON-RPC 1.0). Credentials come from the URL's user:password part or from the
    node's cookie file (text "user:password"); both are sent only as an HTTP Basic Authorization header, and the URL that is
    opened carries no credentials."""
    name = 'your own Bitcoin Core node'
    chain = None
    full_node = True                                        # the node has checked every rule itself, the retarget rule too

    def __init__(self, url, opener=None, cookie=None, timeout=None):
        if not re.match(r'https?://', url):
            raise OtsError('--rpc needs an http(s) URL')
        try:
            parts = urllib.parse.urlsplit(url)
            port = parts.port
        except ValueError:
            raise OtsError('--rpc URL malformed')
        self.auth = None
        if parts.username is not None or parts.password is not None:
            if cookie is not None:
                raise OtsError('--rpc URL with credentials and --rpc-cookie: give one of them')
            self.auth = _basic('%s:%s' % (urllib.parse.unquote(parts.username or ''), urllib.parse.unquote(parts.password or '')))
            host = parts.hostname or ''
            netloc = ('[%s]' % host if ':' in host else host) + (':%d' % port if port is not None else '')
            url = urllib.parse.urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
        elif cookie is not None:
            text = cookie.strip()
            if ':' not in text or '\n' in text:
                raise OtsError('rpc cookie file malformed (needs one line user:password)')
            self.auth = _basic(text)
        self.url, self.opener, self.timeout = url, opener or rpc_opener(), timeout
        self.n = 0
        self._tip = None

    def call(self, method, *params):
        self.n += 1
        body = json.dumps({'jsonrpc': '1.0', 'id': self.n, 'method': method, 'params': list(params)}).encode()
        headers = {'Content-Type': 'application/json'}
        if self.auth:
            headers['Authorization'] = self.auth
        reply = json.loads(_ots_get(self.url, self.opener, timeout=_timeout_of(self.timeout), data=body, headers=headers))
        if not isinstance(reply, dict) or reply.get('error') is not None or 'result' not in reply:
            raise OtsError('node refused %s' % method)
        return reply['result']

    def header(self, height):
        h = self.call('getblockhash', height)
        hx = self.call('getblockheader', h, False)
        if not isinstance(h, str) or not re.fullmatch(r'[0-9a-f]{64}', h) or not isinstance(hx, str) or \
                not re.fullmatch(r'[0-9a-f]{160}', hx):
            raise OtsError('node gave a malformed hash or header')
        if height >= PIN_HEIGHT:
            seen = self.call('getblockheader', h, True)
            if not isinstance(seen, dict) or type(seen.get('confirmations')) is not int or seen['confirmations'] < 1 or seen.get('height') != height:
                raise OtsError('node does not call block %d part of its best chain' % height)
        return h, bytes.fromhex(hx)

    def tip(self):
        if self._tip is None:
            t = self.call('getblockcount')
            if type(t) is not int:
                raise OtsError('node gave a malformed block count')
            self._tip = t
        return self._tip


def check_bitcoin(msg, height, source, floor_target=FLOOR_TARGET, min_confirmations=None):
    """One Bitcoin attestation: msg must be the merkle root of the header at height. Returns a dict; raises OtsError."""
    if msg is None or len(msg) != 32:
        raise OtsError('Bitcoin attestation on a message that is not 32 bytes')
    chained = height >= PIN_HEIGHT and floor_target is not None
    if chained and not getattr(source, 'full_node', False):
        if getattr(source, 'chain', None) is None:
            raise ChainUnavailable('no header chain for block %d (from height %d on it is needed)' % (height, PIN_HEIGHT))
        known = source.chain.at(height)
        block_hash, header = source.header(height)
        if header != known:
            raise ChainRefused('block %d is not the one in the checked header chain' % height)
    else:
        block_hash, header = source.header(height)
    hx, root, t = check_header(header, block_hash, None if chained else floor_target)
    if root != msg:
        raise OtsError('proof value differs from the merkle root of block %d' % height)
    out = {'height': height, 'block_hash': hx, 'time': datetime.fromtimestamp(t, timezone.utc).isoformat().replace('+00:00', 'Z')}
    tip = source.tip()
    if tip is not None:
        out['confirmations'] = tip - height + 1
        if min_confirmations is not None and tip - height < min_confirmations:
            raise TooYoung('only %d confirmations, needs %d' % (tip - height + 1, min_confirmations + 1))
    return out


# ---------------------------------------------------------------- the checks

def check(statement, ots, allow_list=PENDING_URI_ALLOW_LIST):
    """Offline part. Returns (report, root). Raises OtsError on any failure."""
    if not isinstance(statement, (bytes, bytearray)):
        raise OtsError('statement missing')
    digest, root = parse_file(ots, True, allow_list)
    if digest != sha256(bytes(statement)):
        raise OtsError('statement digest differs from the proof file digest')
    pend, btc = [], []
    for msg, (kind, value), path in leaves(root):
        if kind == 'pending':
            pend.append(value)
        elif kind == 'bitcoin':
            if msg is None or len(msg) != 32:
                raise OtsError('Bitcoin attestation on a message that is not 32 bytes')
            btc.append(value)
        else:
            raise OtsError('unknown attestation')
    return ({'statement_sha256': digest.hex(), 'ots_sha256': hashlib.sha256(bytes(ots)).hexdigest(),
             'status': 'complete' if btc else 'pending', 'pending_uris': sorted(set(pend)), 'bitcoin_heights': sorted(set(btc))},
            root)


def verify(statement, ots, source, floor_target=FLOOR_TARGET, allow_list=PENDING_URI_ALLOW_LIST, min_confirmations=None):
    report, root = check(statement, ots, allow_list)
    if report['status'] != 'complete':
        raise OtsError('pending: no Bitcoin attestation yet')
    done = []
    for msg, (kind, value), path in leaves(root):
        if kind == 'bitcoin':
            done.append(check_bitcoin(msg, value, source, floor_target, min_confirmations))
    first = min(done, key=lambda d: d['height'])
    report.update(bitcoin=done, verified_by_bitcoin=True, header_source=source.name,
                  proves=OTS_PROVES.format(height=first['height'], time=first['time']), does_not_prove=OTS_NOT_PROVEN)
    return report


def check_against_log(statement, anchors_doc, roots_doc):
    """--log: the statement must be exactly one anchor's memo; roots.json must list its size and root."""
    try:
        text = bytes(statement).decode('ascii')
    except UnicodeDecodeError:
        raise OtsError('statement is not ASCII')
    m = OTS_MEMO.fullmatch(text)
    if not m:
        raise OtsError('statement is not an EXIT-ROOT-v1 memo')
    hits = [a for a in anchors_doc.get('anchors', []) if isinstance(a, dict) and a.get('memo') == text]
    if len(hits) != 1:
        raise OtsError('statement is the memo of %d anchors in anchors.json (needs exactly 1)' % len(hits))
    a = hits[0]
    if a.get('size') != int(m.group(1)) or a.get('root') != m.group(2):
        raise OtsError('anchor size/root differ from its memo')
    if not any(isinstance(r, dict) and r.get('size') == a['size'] and r.get('root') == a['root'] for r in roots_doc.get('roots', [])):
        raise OtsError('roots.json does not list the anchored size and root')
    return {'anchor_signature': a.get('signature'), 'size': a['size'], 'root': a['root'], 'anchor_block_time_utc': a.get('block_time_utc')}


# ---------------------------------------------------------------- ots: the OpenTimestamps proofs of the anchor memos (SPEC 4a)
# The block above restates exit_ots_verify.py (reference 53239204, `MAGIC = ` up to `def _read(`) with four names renamed so that
# they do not collide with this file: MEMO, PROVES, NOT_PROVEN and _get get the prefix OTS_ / _ots_. Nothing else differs.

OTS_FORMAT = 'exit.evidence-log-ots/1'
OTS_NAME = re.compile(r'ots/([0-9]+)-([1-9A-HJ-NP-Za-km-z]{64,90})\.txt')
OTS_DOES_NOT_PROVE = ['who made a memo (OpenTimestamps needs no key)',
                      'that a memo\'s Solana transaction exists: check that with the log or proof command',
                      'anything about an anchor that has no proof yet (proofs are sent oldest anchor first)']


def _ots_read(base, name, limit):
    if base.startswith('https://'):
        return _get(base + name, limit=limit)
    with open(base + name, 'rb') as fh:
        body = fh.read(limit + 1)
    if len(body) > limit:
        raise ValueError('file larger than %d bytes' % limit)
    return body


def _ots_chain(base, doc):
    """The published header chain (SPEC 4a), or None when ots.json names none. Its own rules are checked while it is read."""
    named = doc.get('header_chain')
    if named is None:
        return None
    if not isinstance(named, dict) or named.get('file') != 'ots-headers.bin':
        raise OtsError('ots.json header_chain malformed')
    data = _ots_read(base, 'ots-headers.bin', CHAIN_MAX)
    chain = HeaderChain(data)
    if hashlib.sha256(data).hexdigest() != named.get('sha256') or (chain.height, chain.last_hash) != (named.get('to'), named.get('last')):
        raise OtsError('header chain differs from what ots.json lists')
    return chain


def _bitcoin_source(spec, cookie_file):
    if spec is None:
        if cookie_file is not None:
            raise OtsError('--bitcoin-cookie needs --bitcoin with a node URL')
        return None
    if spec == 'explorers':
        if cookie_file is not None:
            raise OtsError('--bitcoin-cookie needs --bitcoin with a node URL')
        return Explorers()
    if re.match(r'https?://', spec):
        cookie = None
        if cookie_file is not None:
            with open(cookie_file, encoding='utf-8') as fh:
                cookie = fh.read(4097)
        return Rpc(spec, cookie=cookie)
    if cookie_file is not None:
        raise OtsError('--bitcoin-cookie needs --bitcoin with a node URL')
    with open(spec, 'rb') as fh:
        return HeaderFile(fh.read((1 << 24) + 1).decode('ascii'))


def ots_entry(e, read, anchors_doc, roots_doc, source=None):
    """One ots.json entry against its served statement and proof (read(name, limit) is called only after the names passed).
    Returns a report dict; raises OtsError on any failure."""
    m = OTS_NAME.fullmatch(e.get('statement') or '')
    if not m or e.get('proof') != e['statement'] + '.ots' or e.get('name') != e['statement'][4:-4]:
        raise OtsError('entry names malformed')
    if int(m.group(1)) != e.get('size') or m.group(2) != e.get('anchor_signature'):
        raise OtsError('entry name differs from its size or anchor signature')
    statement, proof = read(e['statement'], 4096), read(e['proof'], MAX_FILE)
    if hashlib.sha256(statement).hexdigest() != e.get('statement_sha256'):
        raise OtsError('served statement differs from statement_sha256')
    if hashlib.sha256(proof).hexdigest() != e.get('ots_sha256'):
        raise OtsError('served proof differs from ots_sha256')
    log = check_against_log(statement, anchors_doc, roots_doc)
    if (log['anchor_signature'], log['size'], log['root']) != (e.get('anchor_signature'), e.get('size'), e.get('root')):
        raise OtsError('statement is the memo of another anchor than the entry names')
    report, _ = check(statement, proof)
    for key in ('status', 'bitcoin_heights', 'pending_uris'):
        listed = e.get(key)
        if key == 'pending_uris' and isinstance(listed, list):
            listed = sorted(set(listed))
        if listed != report[key]:
            raise OtsError('ots.json %s differs from the proof itself' % key)
    out = {'size': e['size'], 'status': report['status'], 'bitcoin_heights': report['bitcoin_heights'], 'bitcoin': 'NOT CHECKED'}
    if source is not None and report['status'] == 'complete':
        v = verify(statement, proof, source)
        out['bitcoin'] = [{'height': b['height'], 'block_hash': b['block_hash'], 'time': b['time']} for b in v['bitcoin']]
        out['verified_by_bitcoin'] = True
    return out


def cmd_ots(argv):
    src, opts = argv[0], dict(zip(argv[1::2], argv[2::2]))
    base = src if src.endswith('/') else src + '/'
    doc = json.loads(_ots_read(base, 'ots.json', 1 << 22))
    if not isinstance(doc, dict) or doc.get('format') != OTS_FORMAT or doc.get('attestation') != 'bitcoin' or \
            not isinstance(doc.get('entries'), list) or not isinstance(doc.get('left_out'), list):
        raise ValueError('ots.json malformed')
    if sorted(doc.get('pending_uri_allow_list') or []) != sorted(PENDING_URI_ALLOW_LIST):
        print(json.dumps({'verified': False, 'why': 'ots.json allow-lists other calendars than this verifier accepts'}, sort_keys=True))
        return 1
    anchors_doc, roots_doc = load(base + 'anchors.json'), load(base + 'roots.json')
    source = _bitcoin_source(opts.get('--bitcoin'), opts.get('--bitcoin-cookie'))
    results, problems, seen = [], [], set()
    if source is not None and not getattr(source, 'full_node', False):
        try:
            source.chain = _ots_chain(base, doc)
            if isinstance(source, Explorers):
                chain_to(source, [h for e in doc['entries'] if isinstance(e, dict) for h in e.get('bitcoin_heights') or () if type(h) is int])
        except (ChainUnavailable, OtsError, OSError, http.client.HTTPException) as x:
            source.chain = None
            problems.append('header chain: %s' % (str(x) if isinstance(x, (ChainUnavailable, OtsError)) else 'unavailable: ' + type(x).__name__))
    for e in doc['entries']:
        try:
            if not isinstance(e, dict) or e.get('statement') in seen:
                raise OtsError('entry malformed or repeated')
            seen.add(e['statement'])
            results.append(ots_entry(e, lambda name, limit: _ots_read(base, name, limit), anchors_doc, roots_doc, source))
        except (OtsError, ChainUnavailable, ValueError, TypeError, KeyError, OSError, http.client.HTTPException) as x:
            why = str(x) if isinstance(x, (OtsError, ChainUnavailable)) else 'malformed or unavailable: ' + type(x).__name__
            problems.append('%s: %s' % (e.get('statement') if isinstance(e, dict) else '?', why))
    anchored = {a.get('signature') for a in anchors_doc.get('anchors', []) if isinstance(a, dict)}
    proved = {r_sig for r_sig in (e.get('anchor_signature') for e in doc['entries'] if isinstance(e, dict))}
    complete = [r for r in results if r['status'] == 'complete']
    out = {'verified': not problems and bool(results),
           'proofs_checked': len(results), 'complete': len(complete), 'pending': len(results) - len(complete),
           'anchors_without_proof': len(anchored - proved),
           'left_out_by_exit': [{'name': x.get('name'), 'reason': x.get('reason')} for x in doc['left_out'] if isinstance(x, dict)],
           'bitcoin': ('NOT CHECKED (no block header consulted; add --bitcoin explorers, --bitcoin <your node URL> or '
                       '--bitcoin <headers file>)') if source is None else source.name,
           'entries': results, 'problems': problems,
           'proves': ('Each complete proof shows that its anchor memo existed no later than the Bitcoin block it names'
                      + (' (headers checked as above).' if source is not None else '; the headers are NOT CHECKED in this run.')
                      + ' A pending proof proves nothing yet.'),
           'does_not_prove': OTS_DOES_NOT_PROVE}
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if out['verified'] else 1


TRUST_FLAGS = {'--trust', '--hub', '--dns-txt'}
FLAGS = {'proof': {'--tx', '--rpc', '--notaries'} | TRUST_FLAGS, 'log': {'--rpc'} | TRUST_FLAGS,
         'leaf': {'--log', '--rpc', '--event', '--answer'} | TRUST_FLAGS, 'ots': {'--bitcoin', '--bitcoin-cookie'}}


def arguments_ok(mode, rest):
    """Every option is a known flag followed by a value, at most once; a misspelled option must not silently skip a check."""
    seen = set()
    if len(rest) % 2:
        return False
    for flag, value in zip(rest[::2], rest[1::2]):
        if flag not in FLAGS[mode] or flag in seen or value.startswith('--'):
            return False
        if flag == '--trust' and tuple(sorted(value.split(','))) != TRUST_SOURCES:
            return False
        seen.add(flag)
    if seen & {'--hub', '--dns-txt'} and '--trust' not in seen:
        return False          # an option that would be ignored
    return (mode != 'leaf' or '--log' in seen) and not {'--tx', '--rpc'} <= seen


def main(argv):
    if len(argv) < 3 or argv[1] not in FLAGS or argv[2].startswith('--') or not arguments_ok(argv[1], argv[3:]):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        return {'proof': cmd_proof, 'log': cmd_log, 'leaf': cmd_leaf, 'ots': cmd_ots}[argv[1]](argv[2:])
    except TrustRefused as e:
        print(json.dumps({'verified': False, 'why': 'notary keys refused: ' + '; '.join(e.report['problems']), 'trust': e.report},
                         indent=1, sort_keys=True))
        return 1
    except (ValueError, TypeError, KeyError, IndexError, OSError, http.client.HTTPException, RecursionError) as e:
        print(json.dumps({'verified': False, 'why': 'input or provider response is malformed or unavailable: ' + type(e).__name__}, sort_keys=True))
        return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
