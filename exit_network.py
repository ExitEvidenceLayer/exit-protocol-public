"""Keyless reads of EXIT's network-wide change files: control changes that EXIT observed on Solana and Ethereum, for tokens that somebody watches or not.

Two public sources: the rolling page file of the last 24 hours (one row for each token, the newest ones first, up to a limit) and one file for each whole
UTC day, whose bytes and counts are compared with the list of days. No key, no caller-chosen address, no redirect.
"""
import datetime
import hashlib
import http.client
import re

from exit_evidence import MAX_CALLS, PublicSession, _Socket, refuse, strict

SITE = 'exit-protocol.io'
ROLLING, DAYS = '/network-changes/changes.json', '/network-days/days.json'
DAY_KEY = 'Solana: the file of this day does not hold changes of the auditor key of confidential transfers, and no changes of programs.'
PROGRAMS = 'Programs of Solana: who can replace the code of a program under the upgradeable loader, and what two providers named alike. Two changes shortly after each other can stand as one, and a program that was opened and closed while the live stream was down can be missing. Where code_against_before says not_compared, EXIT did not read the code before that write.'
MOST_BYTES = 16 * 1024 * 1024
_DAY, _MINT, _CONTRACT = re.compile('([0-9]{4})-([0-9]{2})-([0-9]{2})'), re.compile('[1-9A-HJ-NP-Za-km-z]{32,44}'), re.compile('0x[0-9a-fA-F]{40}')
LIMITS = ('A row says what the chain recorded. It says nothing about intent, safety or price.',
          'No row for a token does not prove that nothing changed: read the coverage of this answer.')
SOLANA = 'Solana: changes that EXIT observed in the settings it supports, under the two token programs, between the two slots of a row. Changes inside an uncertain interval can be missing.'
ETHEREUM = 'Ethereum: control events of the kinds that EXIT supports, as it observed them from token contracts. A contract that changes control without such an event is not in the file, and contracts that are not known to be tokens are counted only.'


class SiteSession(PublicSession):
    def page(self, path):
        """The bytes of one public file of EXIT's own site."""
        if path not in (ROLLING, DAYS) and not re.fullmatch(r'/network-days/\d{4}-\d\d-\d\d\.json', path):
            refuse('PUBLIC_FETCH_TARGET_REFUSED')
        left = self.deadline - self.clock()
        if self.calls >= MAX_CALLS or left <= 0:
            refuse('PUBLIC_FETCH_BUDGET_EXHAUSTED')
        self.calls += 1
        connection = self.connect(SITE, min(5, left))
        try:
            connection.connect()
            connection.sock = _Socket(connection.sock, self.deadline, self.clock)
            connection.request('GET', path, headers={'User-Agent': 'exit-evidence-tools/1', 'Accept': 'application/json', 'Accept-Encoding': 'identity'})
            response = connection.getresponse()
            try:
                if response.status == 404:
                    return None
                if response.status != 200:
                    refuse('PUBLIC_FETCH_REFUSED')
                if response.headers.get('Content-Encoding', 'identity') != 'identity':
                    refuse('PUBLIC_RESPONSE_ENCODING_REFUSED')
                raw = bytearray()
                while True:
                    if self.clock() >= self.deadline:
                        refuse('PUBLIC_FETCH_DEADLINE')
                    piece = response.read1(min(65536, MOST_BYTES + 1 - len(raw)))
                    raw.extend(piece)
                    if len(raw) > MOST_BYTES:
                        refuse('PUBLIC_RESPONSE_TOO_LARGE')
                    if not piece:
                        break
                size = response.headers.get('Content-Length')
                if size is not None and size != str(len(raw)):
                    refuse('PUBLIC_RESPONSE_SHORT')
                return bytes(raw)
            finally:
                response.close()
        except (OSError, http.client.HTTPException):
            refuse('PUBLIC_FETCH_UNAVAILABLE_NO_RETRY')
        finally:
            connection.close()


def _asked(token, chain):
    """The chain and the token in the form of the files."""
    if token is None:
        return chain, None
    kind = 'ethereum' if _CONTRACT.fullmatch(token) else 'solana' if _MINT.fullmatch(token) else refuse('NETWORK_TOKEN_INVALID')
    if chain not in (None, kind):
        refuse('NETWORK_TOKEN_OF_ANOTHER_CHAIN')
    return kind, token.lower() if kind == 'ethereum' else token


