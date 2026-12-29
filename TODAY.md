# What you can use today

**Watch and alert scope · 29 December 2026 UTC.** The [console](https://api.exit-protocol.io/) accepts a Solana mint or an Ethereum mainnet contract for research. A saved watch starts without a read. Use Check now for an on-demand comparison. Where the console offers Telegram, pair privately and confirm token stream alerts separately with `/alerts`. Only eligible future changes after the baseline qualify. A saved watch alone does not subscribe a chat. `/stop` disconnects every watch in that chat. Neither chain has a published guarantee of gap-free, all-token delivery.

The [weekly report](https://exit-protocol.io/control-diff/) for 19–26 December compares eight nightly snapshots and reports two differences. The [Control Map](https://exit-protocol.io/control-map/) showed 74 rows for the night of 28 December. These are scheduled observations. Changes between snapshots can be missed.

## Earlier checks

Checked live on 26 December 2026 (UTC). Each line works now and has its link. Limits and
boundaries in full: [STATUS.md](STATUS.md) and [docs/API.md](docs/API.md). Changes: [CHANGELOG.md](CHANGELOG.md).

## Without a key

- **Control Map**, https://exit-protocol.io/control-map/ : which addresses hold the control roles of 72 token deployments on
  Ethereum and Solana and the upgrade authority of 2 Solana programs (74 rows), each row at one finalized block or slot. The page is rebuilt every night after the daily anchor and
  its first line names the night it shows; "if a build fails, the page of the last good night stays" (live since 19 November 2026, as corrected on
  21 November 2026; read on 26 December 2026, the page named the nightly read of 25 December 2026). What
  each nightly read found against the read before it is on the daily re-read page,
  https://exit-protocol.io/control-map/daily/ (54 daily runs from 1 November 2026 to 25 December 2026, 4 changes recorded; the note on
  the first two: [cases/control-changes-2026-11-20.md](cases/control-changes-2026-11-20.md)). The 27 and 28 October 2026
  snapshot by holder address:
  https://exit-protocol.io/control-map/by-controller/ .
- **Who holds the roles of six Ethereum tokens**, https://exit-protocol.io/control-map/roles/ : six token contracts of the Control Map answer whether
  one address holds a role, and they cannot list the holders. The page lists the holders of each role: EXIT searched the role logs of each contract from its beginning
  and asked the contract about the addresses named there; each holder was confirmed by two providers. The page names the block it was read at and is made
  again twice an hour between 03 and 22 UTC (public again since 26 December 2026, 05:34 UTC). The same content as data:
  https://exit-protocol.io/control-map/roles/roles.json .
- **Case files**, https://exit-protocol.io/case-files/ : 3 case files, each with the SHA-256 of the evidence its claims rest on
  and a leaf of the evidence log. Case notes: [cases/](cases/) and the research desk, https://exit-protocol.io/#research .
- **Evidence log**, https://exit-protocol.io/log/ : EXIT's own records in an append-only Merkle log; its root is anchored on
  Solana once a day, shortly after 00:30 UTC. The same files without a key: https://api.exit-protocol.io/v0/log/SHA256SUMS .
- **Verify one record in the browser**: https://exit-protocol.io/verify/ (leaf index, proof bundle, or a record with its salt).
- **Verify from the command line** (Python 3.9 or later, standard library): download https://exit-protocol.io/log/exit_log_verify.py ,
  check its SHA-256 against the value in [README.md](README.md), then run
  `python3 exit_log_verify.py proof https://exit-protocol.io/log/proofs/1640/00000000.json --rpc <Solana RPC URL> --notaries https://exit-protocol.io/log/notaries.json`
  (another record: `proofs/<size>/<8-digit leaf>.json`; `log https://exit-protocol.io/log/ --rpc <URL>` checks the whole log).
  A pass shows that the record was committed no later than the anchor's block time, not that it is true or complete.
- **Whole answers of the research API**, [answers/](answers/README.md): five real answers with every provider reply they rest on, and a check that
  runs offline (`python3 answers/check_answers.py`).
- **Service state and capacity**: https://api.exit-protocol.io/v0/early-access .

## Get a free key

Open https://api.exit-protocol.io/ and select **Get free access**: no email, wallet, token or payment. The browser solves a
proof of work (https://api.exit-protocol.io/early-access/challenge , 16 zero bits, valid 600 seconds); the script version
is in [docs/API.md](docs/API.md). Keep the key private. At most 100 new keys a UTC day, 5 per network;
allocation is not guaranteed. Per account (key) and UTC day: 50 completed answers and 150 attempts; across the service: 1,500 attempts a
day, and lifetime totals of 300,000 attempts and 1,000 keys, never reset. Existing keys have no fixed end date. The
[terms](https://exit-protocol.io/terms.html): "A later reduction of the offer or announced end of free access requires at least
30 days' notice. Reaching a published lifetime total is not an announced end and has no notice period." Once the attempt total
is used, requests that need a research attempt are refused and no new key is issued.

## With a key (live routes, https://api.exit-protocol.io/openapi.json )

- Mint, freeze and supported Token-2022 authorities of any Solana token mint: `GET /v0/research/solana/mint`.
- Launch facts of a Solana mint created on pump.fun (creation transaction, buys of the creation signer, curve, pool and
  fee-sharing state, creator fee vaults): `GET /v0/research/solana/launch`, at most five answers per key and UTC day.
- Control reads of any Ethereum contract (proxy slots, `owner()` as an observation, the multisig getOwners/getThreshold
  answer, not proof of who holds keys, and default-admin members, up to four, only when the AccessControl enumerable
  interface is declared): `GET /v0/research/ethereum/contract`.
- USDT, USDC and PYUSD issuer freeze status and balances of an Ethereum address: `GET /v0/research/ethereum/freeze`.
- Supported SPL Governance V2 accounts and their proposals: `GET /v0/research/solana/governance`, `.../governance/proposals`.
- LayerZero V2 OApp pathway and peer on Ethereum: `GET /v0/research/ethereum/layerzero`, `.../layerzero/peer`.
- Watches of a mint or contract (three per key, 300 in all, seven days), re-read when you ask, at most every six hours;
  each watch re-read spends one research attempt: `/v0/research/watch`.
- This key's research records (last 50, any state; reading spends no research attempt): `GET /v0/research/records`. Views
  over your own answers: `/v0/research/evidence`, `/v0/research/compare`, `/v0/research/graph`.
- Three recorded reference subjects, `/v0/control_state`, `/v0/control_as_of`, `/v0/control_change`: a recorded view from
  evidence read on 1 August 2026, not a current read; a holder may have changed since (the PYUSD mint authority has). For
  the current authorities of the USDC or PYUSD mint use `GET /v0/research/solana/mint`; no route of this service reads the
  Pump program's upgrade authority directly.
- Scripts and agents: `exit_client.py` and the stdio MCP server `exit_mcp.py` (31 tools; exit_history, exit_cite and
  exit_verify need no key), see [AGENT-TOOLS.md](AGENT-TOOLS.md) and [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md);
  package and hashes: https://exit-protocol.io/tools/ .

## Watch pilot

On 17 December, the Ethereum timelock and Solana USDG pilots both had an active receiver
and a completed scheduled read. A completed read alone does not prove that an alert reached a person.
Public watches still use on-request reads. See [the API guide](docs/API.md) for pilot limits.

### What was checked on 17 December 2026

These are operator observations. The links explain the interfaces and public evidence.
Account records and receiver receipts stay private.

| Pilot | Observed scope | Reference |
| --- | --- | --- |
| G1 · Scheduled reads | The Ethereum timelock pilot completed a scheduled read. The public watch endpoint still requires a request. | [Watch API](docs/API.md) |
| S5 · Event intake | The Solana provider listed 64 addresses. An independent Ethereum check covered blocks 26,642,453 through 26,649,952 and found zero matching events. An empty interval cannot demonstrate webhook delivery. | [Control Map](https://exit-protocol.io/control-map/) |
| S6 · Private delivery | Both receivers were active. The Solana USDG pilot's first complete read included [slot 482487642](https://explorer.solana.com/block/482487642). No human delivery time was measured from that read. | [Receiver interface](openapi.json) |
| S7 · Coverage measurement | Ethereum cohort collection is running for measurement. Solana observations cover selected activity. Neither provides a public alert feed for every token. | [Coverage and release goals](ROADMAP.md) |

## Not available today, and planned

No paid API Pass (a private prototype), no general continuous monitoring (watches are re-read on request; a limited receiver pilot is in
[docs/API.md](docs/API.md)), no all-wallet tracing. Planned work, written as undated direction since 23 November 2026:
[ROADMAP.md](ROADMAP.md) and
https://exit-protocol.io/ROADMAP.html . Questions: [SUPPORT.md](SUPPORT.md).
