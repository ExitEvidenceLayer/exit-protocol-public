"""Offline tests of exit_network.py: a made-up day, no network."""
import hashlib
import json
import unittest

import exit_network
from exit_client import ExitError

MINT, OTHER, TOKEN = '1' * 32, '2' * 32, '0x' + 'ab' * 20
GAP = ['2026-12-30T01:00:00Z', '2026-12-30T01:00:09Z']
DAY = {'schema': 'exit.network-day/1', 'day': '2026-12-30', 'classified_at': '2026-12-31T03:52:31Z', 'made_from': {'sha256': 'a' * 64, 'bytes': 9},
       'solana': {'changes': [{'token': MINT, 'fields': []}, {'token': OTHER, 'fields': []}, {'token': MINT, 'fields': []}],
                  'display_multiplier_updates': {MINT: 4, OTHER: 1}, 'coverage_uncertain': [GAP]},
       'ethereum': {'events': [{'token': TOKEN, 'event': 'Paused'}], 'not_listed': {'emitters_not_classified': 3, 'other_contracts': 7}}}
LINE = {'day': '2026-12-30', 'file': '2026-12-30.json', 'made_from': 'a' * 64, 'classified_at': '2026-12-31T03:52:31Z',
        'solana': {'changes': 3, 'tokens': 2, 'coverage_uncertain_seconds': 9}, 'ethereum': {'events': 1, 'tokens': 1, 'not_classified': 3}}


def site(day=DAY, seen=None, **line):
    raw = json.dumps(day).encode()
    listed = {'schema': 'exit.network-days/1', 'days': [{**LINE, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(), **line}], 'missing': []}
    files = {exit_network.DAYS: json.dumps(listed).encode(), '/network-days/2026-12-30.json': raw}

    class Session(exit_network.SiteSession):
        def page(self, path):
            if seen is not None:
                seen.append(path)
            return files.get(path)
    return Session


class NetworkChanges(unittest.TestCase):
    def ask(self, *args, **options):
        return exit_network.network_changes(*args, _session=options.pop('session', site()), **options)

    def refused(self, code, *args, **options):
        with self.assertRaises(ExitError) as caught:
            self.ask(*args, **options)
        self.assertEqual(caught.exception.error, code)

    def test_a_whole_day_and_its_coverage(self):
        answer = self.ask('2026-12-30')
        self.assertEqual({c: v['found'] for c, v in answer['chains'].items()}, {'solana': 3, 'ethereum': 1})
        self.assertEqual(answer['chains']['solana']['coverage_uncertain'], DAY['solana']['coverage_uncertain'])
        self.assertEqual(answer['chains']['solana']['display_multiplier_updates'], 5)

    def test_one_token(self):
        answer = self.ask('2026-12-30', MINT)
        self.assertEqual((list(answer['chains']), answer['chains']['solana']['found'], answer['chains']['solana']['total']), (['solana'], 2, 3))
        self.assertEqual(self.ask('2026-12-30', '0x' + 'AB' * 20)['chains']['ethereum']['found'], 1)

    def test_no_row_is_not_an_all_clear(self):
        answer = self.ask('2026-12-30', '3' * 32)
        self.assertEqual(answer['chains']['solana']['rows'], [])
        self.assertTrue(any('does not prove that nothing changed' in line for line in answer['limits']))

    def test_rows_left_out_are_counted(self):
        self.assertEqual(self.ask('2026-12-30', limit=2)['chains']['solana']['rows_left_out'], 1)

    def test_a_day_without_a_file(self):
        seen = []
        answer = self.ask('2020-01-01', session=site(seen=seen))
        self.assertEqual((answer['state'], seen), ('DAY_NOT_WRITTEN', [exit_network.DAYS]))
        self.assertNotIn('chains', answer)

    def test_bytes_that_differ_from_the_list(self):
        self.refused('NETWORK_DAY_BYTES_DIFFER', '2026-12-30', session=site(sha256='0' * 64))

    def test_a_list_that_promises_something_else(self):
        self.refused('NETWORK_DAY_LIST_DIFFERS', '2026-12-30', session=site(ethereum={'events': 3, 'tokens': 1, 'not_classified': 3}))

    def test_arguments(self):
        self.refused('NETWORK_DAY_INVALID', '../x')
        self.refused('NETWORK_DAY_INVALID', '2026-02-30')
        self.refused('NETWORK_TOKEN_INVALID', '2026-12-30', 'https://example.invalid')
        self.refused('NETWORK_TOKEN_OF_ANOTHER_CHAIN', '2026-12-30', TOKEN, 'solana')
        self.refused('NETWORK_ARGUMENT_INVALID', limit=0)

    def test_only_the_public_files_are_asked(self):
        def never(host, timeout):
            raise AssertionError('connected')
        session = exit_network.SiteSession(_connector=never)
        for path in ('/', '/network-days/../x.json', 'https://example.invalid/', '/network-days/2026-12-30.json?x'):
            with self.assertRaises(ExitError) as caught:
                session.page(path)
            self.assertEqual(caught.exception.error, 'PUBLIC_FETCH_TARGET_REFUSED')


if __name__ == '__main__':
    unittest.main()