def _need(ok):
    if not ok:
        refuse('NETWORK_FILE_INVALID')


def network_changes(day=None, token=None, chain=None, limit=50, *, _session=SiteSession):
    if chain not in (None, 'solana', 'ethereum') or type(limit) is not int or not 1 <= limit <= 200:
        refuse('NETWORK_ARGUMENT_INVALID')
    chain, token = _asked(token, chain)
    chains = [chain] if chain else ['solana', 'ethereum']
    s = _session()
    return _of_day(s, day, token, chains, limit) if day is not None else _rolling(s, token, chains, limit)


def _programs(p, asked, limit):
    """Changes of the upgradeable programs of Solana, for one program (its own address or that of its ProgramData account) or for all."""
    if p is None:
        return {'watched_by_exit': False}
    _need(isinstance(p, dict) and p.get('state') in ('READY', 'INCOMPLETE', 'NOT_READABLE') and isinstance(p.get('why'), list) and all(isinstance(w, str) for w in p['why']))
    got = {'watched_by_exit': True, 'source_state': p['state'], 'why': p['why']}
    if p['state'] == 'NOT_READABLE':
        return got
    n, new = ('up_to', 'programs', 'code_can_be_replaced', 'open_differences', 'changes', 'programs_changed', 'before_from_one_provider'), p.get('newest')
    _need(all(type(p.get(k)) is int and p[k] >= 0 for k in n) and isinstance(p.get('watched_since'), str) and isinstance(p.get('full_state_at'), str) and isinstance(new, list))
    _need(all(isinstance(x, dict) and isinstance(x.get('program_data'), str) and isinstance(x.get('program'), (str, type(None))) for x in new) and len({x['program_data'] for x in new}) == len(new) <= p['programs_changed'] <= p['changes'])
    c = p.get('code')
    _need(c is None or isinstance(c, dict) and set(c) == {'other', 'same', 'not_compared'} and all(type(v) is int and v >= 0 for v in c.values()) and sum(c.values()) <= p['changes'])
    hit = [x for x in new if asked in (None, x['program'], x['program_data'])]
    return {**got, **{k: p[k] for k in n}, 'watched_since': p['watched_since'], 'full_state_at': p['full_state_at'], 'code_against_before': c, 'listed_programs': len(new), 'found': len(hit), 'rows': hit[:limit], 'rows_left_out': max(0, len(hit) - limit)}


