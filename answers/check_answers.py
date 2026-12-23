"""Re-checks the saved answers of this folder without a key and without a network (Python 3.9 or later, standard library).

For each answer: the file is the exact form the service sends (sorted keys, no spaces, \\u escapes, one line end), result_sha256 is the SHA-256 of the answer
without that field, every kept provider reply has the hash that the answer names, and every evidence reference points to a kept reply.
A pass shows that the answer and its evidence belong together and were not changed. It does not show that the provider told the truth;
for that, ask another node for the same account at the same slot or block."""
import hashlib, json, sys
from pathlib import Path

def canonical(value, escaped=False):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=escaped, allow_nan=False).encode()

def check(raw):
    answer = json.loads(raw)
    if raw != canonical(answer, escaped=True) + b'\n':          # the body has \u escapes; the hashes below are over the unescaped text
        raise ValueError('not the form the service sends')
    body = {k: v for k, v in answer.items() if k != 'result_sha256'}
    if hashlib.sha256(canonical(body)).hexdigest() != answer['result_sha256']:
        raise ValueError('result_sha256 differs')
    kept = [a['content_sha256'] for a in answer['artifacts']]
    for a in answer['artifacts']:
        if hashlib.sha256(a['raw_response'].encode()).hexdigest() != a['content_sha256']:
            raise ValueError('a kept reply differs from its hash')
    for ref in answer['evidence_refs']:
        if kept[int(ref['artifact']) - 1] != ref['content_sha256']:
            raise ValueError('an evidence reference points to another reply')
    return answer['schema'], len(kept)

def main(names):
    folder = Path(__file__).resolve().parent
    files = [Path(n) for n in names] or sorted(folder.glob('*.json'))
    bad = 0
    for f in files:
        try:
            schema, replies = check(f.read_bytes())
            print('OK   %s  %s  %d replies' % (f.name, schema, replies))
        except (ValueError, KeyError, TypeError, IndexError, UnicodeError) as e:
            bad += 1
            print('FAIL %s  %s' % (f.name, e))
    print('TOTAL %d answers, %d FAIL' % (len(files), bad))
    return 1 if bad or not files else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
