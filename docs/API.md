# Free research API · live quick start

**OPEN:** https://api.exit-protocol.io/  
**Initial free period:** 25 October–24 November 2026, **12:38:20 UTC**. One service-wide
30-day period, not a new 30-day trial for every account. No wallet, token purchase,
email, signature, payment or automatic paid conversion.

**Continuation deployed on 29 October:** existing keys continue after the initial period in the same quota-limited free service, without a fixed end date or a new registration. Existing keys, counters and the service-wide lifetime totals carry over; daily limits still reset at 00:00 UTC. No payment or API Pass is activated. A reduction of the offer or an announced end of free access requires at least 30 days' notice; reaching a lifetime total has no notice period. `/v0/early-access` exposes the initial boundary and the continuation separately. First-period watches/receiver registrations and first-period binding lookups retain their earlier expiry; new-period watches and bindings keep their seven-day window. [Current terms](https://exit-protocol.io/terms.html) and [privacy](https://exit-protocol.io/privacy.html) state the boundaries.

## 1. Use the research interface

Open the URL, read the supported scope and minimal-metrics notice, and select
**Get free access**. Your bearer key stays in this browser tab’s session storage.
Save it privately if you want to reuse it; losing it does not reset the campaign.
The interface lets you inspect a Solana token mint or Ethereum contract, read research records, manage on-request watches, or choose a recorded subject, question type and UTC cutoffs,
inspect freshness, read evidence-linked answers and see usage. Do not enter secrets.

## 2. Integrate the API

Whole answers to look at first, with an offline check: [answers/](../answers/README.md).

The following uses a private shell variable. Do not use `set -x`, print the key,
put it in a URL, or include it in screenshots and reports. Requires curl and Python 3.
Reading the notices and running enrollment expresses the two indicated consents.
Since 3 November 2026, enrollment records these two consents. Each record holds the time of enrollment and a SHA-256 hash. The hash is of the research interface page at api.exit-protocol.io, as the service was serving it at that moment. It covers that page's text as served, not the terms or privacy pages. It shows which version of the page was served, not that the page was loaded. The records hold no copy of the page and stay with the account record. Registering or resuming a webhook receiver records the consent to external delivery in the same way. That record is removed with the receiver.