def _rolling(s, token, chains, limit):
    raw = s.page(ROLLING)
    if raw is None:
        refuse('NETWORK_FILE_NOT_PUBLISHED')
    d = strict(raw)
    _need(isinstance(d, dict) and d.get('schema') == 'exit.network-changes/1' and d.get('window_seconds') == 86400)
    out = {'schema': 'exit.network-answer/1', 'window': 'the 24 hours before made_at', 'made_at': d.get('made_at'), 'asked': {'token': token, 'chains': chains}, 'chains': {}}
    for c in chains:
        p = d.get(c)
        _need(isinstance(p, dict) and isinstance(p.get('newest'), list) and all(isinstance(x, dict) and isinstance(x.get('address'), str) for x in p['newest']))
        names, count = [x['address'] for x in p['newest']], p.get('control_changes' if c == 'solana' else 'control_events')
        _need(all(type(v) is int and v >= 0 for v in (count, p.get('tokens'), p.get('up_to'))) and type(p.get('whole')) is bool)
        _need(isinstance(p.get('state'), str) and isinstance(p.get('why'), list) and all(isinstance(w, str) for w in p['why']))
        _need(len(set(names)) == len(names) <= p['tokens'] <= count)
        rows = [x for x in p['newest'] if token in (None, x['address'])]
        got = out['chains'][c] = {'source_state': p['state'], 'why': p['why'], 'up_to': p['up_to'], 'all_stored_rows_were_read': p['whole'], 'total': count,
                                  'tokens': p['tokens'], 'listed_tokens': len(names), 'token_is_listed': token in names if token else None,
                                  'rows': rows[:limit], 'rows_left_out': max(0, len(rows) - limit)}
        if c == 'solana':
            gap = p.get('without_stream')
            _need(isinstance(gap, dict) and all(type(gap.get(k)) is int and gap[k] >= 0 for k in ('times', 'seconds')))
            got['coverage_uncertain'] = {'times': gap['times'], 'seconds': gap['seconds']}
            if 'auditor_key' in p:          # the key that can read the hidden amounts of confidential transfers; counted apart from the other changes
                k = p['auditor_key']
                if k is None:
                    got['auditor_key'] = {'compared_by_exit': False}
                else:
                    _need(isinstance(k, dict) and all(type(k.get(n)) is int and k[n] >= 0 for n in ('changes', 'tokens', 'one_provider', 'compared', 'not_compared_since')) and isinstance(k.get('newest'), list))
                    _need(all(isinstance(x, dict) and isinstance(x.get('address'), str) for x in k['newest']) and len({x['address'] for x in k['newest']}) == len(k['newest']) <= k['tokens'] <= k['changes'] >= k['one_provider'])
                    hit = [x for x in k['newest'] if token in (None, x['address'])]
                    got['auditor_key'] = {'compared_by_exit': True, 'changes': k['changes'], 'reported_by_one_provider': k['one_provider'], 'tokens': k['tokens'], 'listed_tokens': len(k['newest']), 'tokens_compared': k['compared'], 'tokens_not_compared_since': k['not_compared_since'],
                                          'found': len(hit), 'rows': hit[:limit], 'rows_left_out': max(0, len(hit) - limit)}
        else:
            kept = ('waiting_for_the_final_read', 'taken_back', 'emitters_not_classified', 'other_contracts', 'owner_named_where_none_was')
            _need(all(type(p.get(k)) is int and p[k] >= 0 for k in kept))
            got['counted_only'] = {k: p[k] for k in kept}
            if 'early' in p:         # events of the first reading; the second one can still take them back, and no total counts them
                e = p['early']
                _need(isinstance(e, dict) and all(type(e.get(k)) is int and e[k] >= 0 for k in ('up_to', 'events')) and isinstance(e.get('newest'), list))
                _need(all(isinstance(x, dict) and isinstance(x.get('address'), str) for x in e['newest']) and len(e['newest']) <= e['events'])
                soon = [x for x in e['newest'] if token in (None, x['address'])]
                got['early_not_final'] = {'up_to': e['up_to'], 'events': e['events'], 'listed_events': len(e['newest']), 'found': len(soon), 'rows': soon[:limit], 'rows_left_out': max(0, len(soon) - limit)}
    if 'solana' in chains and 'solana_programs' in d:
        out['solana_programs'] = _programs(d['solana_programs'], token, limit)
    out['limits'] = [*LIMITS, 'This file has one row for each token, the newest ones first. This answer never says that it is complete: read source_state, why, coverage_uncertain and counted_only. Where listed_tokens is less than tokens, a token that is not listed can still have changed in these 24 hours: ask for its day once the day is written.',
                     *(SOLANA if c == 'solana' else ETHEREUM for c in chains), *([PROGRAMS] if (out.get('solana_programs') or {}).get('watched_by_exit') else [])]
    out['source'] = {'url': 'https://' + SITE + ROLLING, 'sha256': hashlib.sha256(raw).hexdigest()}
    return out


def _line(day, body, d):
    """What the published list has to say about this file, counted again from the file."""
    s, e = d['solana'], d['ethereum']
    at = lambda x: datetime.datetime.strptime(x, '%Y-%m-%dT%H:%M:%SZ')
    return {'day': day, 'file': day + '.json', 'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(), 'made_from': d['made_from']['sha256'], 'classified_at': d['classified_at'],
            'solana': {'changes': len(s['changes']), 'tokens': len({x['token'] for x in s['changes']}), 'coverage_uncertain_seconds': sum(int((at(c) - at(o)).total_seconds()) for o, c in s['coverage_uncertain'])},
            'ethereum': {'events': len(e['events']), 'tokens': len({x['token'] for x in e['events']}), 'not_classified': e['not_listed']['emitters_not_classified']}}


