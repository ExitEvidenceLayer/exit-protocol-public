# Whole answers you can check without a key

Five complete answers of the research API, read on 23 December 2026 (UTC). Each file holds the body in the exact form the service sends, with
every provider reply it rests on. Use them to see what an answer looks like before you ask for a key, or to test your own client.

| File | Question | Route |
|---|---|---|
| [solana-mint-usdc.json](solana-mint-usdc.json) | Who can mint and freeze USDC on Solana? | `GET /v0/research/solana/mint` |
| [solana-governance-tensor-dao.json](solana-governance-tensor-dao.json) | Which governance configuration does the account that holds the realm authority of Tensor DAO record? | `GET /v0/research/solana/governance` |
| [solana-governance-proposals-tensor-dao.json](solana-governance-proposals-tensor-dao.json) | Which proposals does that governance account have? | `GET /v0/research/solana/governance/proposals` |
| [ethereum-contract-pyusd.json](ethereum-contract-pyusd.json) | Which administrative powers does the PYUSD contract show? | `GET /v0/research/ethereum/contract` |
| [ethereum-freeze-usdc-contract.json](ethereum-freeze-usdc-contract.json) | Do USDT, USDC and PYUSD block this address? Asked for the USDC contract itself, which its own blacklist names | `GET /v0/research/ethereum/freeze` |

## Check them

Python 3.9 or later, standard library, no network:

```sh
python3 answers/check_answers.py
```

It prints one line for each file and `TOTAL 5 answers, 0 FAIL`. For each answer it checks that the file has the form the service sends, that
`result_sha256` is the SHA-256 of the answer without that field, that every kept provider reply has the hash the answer names, and that every
evidence reference points to a kept reply. Change one character and the check fails. You can give it your own saved answers of these routes:
`python3 answers/check_answers.py my-answer.json`.

## Read them correctly

- An answer describes one finalized slot or block, named in `observation`. The chain may have changed since then: ask again for the present state.
- A pass shows that the answer and its evidence belong together. It does not show that the provider told the truth. To check that, ask another node
  for the same account; `artifacts` names the method and the parameters of each call.
- `not_read` and `limits` say what an answer does not cover. No file here says that a token, a contract or a governance is safe.
- These answers were read with the programs of the live service (`adapter_source_sha256` is the value of the running configuration on that day),
  started outside the API against public providers. An answer from the API can name another provider.
- The subjects were chosen as well-known examples. EXIT has no relationship with them, and their names do not imply an endorsement.