Enrollment needs a proof of work. `GET /early-access/challenge` returns a signed challenge; solve it
locally: SHA-256 of `challenge:nonce` (decimal nonce) must begin with 16 zero bits. The challenge
expires after 600 seconds, is bound to the network that fetched it and works once. It is not a CAPTCHA
or an identity attestation. `GET /v0/early-access` shows the remaining registration capacity before you
start. Its per-network figures are advisory and are null when your network cannot be identified; enrollment itself is
the authoritative check. A missing proof is refused with `428 ENROLLMENT_PROOF_REQUIRED`, a used challenge with
`409 ENROLLMENT_PROOF_USED`, and a full day or network with `429 ENROLLMENT_CAP_REACHED` or
`ENROLLMENT_NETWORK_LIMIT_REACHED`. `429 ENROLLMENT_CAP_REACHED` is also the answer when the total number of keys is
reached and, since the service release of 12 November 2026, when the service's lifetime attempt total is used. The
`enrollment.reason` field of `GET /v0/early-access` gives the service-wide state: `AVAILABLE`, `CAMPAIGN_NOT_OPEN`,
`CAMPAIGN_ATTEMPTS_USED` (the lifetime attempt total is used; no key is issued), `CAMPAIGN_CAPACITY_REACHED` (the total number of
keys is reached) or `DAILY_CAPACITY_REACHED` (the day's new keys are used). It does not cover the per-network limit;
`enrollment.network_available` shows that. Since the same release, a malformed JSON
request body answers `400 JSON_REFUSED` and a duplicate JSON key answers `400 DUPLICATE_JSON_KEY`; both answered 409 before.

```sh
EXIT_ACCESS_KEY="$(curl --fail --silent --show-error https://api.exit-protocol.io/early-access/challenge \
  | python3 -c '
import hashlib, json, sys
c = json.load(sys.stdin)
n = 0
while int.from_bytes(hashlib.sha256((c["challenge"] + ":" + str(n)).encode()).digest(), "big") >> (256 - int(c["bits"])):
    n += 1
print(json.dumps({"accept_terms": True, "accept_minimal_metrics": True,
                  "proof": {"challenge": c["challenge"], "nonce": str(n)}}))' \
  | curl --fail --silent --show-error https://api.exit-protocol.io/early-access/enroll \
      -H 'Content-Type: application/json' --data-binary @- \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_key"])')"

curl --fail --silent --show-error https://api.exit-protocol.io/v0/subjects \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY"

curl --fail --silent --show-error --get https://api.exit-protocol.io/v0/control_state \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY" \
  -H 'X-EXIT-Request-Id: my-usdc-control-example-1' \
  --data-urlencode 'subject_id=usdc-mint-authorities' \
  --data-urlencode 'valid_at=2026-08-01T00:00:00+00:00' \
  --data-urlencode 'known_at=2026-08-01T23:59:59+00:00'

curl --fail --silent --show-error https://api.exit-protocol.io/v0/early-access/usage \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY"
```

The control_state example asks about 1 August 2026. GET /v0/control_state, /v0/control_as_of and /v0/control_change answer only from EXIT's recorded reference set, whose evidence was read on 1 August 2026 (added 16 November 2026). Evidence recorded later is not applied, so a holder they name may have changed since: the PYUSD mint authority, for example, has changed on chain since 1 August 2026. For the current authorities of a Solana mint, use GET /v0/research/solana/mint.

A request ID is scoped to the access account. Reuse it only for the exact same
request; completed cached replay does not consume a second answer. If a response
is uncertain, inspect usage before issuing a different ID. A process failure can
leave a pending record requiring explicit operator resolution; no automatic retry
worker or guaranteed eventual research is offered.

To revoke this access:

```sh
curl --fail --silent --show-error -X POST \
  https://api.exit-protocol.io/early-access/revoke \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY"
unset EXIT_ACCESS_KEY
```

Revoking stops the key at once and removes its alert receivers and alert data. It does not erase the key's request details,
research records, watches or feedback early: they expire on their normal windows (24 hours for answer copies, 7 days for request
details, record details, watch changes and feedback). Public log leaves are never removed (see below).

## Service check (GET /health)

`GET /health` tells you whether the API is answering. It needs no key and takes no query string.

```sh
curl --silent --show-error https://api.exit-protocol.io/health
```

| Status | Body | Meaning |
|---|---|---|
| `200` | `{"status":"ok"}` | The API root answered with HTTP 200. |
| `503` | `{"status":"unavailable"}` | The gateway received a non-200 response from the API root. |

Other gateway or connection errors may have a different body.
A request with a query string, such as `/health?x=1`, is answered `404`.
A `200` says nothing about chain freshness, watch coverage or alert delivery.
The response is sent with `Cache-Control: no-store`.
The same contract is in [openapi.json](https://api.exit-protocol.io/openapi.json) under `/health`.

## Live token authority research

`GET /v0/research/solana/mint` accepts a Solana token **mint address**, a bearer key and an `X-EXIT-Request-Id`. It makes one finalized read of at most five read-only RPC calls. Three calls cover current mint/freeze and supported Token-2022 authority fields and the supported holder-account structures. Only when a holder is a multisig or program-owned does the read go one hop behind it: the kind of each signer account, and the owner program with its upgrade authority or the absence of one. Deeper paths are not investigated. It does not scan all wallet activity or infer who owns a private key.

```sh
curl --fail --silent --show-error --get https://api.exit-protocol.io/v0/research/solana/mint \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY" \
  -H 'X-EXIT-Request-Id: my-token-authority-check-1' \
  --data-urlencode 'mint=5vPz2s8NtkasmVRDz5ySz27V1E8UdSpzqc9xN678jups'
```

Responses use `exit.solana-mint-research/4` (a replay of an earlier request returns its stored body while the reader is the one that made it; after a reader release the same request ID is refused with 409), identify the source and finalized slot/time, and preserve evidence and unsupported-field limits. `X-EXIT-Research-State` distinguishes a completed primary answer from an incomplete read. A null observed authority differs from a value the service could not read. The chain-data provider that serves the read sees requested mint addresses: since 13 November 2026, 04:51 UTC (added 15 November 2026), first a keyed provider, mainnet.helius-rpc.com (Helius), and the public solana-rpc.publicnode.com when the key cannot be read or is refused, when a safety check has closed the keyed route, and for at least ten minutes after three failed keyed reads in a row; before that, the public provider only.

For Token-2022 mints the reader also interprets the pause authority and the scaled-UI-amount authority (policy
`solana-finalized-mint-pair-hop/2` since 1 November 2026) and reports the state facts behind them (paused, multiplier) without
following them as authorities; an answer stored under policy `/1` replays unchanged.

For scripts and agents, use [AGENT-TOOLS.md](../AGENT-TOOLS.md), [exit_client.py](../exit_client.py), [exit_mcp.py](../exit_mcp.py) and [openapi.json](../openapi.json). The [served OpenAPI definition](https://api.exit-protocol.io/openapi.json) was captured on 29 December 2026 UTC. The repository snapshot is `2026-12-28.running-code.1` with 33 paths and 39 component schemas. Both snapshots have the same path names, but 30 path definitions differ from the previous repository snapshot. Check the current parameter and response definitions before using the client. Matching route names do not prove that a client understands every new field.

**Earlier client tests.** The client and MCP methods for the routes added after version 2026-10-26.2 (governance, layerzero, freeze, proposals, peer, graph, compare, evidence, log binding, contract watches, webhooks) were checked against a loopback stub of the description, not against the live service with a key. Some of those routes were also called with a key on the live service by the question-bank run of 3 November 2026, before the 6 November Ethereum provider release: freeze, governance, LayerZero pathway and peer, graph, compare, evidence view and log binding each answered 200 at least once (docs/q1-result-20261103T000505Z.json), and the proposals route answered 503. Contract-watch creation and the webhook routes were not called in that run. The live API document at https://api.exit-protocol.io/openapi.json is the reference for every route, parameter and limit. Requests are not retried automatically. Status, usage and freshness reads do not spend research attempts; transport rate limits still apply.

Known differences between exit_client.py and the API description (added 18 November 2026). The service checks the formats of the API description: a request id is 1 to 64 printable ASCII characters (0x21 to 0x7e), a receiver id is `hook-` and 24 hex characters, and a delivery id is a decimal number of 1 to 18 digits without a leading zero. Until tools release 2026-11-18.2, exit_client.py checked other formats before it sent: the request ids given to `evidence_view`, `log_binding`, `research_graph` and `compare_answers` had to be 8 to 128 letters, digits or `._:-`, and the ids given to `webhooks(delivery=)` and `delete_webhook` 8 to 64 letters, digits, `_` or `-`. So that client refused a delivery id of fewer than eight digits and a request id shorter than eight characters or with other printable characters, and it sent request ids of 65 to 128 characters that the service refuses. Corrected 21 November 2026: the exit_client.py of release 2026-11-18.2, in this repository since 21 November 2026, checks the formats of the API description before it sends; in the words of that release's AGENT-TOOLS.md: "Request ids are 1 to 64 printable ASCII characters (spaces excluded); webhook delivery ids are positive ASCII decimal strings of at most 18 digits; receiver ids are `hook-` followed by 24 lowercase hexadecimal digits. Invalid input is refused locally before a request." The request ids that the client creates itself (UUIDs, 36 characters) fit both. exit_client.py and exit_mcp.py never send `X-EXIT-Log-Bind`: to ask for an answer binding, send that header yourself (the example under "Answer bindings" below).

## Launch facts of a pump.fun mint

`GET /v0/research/solana/launch?mint=<mint>` (bearer key and request id, live since 22 December 2026) answers for a Solana mint that was created on pump.fun.
The answer uses schema `exit.solana-launch-facts/1` and holds the creation transaction and the buys of the creation signer, the bonding curve, the AMM pool and the fee-sharing configuration, the undistributed creator fee vaults, and the first movements of the token account of the creation signer for this mint.
It gives chain facts only: no identity, no intent, no USD value and no verdict.

```sh
curl --fail --silent --show-error --get https://api.exit-protocol.io/v0/research/solana/launch \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY" \
  -H 'X-EXIT-Request-Id: my-launch-check-1' \
  --data-urlencode "mint=$PUMP_FUN_MINT"
```

- `create_signature` is optional: the signature of the creation transaction, checked against the mint.
- `ANSWERED_PARTIAL` with `partial_reasons` means that a declared bound was reached or a part was not interpreted.
- A mint that was not created on pump.fun gets `422 MINT_NOT_PUMP_FUN_CREATED`.
- At most five answered or pending requests per key and UTC day (`429 LAUNCH_ANSWER_LIMIT_REACHED`), inside the general daily limits of the key.
- Two more daily bounds count provider calls: 195 per key (`429 LAUNCH_KEY_CALL_LIMIT_REACHED`) and 600 for all keys together
  (`503 ROUTE_DAILY_BUDGET_EXHAUSTED`). One request may use up to 39 calls and starts only when that many are left.
- One provider serves an answer; every raw reply is part of the answer.
- The evidence, compare and graph views do not take launch facts answers.

## Research records (unanswered questions)

When a supported question cannot be answered with evidence, the answer (or the provider-failure refusal) carries
`X-EXIT-Research-Record`, `X-EXIT-Research-Record-State` and `X-EXIT-Research-Gap`. Nothing is charged. Only a supported transient provider failure on the Solana mint route stays `OPEN`, for at most three explicit re-checks at least an hour apart (each one research attempt); a gap without
an executable path is recorded with its reason at once (`REASON_RECORDED`). A verified follow-up result is `RESULT_READY`
and kept for 24 hours; record details are erased after seven days. A recorded reason is not an answer.

```sh
curl --fail --silent --show-error https://api.exit-protocol.io/v0/research/records \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY"
curl --fail --silent --show-error -X POST 'https://api.exit-protocol.io/v0/research/record?id=rr-<24 hex>' \
  -H "Authorization: Bearer $EXIT_ACCESS_KEY" -H 'X-EXIT-Request-Id: my-record-check-1'
```

## Pull-model watches

**Watch and alert scope · 29 December 2026 UTC.** The [console](https://api.exit-protocol.io/) accepts a Solana mint or an Ethereum mainnet contract for research. A saved watch starts without a read. Use Check now for an on-demand comparison. Where the console offers Telegram, pair privately and confirm token stream alerts separately with `/alerts`. Only eligible future changes after the baseline qualify. A saved watch alone does not subscribe a chat. `/stop` disconnects every watch in that chat. Neither chain has a published guarantee of gap-free, all-token delivery.

The separate HTTPS receiver pilot is described below. Telegram pairing uses the console. The public REST definition does not expose a Telegram enrollment route.

`POST /v0/research/watch?mint=` watches a Solana token mint and `POST /v0/research/watch?contract=0x…` an Ethereum mainnet
contract (EIP-55 checked when mixed case; `409 WATCH_CHAIN_NOT_AVAILABLE` when no Ethereum interpreter is configured). At most
three watches per key and 300 in total across both chains; a watch ends after seven days; adding reads nothing. Nothing is read
until you ask: `POST /v0/research/watch?id=watch-<24 hex>` with a request id re-reads it (at most every six hours, even after a
failed attempt; one research attempt) and records only semantic changes with their evidence; an incomplete read records no change.
For a Solana mint these are authority or holder changes and, for answers read one hop deep, changes one hop behind an observed
authority; each change lists the compared keys that differ (`changed`). For an Ethereum contract the comparison covers code
identity, proxy convention, implementation, admin and beacon, the `owner()` getter, the named holders and their account types and,
where the answer reads them, holder paths and AccessControl default-admin members, with the finalized block as the frontier. A
section only one of two answers carries is not compared. `GET /v0/research/watch` lists watches and changes;
`DELETE /v0/research/watch?id=` stops one. No e-mail. The pull re-read is not continuous monitoring; separately, a watch with an
active owned receiver is also read on the radar's own schedule (see the receiver pilot below).

## Ethereum contract research

Use `GET /v0/research/ethereum/contract` with your bearer key. For a new read, send
`X-EXIT-Request-Id` and the contract address. A fresh successful read uses one free
attempt and one free answer. Choose a different request ID when you change the query.

| What you need | Query | What to save |
|---|---|---|
| The full default read | `?address=0x…` | `exit.ethereum-contract-research/14` or `/13`, with inline evidence. Read the returned schema |
| A shorter view of control | `?address=0x…&view=compact` | `exit.authority-view/1`, including `evidence.path` and `evidence.sha256` |
| The evidence behind that shorter view | Use the returned path with the same account, without an address | The exact bytes of `exit.authority-bundle/1` |

A request ID can replay an older stored answer. Check its schema before interpreting
the fields. A fresh default or compact read has a shared limit of 103 RPC attempts
and 60 seconds of RPC time, including any extra Aragon calls. Only the default
query accepts `X-EXIT-Log-Bind`.

### Reading the result

1. Check `subject.address`, `observation.finalized_block` and `observation.block_hash`.
   The observation is a snapshot at the provider-reported finalized block.
2. Inspect `proxy`, `proxy_slots` and `upgrade_authority` in the full answer.
   Depending on the contract, `beacon` and `diamond` may provide additional detail.
   Empty standard slots leave other upgrade mechanisms unresolved.
3. For issuer control, check `issuer_roles`, `issuer_entry_points` and `issuer_depth`.
   For example, a supported USDC implementation can expose a pauser and a master
   minter. Check the model status and whether the holder accounts were examined.
   A getter value alone cannot establish who can execute an action.
   In a compact response, inspect each signature and its status in
   `observed_getters`. Examples include `owner()` and `pauser()`. For supported
   USDC code, look for `masterMinter()` and `blacklister()` as well.
   The calls vary with the observed code. For route parameters and limits, see
   the [API description](https://api.exit-protocol.io/openapi.json).
4. Read `not_read` and the status on each path. A missing observation or a reverted
   call leaves a gap. An empty list cannot establish that nobody can act.

### Example: checking the stETH upgrade path

For `0xae7ab96520de3a18e5e111b5eaab095312d7fe84`, request `view=compact`.
On the supported runtime, `aragon_status` of `MATCHED` means two sources agreed at
the same block on the Aragon proxy path, including the implementation returned by
the proxy and the kernel mapping. Inspect `proxy.implementation`, `proxy.kernel`
and `proxy.acl_contract`. The permission holders behind the ACL remain
`NOT_READ`. Other statuses leave this extra check unresolved. `OUT_OF_SCOPE`
on a different contract refers only to this Aragon check.

### Keeping the evidence

Fetch the returned relative `evidence.path` from the same API origin while the
answer is cached. This read costs no additional research attempt. Compare SHA-256
of the exact response body, including the final newline, with the saved
`evidence.sha256` and the original `X-EXIT-Evidence-SHA256` header. Reformatting JSON
changes the digest. The envelope contains the original base answer in `answer` and, for
a matched extension, both captured exchanges in `sources`. Compare
`answer.result_sha256` with the short view's `source_result_sha256`. This connects
the two responses. It does not independently authenticate a provider.

If `X-EXIT-Evidence-Cache` says `not-stored`, the initial response already contains
the full envelope. Save it immediately and verify it against the response header.
A later lookup can return 409 when evidence is unavailable.

### Replay a saved Ethereum answer offline

[Open the verification page](https://exit-protocol.io/verify/#ethereum) and check
the download name. Keep your answers and API key private. You do not need to
upload a file or enter a key to run the reader.

#### Check the reader before you run it

Use the SHA-256 for the **exact filename** from a trusted revision of this guide.
The download contains executable Python code. In the download folder run
`shasum -a 256` followed by the filename. Stop if the name or digest differs.

The [verification page](https://exit-protocol.io/verify/#ethereum) offers `exit-proof-efbfc3b5.pyz` (273,820 bytes). It includes the readers for /12, /13 and /14 used since 10 December 2026.

```text
efbfc3b5ec8333dec06d904b61d2447b7ca61a1d70c7f8deed41c2ae44a3e58f
```

**Historical files.** Use the current file above for new checks. The older
`exit-proof-e6b195ad.pyz` lacks the readers in use since 28 December 2026.

```text
e6b195ad12982171b7c6d9a068ffc6caefa2ce9bdaf8d1077ce4d2bd08683ae0
```

The two files below predate the reader change on 22 December 2026 at 04:38 UTC.

- `exit-proof-58b2c5df.pyz` checks default /13 and /12 responses and compact evidence.

```text
58b2c5df136622825a8c047adcc178d98d788879e9d9227260c4e90a6739dee3
```

- `exit-proof-fc85a450.pyz` checks compact evidence only.

```text
fc85a4509f38fae226d9f23142e0eedaf5393e372c79ee49c15bfa5364c53a29
```

#### Default answer in one file

Save the exact response body as `answer.json`, preserving any final newline.
Use a trusted SHA-256 of those exact bytes, kept separately. The field
`result_sha256` covers a different input. Run the following in a macOS or
Linux shell with Python 3. Use the address from your original request.

```sh
printf 'Expected Ethereum contract > '
read -r contract
printf 'Trusted body SHA-256 > '
read -r digest
python3 -IBS exit-proof-efbfc3b5.pyz answer.json --contract "$contract" --sha256 "$digest"
```

Look for `Evidence replayed` in the terminal or `DEFAULT_REPLAYED` with `--json`.
This means the saved evidence reproduces the recorded answer.
Check the block number, block hash and status. For a saved /13 stETH answer, `MATCHED` requires
two agreeing captures of the upgrade path. The ACL members remain unknown.
For SKY, `wards.status` can report selector bytes in runtime code even when
`wards.members` is `NOT_READ`. Those bytes alone cannot establish who can act.
An incomplete list of holders leaves other control paths unresolved.

#### Short answer and evidence

Keep the original `exit.authority-bundle/1` exactly as returned.
A new default read at another block cannot replace that envelope.

Save the exact evidence body as `evidence.json` and the original compact response
as `compact.json`. In the same folder, run these lines in a macOS or Linux shell.
Use the **evidence SHA-256** from the original response at the second prompt.
Keep the files private. Never enter an API key.

```sh
printf 'Expected Ethereum contract > '
read -r contract
printf 'Evidence SHA-256 > '
read -r digest
printf 'Original request ID > '
read -r rid
python3 -IBS exit-proof-efbfc3b5.pyz evidence.json \
  --contract "$contract" --sha256 "$digest" \
  --compact compact.json --request-id "$rid"
```

For a `not-stored` response, save the envelope as `evidence.json` and use the
original header digest. Run this shorter check without a compact response.

```sh
printf 'Expected Ethereum contract > '
read -r contract
printf 'Evidence SHA-256 > '
read -r digest
python3 -IBS exit-proof-efbfc3b5.pyz evidence.json \
  --contract "$contract" --sha256 "$digest"
```

Add `--json` for machine-readable output. Exit code 0 with `PAIR_REPLAYED` means the
saved answer, evidence and request link agree. `ENVELOPE_REPLAYED` covers only
the evidence. Exit code 1 means verification failed. `READER_NOT_INCLUDED` means that
your file does not hold the reader that made the answer: take the file the page offers
today. Exit code 2 means the command or interpreter options need correction.

Check the printed block number and hash. A successful replay can still report
`UNKNOWN` or `NOT_READ`. It cannot prove who controls a contract today, validate
the providers' identities or detect replacement of both a capture and its trusted digest.

### Input errors

Refusals with status 422 on the two research routes (added 18 November 2026; the API description does not name them for these routes yet). Each such answer carries `credits_charged` 0.
- `GET /v0/research/solana/mint`: `SOLANA_MINT_ADDRESS_REQUIRED` (the query is not exactly one `mint` parameter holding a valid Solana address; refused before any read), `MINT_ACCOUNT_NOT_FOUND` (no account exists at that address in the read) and `ACCOUNT_IS_NOT_A_SUPPORTED_MINT` (the account is not owned by a supported token program).
- `GET /v0/research/ethereum/contract`: `ETHEREUM_CONTRACT_ADDRESS_REQUIRED` (for the default view, the query is not exactly one `address` parameter holding 0x and 40 hex characters; refused before any read), `ETHEREUM_ADDRESS_CHECKSUM_INVALID` (a mixed-case address whose EIP-55 checksum is wrong; refused before any read), `ADDRESS_HAS_NO_CONTRACT_CODE` (the address holds no code at the read block) and `ADDRESS_IS_A_DELEGATED_ACCOUNT` (the address is an EIP-7702 delegated account).

## Ethereum issuer freeze research

`GET /v0/research/ethereum/freeze?address=0x…` (bearer + request id) reads, at one provider-reported finalized block, whether the
address is on the issuer blacklist or freeze list of USDT (`isBlackListed`), USDC (`isBlacklisted`) and, since 2 November 2026, PYUSD
(`isFrozen`), together with its balance in each token (eight read-only calls). Each answer states what the token's published transfer
code checks: USDT checks the sender only, USDC and PYUSD check both sides, and the issuer can lift a freeze or (USDT, PYUSD) destroy the
frozen balance. A reverted or malformed getter is NOT_OBSERVED, never "not frozen"; a frozen balance is a face amount, not a price or a
loss figure. Responses use `exit.stablecoin-freeze-research/1` with policy `ethereum-finalized-issuer-freeze/2`; answers stored under
policy `/1` (USDT and USDC only) replay unchanged.

## Answer views (no new reads)

Three bearer-key routes work over your own cached answers (kept 24 hours). They fetch nothing and spend no research attempt.
Another key's request id answers like an unknown id (`404 ANSWER_NOT_FOUND`).

- `GET /v0/research/evidence?request_id=` (`exit.private-evidence-view/2`): an answer-to-source view with the question, the
  declared scope, the evidence artifacts with their hashes and acquisition times, what was not read, and the limits. The cached
  answer is first re-checked by replaying its evidence.
- `GET /v0/research/compare?a=&b=` (`exit.research-comparison/1`): two answers of the same kind, field by field. Same at both
  observations does not mean unchanged in between.
- `GET /v0/research/graph?request_id=` (one to four, as repeated parameters; `exit.research-graph/1`): one typed graph of who
  holds which declared role, one hop behind a holder where the answers read it. Every answer edge lists the observations it was
  seen at, each with a valid time and a known time. Solana and Ethereum nodes never join. When one of your watches has an active
  receiver, the graph can also carry pending-authority edges from radar reads; their known time is null and their valid time is
  only the slot or block of the last complete read. A pending role edge is not a role grant or proof that the transfer will
  complete.

None of them gives a ranking, risk score, verdict or personal identity. Conflicting answers are listed without choosing a winner.

## Owned webhook receivers (limited pilot)

`/v0/research/webhook` (bearer key) lets an account attach an HTTPS receiver to one of its own watches. In this pilot only
one watch across the whole service can have a receiver. When that slot is free, the first account that registers a receiver takes it;
while it is taken, registrations for another watch are refused (`429`). On 11 November 2026 the slot was free (see the pilot limits below).

- `POST` with the exact JSON `{"watch_id":"watch-<24 hex>","url":"https://…","accept_external_delivery":true}` registers a
  receiver after it passes a challenge. The signing secret is shown once. With `?id=hook-<24 hex>`, `{"action":"rotate"}`
  returns a new secret with a 300-second overlap, and `{"action":"resume","accept_external_delivery":true}` resumes a paused
  receiver after a new challenge. A failed resume challenge deletes the paused receiver.
- `GET` lists your receivers with up to 100 recent event and delivery entries; `?delivery=` returns one payload part of at most
  16 KiB. Lists never contain a secret.
- `DELETE ?id=` removes a receiver and its queued deliveries.

For a watch with an active receiver, the radar reads the watch's pending-authority scopes once an hour and sends signed
`BASELINE`, `OPENED`, `CHANGED` and `CLOSED` events. On Solana it reads durable nonce accounts, upgrade buffers and Squads v4
proposals; on Ethereum, timelock calls, pending owner, pending admin and default-admin transfers, and Safe configuration.
An absence of events does not mean nothing is pending. Only scopes derived from the watch's verified answer are read, and each
scope states what it does not cover (for example, a buffer staged under another key and then moved). Safe transactions pending
off chain are not read, and neither is what a Squads proposal would do. Reads are limited by a daily budget and a read can be
incomplete. A pending owner, admin or default admin is not a role grant and may never take effect.
Delivery is at least once, not exactly once: deduplicate by `webhook_id`, `event_id` and `part`; an event is complete only after
all its parts arrive. `X-EXIT-Signature` has the form `t=<unix seconds>,v1=<hex>` (two `v1` values during a secret rotation).
Each `v1` is HMAC-SHA256 over `t` + `.` + the exact body, keyed with the hex-decoded secret bytes. The timestamp tolerance is
300 seconds.

The receiver URL must use HTTPS on port 443 with a host name that resolves only to public addresses; redirects are not followed.
A failed delivery is retried after 1 minute, 5 minutes, 30 minutes, 2 hours and 6 hours. Three failed events in a row pause the
receiver until you resume it with a new challenge.

Pilot limits: one watch across the whole service can have a receiver (once it is taken, registration is refused with `429`);
at most two receivers per account; a bounded daily read budget. Refusals charge nothing, and the routes answer `503` when the
radar is not enabled. No wallet, payment or paid credit. From 28 Oct 04:56 UTC the single slot was used by EXIT's own end-to-end test; its receiver accepted signed deliveries from the live radar from 04:59 UTC. That watch has ended (a watch ends after at most seven days). On 11 November 2026 at 06:04 UTC a read of the service's records found no receiver and no watch: the slot was free. When the slot is free, the first account that registers a receiver takes it.

## Evidence log and log bindings

EXIT keeps an append-only Merkle log of its own records. It is public at https://exit-protocol.io/log/ and, with the same bytes
and no key, through the API:

- `GET /v0/log/{file}`: `leaves.json` (every leaf with its known_at), `roots.json` (every root, each after the first with its
  RFC 9162 consistency proof from the previous root), `anchors.json`, `notaries.json`, `proofs.json`, `runs.json` (each daily
  run that recorded an outcome; EXIT's own unsigned statement), `SPEC.txt`, `exit_log_verify.py` (a standalone verifier that
  uses only the Python standard library) and `SHA256SUMS`.
- `GET /v0/log/proofs/{size}/{leaf}.json`: one `exit.evidence-proof/1` bundle (8-digit leaf index) for each published leaf at
  each anchored size. Public record kinds only; service answers and records held until their own publication are not published
  (`proofs.json` lists which are).

A daily job at 00:30 UTC sends at most one Solana memo transaction (`EXIT-ROOT-v1`) per UTC day, signed by the server notary key.
It anchors the new root when the log has grown. From the 29 October run it is set to anchor the current root again on a day
without new records; this was first observed on 31 October and 1 November 2026 (the root of tree size 205, first anchored on 30 October, was anchored again on both days; corrected 11 November 2026). The 28 October 00:30 UTC run anchored tree size 200 in slot 462273926 (block time
00:30:07 UTC). The whole log (200 leaves; roots at sizes 66, 68, 134 and 200; anchors at 68, 134 and 200) was then verified
from outside with the published verifier on two Solana providers. Since 28 October 09:06 UTC an outside sentinel, a GitHub
Actions job in the public repository, runs the same verifier every day at 00:45 UTC and writes its result to the repository's
`sentinel` branch (`latest.json` and one file per day).

Notary keys are listed in `notaries.json` and, as separate copies, in [NOTARIES.md](../NOTARIES.md) in this repository and in
the DNS TXT record `_exit-notary.exit-protocol.io`. A key is
added or retired only by these steps, in this order: a commit to NOTARIES.md, then an anchored `EXIT-NOTARY-ADD-v1` or `EXIT-NOTARY-RETIRE-v1` memo signed by
a key that is already listed and not retired, plus the updated notaries.json. An anchor signed by a key outside this chain is not
an EXIT anchor; retiring a key does not invalidate the anchors it signed while it was listed. The verifier's notaries.json check
is not an authorization check: compare the signer it prints with NOTARIES.md.

```sh
SOLANA_RPC='https://…'   # any Solana RPC URL
curl --fail --silent --show-error -O https://api.exit-protocol.io/v0/log/exit_log_verify.py
python3 exit_log_verify.py log https://exit-protocol.io/log/ --rpc "$SOLANA_RPC"
python3 exit_log_verify.py proof 'https://api.exit-protocol.io/v0/log/proofs/<size>/<leaf>.json' \
  --rpc "$SOLANA_RPC" --notaries https://api.exit-protocol.io/v0/log/notaries.json
```

A passing check shows that EXIT held a record no later than the anchor's block time. It does not prove that the chain state a
record describes is true, that EXIT knew it earlier, or that nothing was left out.

**Log bindings.** Account-private bindings of watch changes and radar events into the log are switched on as a bounded intake,
and, on request, of research answers (below).
A binding is a timestamp commitment, not operator-authored public research: it does not authenticate the content, and admission
does not show that the content is correct. A binding's record and salt go only to your account; the log publishes a salted leaf
and its known_at. Watch rows carry `log_admissions` and radar event metadata carries `log_admission`, as side metadata only; the
bound change and the delivery body never change. Admission states:

- `PENDING_ADMISSION` (every private submission starts here), `DEFERRED_RUN_CAP`, `DEFERRED_DAILY_CAP`
- `ADMITTED_NOT_ANCHORED`, `ADMITTED_ANCHORED`
- `NOT_ADMITTED_LIFETIME_CAP`, `NOT_ADMITTED_EXPIRED`, `PRIVATE_DROP_DISABLED`, `ADMISSION_STATUS_UNAVAILABLE`,
  `INVALID_BINDING`, and `NOT_BOUND` (no binding was made; the `log` field gives the reason, for example `ADMISSION_CAPACITY` or
  `BINDING_TOO_LARGE`)

`ADMITTED_ANCHORED` is EXIT's status note; only an inclusion proof checked against the anchor transaction establishes anchoring.
Private bindings share one service-wide intake of at most 128 new private leaves per UTC day, within a fixed lifetime total. A
deferral is not inclusion: writes newer than 600 seconds at the daily scan wait for a later batch, so inclusion in the next daily
root is not guaranteed. The notary takes radar events first, then watch changes, then answers, and radar events keep a reserved
share of each run's capacity, so a watch change or an answer can be `NOT_BOUND` with `ADMISSION_CAPACITY` while radar events are
still bound. A private submission not admitted within seven days is discarded.
Roots made after the 28 October 2026 00:49 UTC release carry `ordering=append-sequence/2`: a late stated known_at does not backdate insertion or prove earlier knowledge. As of 28 October 2026 no private binding has been
admitted; inclusion in the next nightly root is not guaranteed (files written less than 10 minutes before the scan wait for a later run).

The binding arrives in the `log` field (`exit.log-binding/1`) of a watch change or radar event. Save it: the log keeps no record
or salt after admission, and your account's copy is deleted with the watch or radar data (see Limits and privacy).

Check a binding you hold (the `{record, salt}` JSON, as a file or URL):

```sh
python3 exit_log_verify.py leaf binding.json --log https://exit-protocol.io/log/ --rpc "$SOLANA_RPC"
```

`leaf` recomputes the leaf, finds it in the published leaves, checks the audit path against the first anchored root that contains
it and, with `--rpc`, that anchor's transaction and signer. Add `--event EVENT` with the full radar event (all parts) to check the
event against the binding. Without `--event`, a pass proves only that the record is included, not that it matches an event shown
separately. A watch change made by radar polling (`log_binding_scope=RADAR_EVENT`) binds the complete CHANGED event, not the watch
row; check it with `--event`. Public leaves expose timing and activity; a hash does not prove possession of the raw evidence bytes.

**Answer bindings (on request).** A 200 ANSWERED response of any of the seven live read routes carries `X-EXIT-Log-Binding` when
the request sends `X-EXIT-Log-Bind: 1`: `/v0/research/solana/mint` and `/v0/research/ethereum/contract` (since 28 October 2026
09:03 UTC), `/v0/research/ethereum/freeze`, `/v0/research/solana/governance`, `/v0/research/solana/governance/proposals`,
`/v0/research/ethereum/layerzero` and `/v0/research/ethereum/layerzero/peer` (each since its own release). Without that header
nothing is bound and no public leaf appears. Any other header value is refused with `400 LOG_BIND_VALUE_REFUSED` before the
request is counted. The choice is part of the request: the same `X-EXIT-Request-Id` with a different choice gives
`409 REQUEST_ID_REUSED_FOR_DIFFERENT_WORK`.
- The header value is base64url of the binding object. Its record names the answer, and its `result_sha256` is the SHA-256 of
  the exact response body bytes.
- Each key can bind at most 5 answers per UTC day. Reads and answers are not limited by this: an answer over the limit is still
  delivered, with `NOT_BOUND` reason `ACCOUNT_DAILY_BINDING_LIMIT`, `limit`, `limit_scope` and `resets_at` (Unix seconds).
- `GET /v0/research/log-binding?request_id=ID` returns your own binding and its admission state for 7 days, or until the free
  period ends if that is sooner. A replay with the same request id returns the same header and body only while the body is
  cached (at most 24 hours); after that it gives `409 REPLAY_BODY_UNAVAILABLE`. Save the header value and the body bytes from the
  first response.
- The public log shows each admitted answer's salted leaf, its known_at to the second, its position and the night it was
  appended. That timing is permanent.

```sh
curl -sS -D headers.txt -o body.json -H "Authorization: Bearer $EXIT_ACCESS_KEY" -H 'X-EXIT-Request-Id: my-receipt-1' \
  -H 'X-EXIT-Log-Bind: 1' 'https://api.exit-protocol.io/v0/research/solana/mint?mint=<mint>'
grep -i '^x-exit-log-binding:' headers.txt | cut -d' ' -f2 | tr -d '\r' > binding.txt
# after the nightly anchor that includes the leaf:
python3 exit_log_verify.py leaf binding.txt --log https://exit-protocol.io/log/ --answer body.json --rpc "$SOLANA_RPC"
```

Since tools release 2026-12-23.1 (23 December 2026) the public client sends the header when you ask for it: `log_bind=True` in exit_client.py, `bind_to_log` true in
exit_mcp.py. Earlier releases never sent it.

## Recorded reference scope

| Supported subject | Question family |
|---|---|
| `usdc-mint-authorities` | Solana reference control/history/change |
| `pyusd-mint-authorities` | Solana reference control/history/change |
| `pump-fun-program-upgrade-authority` | Solana program upgrade-control reference |

The Pump program subject is research coverage, **not the EXIT token creation venue**.
These are recorded evidence subjects in pinned runtime `7ce62fe02b0f1684be9ecb9e71168423e3040c17`.
Example dates above are historical. No arbitrary-wallet, price, prose-investigation or universal cross-chain service is implied. Current-chain authority reads use the separate mint endpoint above. Public Ethereum historical case notes are separate from the live Ethereum current-contract reader described above.

| Route | Access / inputs |
|---|---|
| `GET /v0/early-access` | Public campaign status, actual dates, caps and subjects, remaining registration capacity and, since 12 November 2026, the service-wide `service_capacity` counts |
| `GET /early-access/challenge` | Public; one signed proof-of-work challenge (16 bits, 600 seconds, network-bound, one use) |
| `POST /early-access/enroll` | `accept_terms`, `accept_minimal_metrics` and `proof` (`challenge`, `nonce`) as above; returns one private key |
| `GET /v0/subjects`, `/v0/contract`, `/v0/freshness`, `/v0/corroboration` | Bearer key; inspect scope and contract |
| `GET /v0/research/solana/mint` | Bearer + request ID + mint; one bounded current authority read |
| `GET /v0/research/ethereum/contract` | Bearer + request ID + address for default or compact reads. Use the returned path and the same account for cached evidence |
| `GET /v0/research/records`, `GET /v0/research/record?id=` | Bearer; your research records (reading spends no attempt) |
| `POST /v0/research/record?id=` | Bearer + request ID; explicit re-check of an OPEN provider-failure record |
| `GET`, `POST`, `DELETE /v0/research/watch` | Bearer; list / create (`?mint=` or `?contract=`) or re-read (`?id=` + request ID) / stop (`?id=`) |
| `GET /v0/research/evidence`, `/v0/research/compare`, `/v0/research/graph` | Bearer; `request_id` / `a` and `b` / one to four `request_id`; views of your own cached answers (no attempt spent) |
| `GET`, `POST`, `DELETE /v0/research/webhook` | Bearer; list (`?delivery=` for one part) / register, or rotate and resume (`?id=`) / delete (`?id=`); limited pilot |
| `GET /v0/control_state`, `/v0/control_as_of` | Bearer + request ID + subject_id, valid_at, known_at; answers from the reference set read on 1 August 2026, not a current read (added 16 November 2026) |
| `GET /v0/control_change` | Bearer + request ID + subject_id, valid_at_from, valid_at_to, known_at; the same 1 August 2026 reference set |
| `GET /v0/early-access/usage` | Own usage; credits_charged is 0 |
| `POST /early-access/rotate`, `/early-access/revoke` | Bearer key; empty body; old key ceases to work |
| `POST /early-access/feedback` | Bearer; own request_id, helpful boolean and reason enum shown by UI |
| `GET /v0/research/log-binding` | Bearer + `request_id` (percent-encoded); your own answer's binding and admission state (no attempt spent) |
| `GET /v0/log/{file}`, `GET /v0/log/proofs/{size}/{leaf}.json` | Public, no key; evidence-log files and proof bundles |

Unsupported routes are not research orders. The paid API Pass routes are not exposed.
The older `alpha.exit-protocol.io` remains separately restricted and unauthenticated
calls return 401; a free key is not a credential for that older alpha.

HEAD requests (since the service release of 12 November 2026): of the routes the service itself answers, only the console page `/`
answers a HEAD request: sent without a query string and without a request body, it gets the GET status and headers and no
response body. A HEAD request for any other service route answers `405 METHOD_REFUSED`. The files under `/v0/log/` and
`/openapi.json` are static files served by the web server and answer HEAD like GET.

## Limits and privacy

Since the service release of 12 November 2026: 50 completed answers/account/UTC day; 150 attempts/account/UTC day;
1,500 attempts across the service/UTC day; 300,000 attempts and 1,000 keys in total across the service;
100 new keys/UTC day and 5 new keys per network/UTC day (shared networks share this
limit; it does not disable an existing key or its quota). These are protective caps,
not a guaranteed fair allocation or Sybil resistance. Daily limits reset at 00:00 UTC; the service-wide
lifetime totals are never reset (`GET /v0/early-access` shows what remains). Once the lifetime attempt total is
used, requests that need a research attempt are refused with `429 FREE_RESOURCE_LIMIT_REACHED` and no new key is issued.
The proof of work for a new key stays at 16 bits.

Since the same release `GET /v0/early-access` carries a `service_capacity` block (schema `exit.free-service-capacity/1`):
`service_day` {`utc_day`, `attempts_used`, `attempts_limit`, `attempts_remaining`, `resets_at` (Unix seconds)} and `lifetime`
{`attempts_used`, `attempts_limit`, `attempts_remaining`, `accounts_registered` (revoked keys included), `accounts_limit`,
`accounts_remaining`, `resets`: false}. These are service-wide counts only, never a per-key or per-network figure. A key's
own usage stays on `GET /v0/early-access/usage`.

All research is free. Incomplete, failed and unsupported requests do not spend the
completed-answer allowance, although attempt and abuse limits can still apply.
No raw prose, contact details or wallet keys are requested (the limited alert pilot stores a receiver's HTTPS address and signing
secret while its watch is active). Optional cached response
copies expire after 24 hours; structured request details and feedback are pruned
after 7 days during healthy maintenance. Webhook receivers, events and deliveries are
kept for up to 7 days and end sooner on watch, account or campaign expiry or deletion.
A log binding's record and salt go only to the account; the public log shows a salted
leaf and its known_at. Public leaves are permanent (the log is append-only): the 7-day
deletion and key revocation do not remove them. Leaf count and known_at reveal activity
volume and timing, and salting does not guarantee anonymity against correlation. The
service makes these bindings itself; the API document lists no option to turn them off.
The account record (a sequential account number and a SHA-256 hash of the access key, never the key itself), quota counters and
hashed replay records persist for campaign/recovery. The minimal metrics computed from these records are aggregates only:
campaign totals of attempts, answers and pending requests, counts of unresolved and failed requests, the number of accounts active
on two or more UTC days, and feedback counts.
No scheduled backup of the account records exists; release rollback copies hold program and configuration files only, and snapshots
that the hosting provider may keep are outside these windows. EXIT's reverse proxy writes no access log; since 2 November its error
lines carry no client address, request path or headers, and the server's system journal keeps at most about 7 days (older lines age
out by 9 November). No deletion-from-all-backups or legal-compliance guarantee.

## Verified real opening

On 25 October, the actual public HTTPS service produced the example query’s answer,
with `X-EXIT-Credits-Charged: 0`. A repeated request returned byte-identical cached
content and only one answered allowance was consumed. Real unit restarts preserved
the campaign start, expiry and access; revocation caused immediate 401 denial.
The full JSON response SHA-256 was
`a69623eb7f77533c97d880a4a90b073d87de31a07394ef97e08fa838b376bbdd`.
These finite checks do not prove human usefulness, unlimited capacity or the absence
of all security defects. [Current status](../STATUS.md) · [Privacy](https://exit-protocol.io/privacy.html).

Research records, pull-model watches and Ethereum own-contract reads are live since 26 October 2026 (05:38:15 and 05:51:30
UTC); they were host-verified at deployment. A bounded public-HTTPS operator acceptance passed on 26 October at 07:49:39 UTC (records, watch lifecycle, Ethereum answer/replay/refusals, 4 attempts / 2 answers / 0 credits, and revocation). They change no quota,
limit or campaign date. Later changes (deeper reads, Ethereum contract watches, the receiver pilot, the evidence log and log
bindings) are listed in the [changelog](../CHANGELOG.md).

The HTTP transport also has burst/rate limits independent of research allowances: up to 20 burst units per account, refilling at 20 units/minute. A `429` with `Retry-After` is a refusal before route work. Status/usage reads are free of research-attempt charges but still count toward transport limits. Do not automatically retry research after an ambiguous connection failure.