def _later_sections(d, asked, limit):
    """The auditor key and the programs of one day; a section that EXIT did not compare on that day says so."""
    out = {}
    for name, word, mine in (('auditor_key', 'compared_by_exit', ('token',)), ('solana_programs', 'watched_by_exit', ('program', 'program_data'))):
        p = d[name]
        if p is None:
            out[name] = {word: False}
            continue
        rows = [x for x in p.get('changes', []) if asked is None or asked in [x[k] for k in mine]]
        out[name] = {word: True, **{k: v for k, v in p.items() if k != 'changes'}}
        if 'changes' in p:
            out[name].update(total=len(p['changes']), found=len(rows), rows=rows[:limit], rows_left_out=max(0, len(rows) - limit))
    return out


def _of_day(s, day, token, chains, limit):
    try:
        datetime.date(*map(int, _DAY.fullmatch(day).groups()))
    except (AttributeError, TypeError, ValueError):
        refuse('NETWORK_DAY_INVALID')
    raw = s.page(DAYS)
    if raw is None:
        refuse('NETWORK_FILE_NOT_PUBLISHED')
    index = strict(raw)
    _need(isinstance(index, dict) and index.get('schema') == 'exit.network-days/1' and isinstance(index.get('days'), list) and all(isinstance(x, dict) and isinstance(x.get('day'), str) for x in index['days']))
    have = {x['day']: x for x in index['days']}
    _need(len(have) == len(index['days']))
    out = {'schema': 'exit.network-answer/1', 'window': 'the UTC day ' + day, 'asked': {'token': token, 'chains': chains}}
    if day not in have:
        out.update(state='DAY_NOT_WRITTEN', days_written={'first': min(have, default=None), 'newest': max(have, default=None), 'missing_between': index.get('missing')},
                   limits=['EXIT holds no file for this day, so nothing is said about it. A day is written after it has ended.'], source={'url': 'https://' + SITE + DAYS})
        return out
    row, path = have[day], '/network-days/' + day + '.json'
    body = s.page(path)
    if body is None or hashlib.sha256(body).hexdigest() != row.get('sha256'):
        refuse('NETWORK_DAY_BYTES_DIFFER')      # the list and the file do not belong together; ask again later
    d = strict(body)
    _need(isinstance(d, dict) and d.get('schema') == 'exit.network-day/1' and d.get('day') == day)
    try:
        same = _line(day, body, d)
    except (AttributeError, KeyError, TypeError, ValueError):
        refuse('NETWORK_FILE_INVALID')
    if any(row.get(k) != v or type(row.get(k)) is not type(v) for k, v in same.items()):
        refuse('NETWORK_DAY_LIST_DIFFERS')      # the list promises something else than the file holds
    out.update(state='WRITTEN', classified_at=d.get('classified_at'), chains={})
    for c in chains:
        p = d.get(c)
        _need(isinstance(p, dict) and isinstance(p.get('changes' if c == 'solana' else 'events'), list))
        every = p['changes' if c == 'solana' else 'events']
        _need(all(isinstance(x, dict) and isinstance(x.get('token'), str) for x in every))
        rows = [x for x in every if token in (None, x['token'])]
        got = out['chains'][c] = {'total': len(every), 'found': len(rows), 'rows': rows[:limit], 'rows_left_out': max(0, len(rows) - limit)}
        if c == 'solana':
            got['coverage_uncertain'] = p.get('coverage_uncertain')
            values = p.get('display_multiplier_updates')
            _need(isinstance(values, dict))
            got['display_multiplier_updates'] = values.get(token, 0) if token else sum(values.values())
        else:
            got['counted_only'] = p.get('not_listed')
    held = 'solana' in chains and 'solana_programs' in d
    if held:
        try:
            out.update(_later_sections(d, token, limit))
        except (AttributeError, KeyError, TypeError):
            refuse('NETWORK_FILE_INVALID')
    out['limits'] = [*LIMITS, *(SOLANA if c == 'solana' else ETHEREUM for c in chains), *([DAY_KEY] if 'solana' in chains and not held else []), *([PROGRAMS] if held and d['solana_programs'] is not None else [])]
    out['source'] = {'url': 'https://' + SITE + path, 'sha256': row['sha256'], 'list': 'https://' + SITE + DAYS}
    return out
