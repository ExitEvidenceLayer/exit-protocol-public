# Public documentation changelog

## 1 January 2027 · One question for the changes of both networks

- New keyless tool `exit_network_changes` in the MCP server 1.5.0 and in Python ([exit_network.py](exit_network.py)): the control changes that EXIT recorded on Solana and Ethereum in the last 24 hours or on one UTC day, for all tokens or for one. It reads the public files of [exit-protocol.io/network-changes](https://exit-protocol.io/network-changes/) and [/network-days](https://exit-protocol.io/network-days/) and compares a day with the SHA-256 in the public list.
- An answer without a row means that EXIT recorded no change, not that none happened; each answer names its limits ([AGENT-TOOLS.md](AGENT-TOOLS.md)).

## 1 January 2027 · Founder wallet report of 1 January 2027

- [docs/FOUNDER-WALLET.md](docs/FOUNDER-WALLET.md): a new report on top, with every movement since 28 November 2026: the wallet bought 39,642,526.160882 EXITP in 4 swaps that it signed (2 paid in USDC, 2 in SOL), burned nothing and moved 36,502,480.074265 EXITP into 1 new lock contract of the Streamflow program (14 December 2026). No sales. [docs/founder-report-2027-01-01-v3.json](docs/founder-report-2027-01-01-v3.json) is the machine-readable report.
- [TOKEN.md](TOKEN.md) and [TRANSPARENCY.md](TRANSPARENCY.md) get a dated update; the earlier lines stay as written.

## 31 December 2026 · Corrections counted to 31 December 2026

- [CORRECTIONS.md](CORRECTIONS.md) is counted to 31 December 2026. Two corrections of December are new, both on the [daily re-read page](https://exit-protocol.io/control-map/daily/) of the Control Map: for three tokens it had not shown changes that EXIT's reads had found. The page has shown them since 18 and 26 December.
- The page lists four Control-Change Records now, two of them from December, and names two changes that have no record. No case output was corrected in December.

## 31 December 2026 · The log checker follows the Bitcoin difficulty

- On 27 December 2026 the real Bitcoin difficulty fell just below a fixed lower limit in [tools/exit_log_verify.py](tools/exit_log_verify.py). From then on the `ots` command with
  `--bitcoin` refused good OpenTimestamps proofs, and EXIT's own job did not complete the proofs of the days after. The proofs were not wrong; the limit was. The log and its anchors on Solana do not depend on this check.
- From Bitcoin height 981792 on, the limit gives way to a chain of block headers that starts at that block and follows Bitcoin's own retarget rule. The log carries the chain as
  `ots-headers.bin` from its first publication after this release on. With `--bitcoin explorers` both explorers must name its end. The chain shows work and that rule. It does not show that the transactions of a block are valid; your own
  Bitcoin node checks that (`--bitcoin <node URL>`).
- exit_evidence.py pins the new checker. Both files are those of tools release 2026-12-31.1 at https://exit-protocol.io/tools/ ; the SHA-256 values in [README.md](README.md#verify-the-client-files) are renewed in the same commit.
- [tools/claims_check.py](tools/claims_check.py) now knows six more pages that the sitemap lists without a date (the daily page, the role page, the control events page, the weekly report and the two network pages) and asks how old they are, with tests in [test_claims_check.py](test_claims_check.py).

## 29 December 2026 · Ethereum replay, watch scope and weekly reports

The [API guide](docs/API.md#replay-a-saved-ethereum-answer-offline) now pins the reader for /14 and keeps the earlier digests for historical checks.

The [weekly report](https://exit-protocol.io/control-diff/) for 19–26 December compares eight nightly snapshots and reports two differences. The [Control Map](https://exit-protocol.io/control-map/) showed 74 rows for the night of 28 December. These are scheduled observations. Changes between snapshots can be missed.

The [OpenAPI snapshot](openapi.json) matches the served `2026-12-28.running-code.1` definition at the time of the check. The page distinguishes saved watches from opt-in Telegram alerts.

## 26 December 2026 · The page of role holders is public again

- [TODAY.md](TODAY.md) was checked again against the live service on 26 December 2026. The Control Map page names the nightly read of 25 December 2026.
  The daily re-read page counts 54 daily runs from 1 November 2026 to 25 December 2026 and 4 changes.
- The page at https://exit-protocol.io/control-map/roles/ is public again since 26 December 2026, 05:34 UTC. It shows who holds the roles of six
  Ethereum tokens of the Control Map, and [TODAY.md](TODAY.md) has a line for it. On 25 December 2026 the program that rebuilds the Control Map page each night
  was changed: it now leaves this folder to the job that writes the page. No nightly rebuild of the Control Map page has run with the folder in place
  when this entry was written.
- [openapi.json](openapi.json) is the live API description as read on 26 December 2026: version 2026-12-13.authority-default.1.launch-preview.1, 33 paths, the same bytes as before.
  SHA-256 9e67ab3079a96be6dea0b969d205c0e0c6e6476190b46592f063c01b70fd744a.

## 25 December 2026 · Documents checked again, and a page that was public for one day

- [TODAY.md](TODAY.md) was checked again against the live service on 25 December 2026. The Control Map page names the nightly read of 24 December 2026.
  The daily re-read page counts 53 daily runs from 1 November 2026 to 24 December 2026 and 4 changes.
- On 24 December 2026 a page at https://exit-protocol.io/control-map/roles/ was public from 07:20 to 23:13 UTC. It showed who holds the roles of six
  Ethereum tokens of the Control Map. EXIT took it back the same day: the program that rebuilds the Control Map page each night accepts only the folders
  it knows, and this folder was new to it. The Control Map page was rebuilt that night as on other nights. The address answers 404 on 25 December 2026, and the
  page is not live.
- [openapi.json](openapi.json) is the live API description as read on 25 December 2026: version 2026-12-13.authority-default.1.launch-preview.1, 33 paths, the same bytes as before.
  SHA-256 9e67ab3079a96be6dea0b969d205c0e0c6e6476190b46592f063c01b70fd744a.

## 23 December 2026 (evening) · Offline reader for Ethereum answers renewed, and an outage of the short view

- Correction of a fault in `exit-proof-58b2c5df.pyz`, the offline reader offered at https://exit-protocol.io/verify/ since 13 December 2026. It refused
  Ethereum answers given since 22 December 2026, 04:38 UTC, with `REPLAY_FAILED`. An answer names the reader that made it. The service changed that
  reader twice on 22 December (04:38 and 13:38 UTC), and the offline file held only the older one. The fault was in that file, not in the answers.
- `exit-proof-e6b195ad.pyz` (SHA-256 e6b195ad12982171b7c6d9a068ffc6caefa2ce9bdaf8d1077ce4d2bd08683ae0) holds the readers in service since
  10 December 2026. The code that replays an answer is the same as before. An answer of any other reader now ends with `READER_NOT_INCLUDED` and a hint.
  The two earlier files stay at their addresses.
- [docs/API.md](docs/API.md) names the new file, its digest and the commands.
- [STATUS.md](STATUS.md): the row of the Ethereum contract reader gave at most 26 read-only calls, the limit until schema /5. The limit of today's
  answer is 103 calls within 60 seconds. The row now also names the schemas in use, /12 and /13.
- An outage that was not recorded here: from 22 December 2026, 04:38 UTC, to 23 December 2026, 10:24 UTC, `GET /v0/research/ethereum/contract` answered
  503 `VIEW_SOURCE_UNAVAILABLE` for `view=compact` and `view=evidence`, and for stETH and SKY without a view. A release of ours caused it. These
  refusals charged nothing. Other contracts were answered.

## 23 December 2026 (later) · Evidence log sentinel: the second provider is tried, and a failed run leaves a result

- Correction of a fault in `.github/workflows/log-sentinel.yml` since its version of 3 November 2026. When the verifier failed at the first Solana
  provider, the step ended there: the two other providers were not tried and no result was written. The jobs of 2, 15 and 23 December 2026 are red
  for this reason and have no file in `results/`. Which answer the first provider gave on those days was not recorded.
- The step now tries every provider, gives each at most 8 minutes, and writes a result in every case. The log itself was not changed.
- 3 December 2026 has no file either: GitHub lists no run of this workflow for that day.

## 23 December 2026 · Agent tools 1.4.0: slow answers, log binding, shorter replies, launch facts as a tool

- [exit_client.py](exit_client.py) (SHA-256 9702e215f5d1ceeac612b861a15e5dfdbb5b730357a0baa7823ef826efeee867) and
  [exit_mcp.py](exit_mcp.py) (SHA-256 4d36bf03ab00631ada699967803a4271f4e229ea6ad5eebd0fbf7aa660f51a49) are the files of tools release
  2026-12-23.1 at https://exit-protocol.io/tools/ .
- Correction of a fault up to 1.3.2: when an answer took longer than the client waited, the caller saw only `timeout`; the attempt was counted and the
  answer was not shown. The error now names the request id, and the same id returns the finished answer without a second attempt.
- Correction of a fault up to 1.3.2: `exit_log_binding` could only answer `NOT_REQUESTED`, because the wrapper had no way to ask for a binding.
  `bind_to_log` asks for one.
- The MCP server leaves the raw provider replies out of an answer and names their number and size; `include_artifacts` returns them.
- The MCP server speaks the current protocol version 2026-07-28 and the older handshake versions; up to 1.3.2 an application that supports only the
  current version could not use it. A wrong argument is named in a tool error the model can read. Tool calls run side by side, and each tool says
  whether it only reads, spends an attempt, changes the account or deletes something.
- New tool: `exit_launch_facts` (31 in all). Correction: [docs/API.md](docs/API.md) and [STATUS.md](STATUS.md) said that the client covers every research
  route except receiver registration; from 22 December 2026 until this release it did not cover the launch route. [AGENT-TOOLS.md](AGENT-TOOLS.md) and
  [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md) describe the change.

## 23 December 2026 · Whole answers of the research API

- New folder [answers/](answers/README.md): five complete answers read on 23 December 2026 (USDC on Solana, one SPL Governance account and its proposals,
  the PYUSD contract, the freeze state of one Ethereum address), each with every provider reply it rests on.
- [answers/check_answers.py](answers/check_answers.py) checks a saved answer of these routes without a key and without a network.
- [TODAY.md](TODAY.md) and [docs/API.md](docs/API.md) link to the folder.

## 23 December 2026 · Launch facts of a pump.fun mint; correction of the verifier files

- `GET /v0/research/solana/launch` is live since 22 December 2026. [docs/API.md](docs/API.md) has a new section with the request, the limits and
  the refusals; [TODAY.md](TODAY.md) and [STATUS.md](STATUS.md) name the route.
- [openapi.json](openapi.json) is the live API description as read on 23 December 2026: version 2026-12-13.authority-default.1.launch-preview.1,
  33 paths, one more than the copy before. SHA-256 9e67ab3079a96be6dea0b969d205c0e0c6e6476190b46592f063c01b70fd744a.
- [TODAY.md](TODAY.md) was checked again against the live service on 23 December 2026. The daily re-read page counts 4 changes; the two after
  20 November 2026 are changes of the mint authority of USDY on Solana, in the daily reads of 15 and 17 December 2026.
- Correction: [exit_evidence.py](exit_evidence.py) and [tools/exit_log_verify.py](tools/exit_log_verify.py) are now the files of tools release
  2026-12-17.1 at https://exit-protocol.io/tools/ . The site has served that release since 17 December 2026; this repository still held the files of
  release 2026-12-12.1, so the check that TODAY.md describes (verifier against the value in [README.md](README.md)) failed from that day until
  this commit. The release asks the Solana provider for transactions up to version 1. The README values and the archive name in
  [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md) change in the same commit.
- [tools/claims_check.py](tools/claims_check.py) knows the launch facts row of STATUS.md and reads a version name with more than one suffix, such as
  the one above; [test_claims_check.py](test_claims_check.py) has two more tests for this.

## 15 December 2026 · Service check and response headers

- [docs/API.md](docs/API.md) (changed 15 December 2026) describes `GET /health`. It needs no key, takes no query string and
  answers `{"status":"ok"}` while the API is answering.
- The site and the API send `Strict-Transport-Security: max-age=31536000; includeSubDomains` (read on 15 December 2026).
- [TODAY.md](TODAY.md) was checked again against the live service on 15 December 2026.

## 13 December 2026 · Ethereum contract reader update

- The [offline reader](https://exit-protocol.io/verify/) now checks saved Ethereum contract answers in both /12 and /13.
  The default answers for stETH and SKY use /13. A valid envelope can still report unread permissions.
  See [the API guide](docs/API.md) for what the check covers.
  File exit-proof-58b2c5df.pyz (227,547 bytes). SHA-256
  58b2c5df136622825a8c047adcc178d98d788879e9d9227260c4e90a6739dee3.

## 13 December 2026 · Offline reader for a saved Ethereum contract answer

- [docs/API.md](docs/API.md) (changed 13 December 2026): the part on `GET /v0/research/ethereum/contract` is rewritten as steps: which
  query returns which answer and what to save, how to read the result, an example on the stETH upgrade path, and how to keep the
  evidence envelope. A new section, "Replay a saved Ethereum answer offline", gives the commands for the Python reader published
  on 13 December 2026 at https://exit-protocol.io/verify/ (file `exit-proof-fc85a450.pyz`, 218,176 bytes, SHA-256
  fc85a4509f38fae226d9f23142e0eedaf5393e372c79ee49c15bfa5364c53a29). The reader checks a saved `exit.authority-bundle/1` envelope
  that holds an `exit.ethereum-contract-research/12` answer, and can check the saved compact answer and its request ID against it.
- What the reader does not show, as the guide says: who controls a contract today, the identity of the providers, or a replacement
  of both a saved capture and the digest it is compared with.
- This entry was added in a later commit than the guide change.

## 13 December 2026 · API description copied again after a service release

- [openapi.json](openapi.json) (changed 13 December 2026): replaced by the live API description as read on 13 December 2026 after a
  service release of that day. The version name (2026-11-19.reference-scope.1) and the 31 routes are the same; one route entry
  changed, GET /v0/research/ethereum/contract. The description now names `exit.ethereum-contract-research/12` as the default answer,
  a compact view (`view=compact`, `exit.authority-view/1`) and a retained evidence envelope (`view=evidence`,
  `exit.authority-bundle/1`).
- [docs/API.md](docs/API.md) (changed 13 December 2026): the paragraph on that route names schema `/12` and says that the page
  describes the answer up to schema `/5`; the list of answer schemas the page does not describe has 9 entries (two added).
- What the service answers to a key on that route was not checked in this update.

## 13 December 2026 · Repository brought to the live state of 13 December 2026

- [openapi.json](openapi.json) (changed 13 December 2026): replaced by the live API description, version 2026-11-19.reference-scope.1. It lists the
  same 31 routes as version 2026-11-16.1; the entries of 29 of them are longer. [docs/API.md](docs/API.md) names the new version
  and lists 7 answer schemas of the description that it does not describe.
- [exit_evidence.py](exit_evidence.py) and [tools/exit_log_verify.py](tools/exit_log_verify.py) (changed 13 December 2026): the files of
  tools release 2026-12-12.1 at https://exit-protocol.io/tools/ . The verifier has a new mode, `ots`, for the OpenTimestamps proofs of
  the anchor memos (log specification 1.6). exit_client.py and exit_mcp.py are unchanged in that release. The hashes in
  [README.md](README.md) changed in the same commit.
- [STATUS.md](STATUS.md) (changed 13 December 2026): a new section, "13 December 2026 update", with the figures read that day: the
  Control Map page built from the nightly read of 12 December 2026 (74 of 74 rows, anchored tree size 3976), 41 daily runs
  with 2 changes recorded, 49 anchors of the evidence log, and 45 of 1,000 keys registered. Two row sentences now
  name the description version and log specification 1.6.
- [TODAY.md](TODAY.md) (changed 13 December 2026): checked again on 13 December 2026; the Control Map line now counts 74 rows (72 token
  deployments and 2 Solana programs).
- [tools/claims_check.py](tools/claims_check.py) (changed 13 December 2026): the client-row check reads a description version with a
  name part, such as 2026-11-19.reference-scope.1.
- Rows about what the service answers to a key were not checked in this update.

## 6 December 2026 · TODAY.md checked again against the live service

- [TODAY.md](TODAY.md) (changed 6 December 2026): every line was checked again on 6 December 2026 (UTC). Three things changed in
  the text. The date of the check. The Control Map line: read on 6 December 2026, the page named the nightly read of
  5 December 2026; the line now gives the count of the daily re-read page (35 daily runs from 1 November 2026 to
  5 December 2026, 2 changes recorded) and links the note on those changes,
  [cases/control-changes-2026-11-20.md](cases/control-changes-2026-11-20.md). The last section no longer says that the roadmap
  has dates: planned items are written as undated direction since 23 November 2026.
- Checked and left as written: the 72 deployments of the Control Map, the 3 case files, the limits of the free key, the routes
  of the API description and the 30 agent tools.
- No route, limit or answer of the service changed.

## 6 December 2026 · STATUS.md: a dated update with the figures read on 6 December 2026

- [STATUS.md](STATUS.md) (changed 6 December 2026): a new section, "6 December 2026 update", says what the public pages and the
  keyless routes showed at a read on 6 December 2026: the Control Map page built from the nightly read of 5 December 2026
  (72 of 72 rows, anchored tree size 3158), 35 daily runs with 2 changes recorded, 42 anchors of the evidence log, and
  44 of 1,000 keys registered. The snapshot line now reads "dated corrections and updates to 6 December 2026".
- No table row was changed. Rows about what the service answers to a key were not checked in this update.
- No route, limit or answer of the service changed.

## 30 November 2026 · Corrections counted to 30 November 2026

- [CORRECTIONS.md](CORRECTIONS.md) (changed 30 November 2026): counted to 30 November 2026 for every correction, for the Control-Change Records and for the case outputs; the evidence-log and Control Map rows keep their own dates.
- Counts: a new row for the Control-Change Records (2 published, both of 20 November 2026; 0 corrections counted; the figure is a read of 30 November 2026); case outputs 9 to 12 (the Glamsterdam gas changes case note, the note on EXIT's own radar rehearsal and the note on the control changes of 20 November 2026 are added, and the sentence on the rate per 1,000 says twelve); corrections counted in case outputs stay 8, now in 6 of 12.
- Evidence-log row: it adds the figure read on 30 November 2026 (2,641 published proof bundles at tree size 2,654), which is not part of the counted 200, and it now says that the 200 and the 5 are the figures of 30 October: read on 30 November 2026, the proof index lists 201 published and 4 held leaves at tree size 205.
- One listed, not counted row (21 November 2026): on the Control Map daily re-read page and in the data file control-map-nightly.json the list label of rows 70 to 72 carried an internal role name; by EXIT's own record it was replaced on 21 November 2026 and reads "declared watch (EXIT request)". No answer and no evidence changed.
- Two more listed, not counted rows, and two dated paragraphs in [cases/control-changes-2026-11-20.md](cases/control-changes-2026-11-20.md): the dates of Control-Change Records 2026-11-20/0001 and 2026-11-20/0002 were each narrowed from two read positions to one transaction by a successor record and a correction. The correction of 0001 was written on 21 November 2026 and published on 28 November 2026; the date of 0002 was derived on 29 November 2026 and its correction was published on 29 November 2026. Both are in https://exit-protocol.io/control-map/corrections/ . The original records are not edited and no value changed. "What is counted" now names this class among the not-counted ones: a record's date narrowed by a successor record. Read on 30 November 2026, no published proof bundle of the evidence log after leaf 1832 names either successor file.
- The closing paragraph names the notes without a correction note and points to the documentation corrections made since 16 November 2026 (on 16, 18, 21, 22 and 28 November).
- Not recorded in this file before: on 22 November 2026 [ROADMAP.md](ROADMAP.md) was corrected. It now says that the roadmap page on the site has the corrected text too, and that the target of the PLANNED item that had been given a new date on 21 November 2026 was corrected on 22 November 2026. The entry of 23 November 2026 below records the later rewording as undated direction.
- "Next update" no longer names a date: the page is updated at the end of each month, or earlier with the next correction.
- No route, limit or answer of the service changed.

## 28 November 2026 · Founder wallet report of 28 November 2026; token supply and founder holding updated

- [docs/FOUNDER-WALLET.md](docs/FOUNDER-WALLET.md) (changed 28 November 2026): a new report on top, read on 28 November 2026 at 18:08 UTC, with every movement on the founder wallet's EXITP token account since the report of 3 November 2026: 10 purchases (414,101,117.847060 EXITP), four burns on 24 November 2026 (325,000,000.000000 EXITP), two moves into Streamflow lock contracts on 24 November 2026 (103,252,454.073651 EXITP; sender and recipient are the wallet), no sale. Balance 0.000001 EXITP; in the locks 102,738,760.272291 EXITP; supply 675,000,000. The balances were read at two providers; a second provider was asked for the first two transactions and returned neither, the others were not asked, so the transactions rest on one provider. As of 28 November 2026 EXIT has received no statement of purpose from the founder; the report states none. The report of 3 November 2026 follows unchanged below it.
- [docs/founder-report-2026-11-28-v3.json](docs/founder-report-2026-11-28-v3.json) (added 28 November 2026): the machine-readable report. Its evidence-log record had not been delivered to the log when it was published.
- [TOKEN.md](TOKEN.md) (changed 28 November 2026): the supply row gives the creation figure and the figure read on 28 November 2026; the observations row adds the re-read of the mint (authorities still `null`); the founder holding section gets a dated update. The lines of 3 November 2026 stay as written.
- [CONTROLS.md](CONTROLS.md), [STATUS.md](STATUS.md) and [WHITEPAPER.md](WHITEPAPER.md) (changed 28 November 2026): the supply figure is dated (1,000,000,000 at creation, 675,000,000 on 28 November 2026). [TRANSPARENCY.md](TRANSPARENCY.md) (changed 28 November 2026) gets a row for 28 November 2026.
- https://exit-protocol.io/WHITEPAPER-v0.7.html still shows the token line without the date; the page itself is not corrected yet.
- No route, limit or answer of the service changed.

## 23 November 2026 · Roadmap: planned items reworded as undated direction

- [ROADMAP.md](ROADMAP.md) and the website roadmap (changed 23 November 2026): the planned roadmap items were reworded as undated
  direction. Earlier dated planned items in this changelog are superseded. A capability is marked when it is done and live.
  Delivered items keep their real dates; two items that were already delivered are now marked done: keyed chain-data providers
  (13 November 2026) and the public case note on the Glamsterdam gas changes (21 November 2026).

## 21 November 2026 · Claims check: a freshness rule for the undated Control Map sitemap entry

- [tools/claims_check.py](tools/claims_check.py) (changed 21 November 2026): the sitemap check accepts an entry without
  `<lastmod>` for `/control-map/` only when the page's HTTP Last-Modified is at most 26 hours old and not in the future; an
  unreadable date is a mismatch. The Control Map page is rebuilt every night after the daily anchor, so a fixed date in the
  sitemap is out of date the next day. Before this change the check failed for any undated entry other than `/log/`. Every
  other rule of the check is unchanged.

## 21 November 2026 · Note: two mint-authority changes recorded by the Control Map daily re-read on 20 November 2026

- [cases/control-changes-2026-11-20.md](cases/control-changes-2026-11-20.md) (added 21 November 2026): a facts-only note on the two
  Control-Change Records that the nightly Control Map re-read wrote on 20 November 2026, both for the setting `spl-token:mintAuthority`:
  row 21, the Solana mint of Global Dollar (USDG), and row 23, the Solana mint of PayPal USD (PYUSD). It states what the records say (old
  and new value, the two read positions, the SHA-256 of each record file, evidence-log leaves 1832 and 1835 in the tree of size
  1898, anchored on 21 November 2026, 00:30:08 UTC) and what two public Solana providers returned on
  21 November 2026 between 01:25:18 and 01:35:20 UTC.
- The chain facts of the note: each change is one SetAuthority transaction (slots 471,856,298 and 471,856,534, block times
  20 November 2026, 19:34:39 and 19:35:29 UTC); the old and the new authority of each mint are multisig accounts of the token program
  (m = 1 with 5 signer addresses before, m = 1 with 6 after); the two transactions are different and were signed by the same address.
  The note gives no reason for the changes and no judgement of them, names no party, and lists what the reads do not show.
- [cases/control-changes-2026-11-20.json](cases/control-changes-2026-11-20.json) is its result file (SHA-256
  `d8e97d0a43923a3041447d40651e8fae75fd967a362f87fff0a060ef8d366be8`), and
  [cases/control-changes-2026-11-20-reread.py](cases/control-changes-2026-11-20-reread.py) a read-only script (Python standard library, no keys;
  SHA-256 `0a7cd941cfb3ce4fa190614be53025e3a8a67c18b43a30ca6600059076f9e169`) that re-reads the facts from two public Solana providers.
  On 21 November 2026 between 03:34 and 03:37 UTC both record files matched, all 20 fixed-fact lines were PASS
  (18 read at both providers, 2 derived from them) and all 10 values that can change were the same. The script prints
  ONE_PROVIDER for a fixed fact that one of the two no longer serves, and prints the values that can change next to their value
  of 21 November 2026.
- The keyed API route that reads a Solana mint (`GET /v0/research/solana/mint`) was not called for the note; no key was created.
- The records, the daily page, the Control Map and the evidence log were not changed by this note. No route, limit or answer of
  the service changed.

## 21 November 2026 · Glamsterdam gas changes case note (EIP-8037 and EIP-8038)

- [cases/glamsterdam-eip-8037-8038-2026-11-16.md](cases/glamsterdam-eip-8037-8038-2026-11-16.md) (added 21 November 2026): who could
  change the code of the contracts that public sources name as touched by the proposed Ethereum Glamsterdam gas changes, read at
  Ethereum block 26,428,440 (16 November 2026, 15:18:47 UTC), in the same format as the other case notes. The run set is 105
  addresses: 20 publicly named ones, the 48 Ethereum rows of the Control Map and 37 Sushi-labeled addresses from the labeled index
  of the Ethereum Foundation's repricing-impact tool. The note keeps what was read on chain apart from what the EIP authors, the
  Ethereum Foundation and auditors report, gives no verdict on any contract, and lists what the chain does not show.
- The public sources were read again on 18 and 21 November 2026. On 21 November 2026 at 01:24 UTC both EIP texts on master were
  byte-identical to the texts the note uses. The note's updates of 21 November 2026 record what the published summary of ACDE #249
  (19 November 2026) reports, and that the public version of ChainSecurity's impact assessment, dated 18 November 2026, names no
  affected system; later changes will be added to the note as dated updates.
- [cases/glamsterdam-eip-8037-8038-2026-11-16.json](cases/glamsterdam-eip-8037-8038-2026-11-16.json) is its result file (SHA-256
  `a1cac38d70dd22eb8a316eed8e2b23ffdb7d854766835b2a6abb4a6cd55a05ce`), and
  [cases/glamsterdam-eip-8037-8038-2026-11-16-reread.py](cases/glamsterdam-eip-8037-8038-2026-11-16-reread.py) a read-only script
  (Python standard library, no keys; SHA-256 `5f2726b732a2016597a44689343a6c4da0a893c9fa2ace9df18b83af2485af33`) that re-reads 179
  facts at that block from two public providers. On 21 November 2026 between 01:27 and 01:30 UTC all 179 checks passed.
- [ROADMAP.md](ROADMAP.md) listed this case note as planned (added 18 November 2026: latest 26 November 2026); its PLANNED
  line now says that the note was published on 21 November 2026.

## 21 November 2026 · Corrections: the Control Map page is rebuilt every night; tools release 2026-11-18.2 in this repository; roadmap dates

Corrected 21 November 2026. The reads named below were made on the live site and service on 20 and 21 November 2026; times are UTC.

- Control Map: https://exit-protocol.io/control-map/ is rebuilt every night after the daily anchor, live since 19 November 2026.
  Read on 20 November 2026, 23:36 UTC, the page was built from the nightly read of 19 November 2026 (Last-Modified 20 November 2026, 00:55:02 GMT);
  read on 21 November 2026, 00:55 UTC, from the nightly read of 20 November 2026 (Last-Modified 21 November 2026, 00:55:04 GMT).
  The page says: "This page is rebuilt every night after the daily anchor; if a build fails, the page of the last good night stays, and its first line names that night."
  [TODAY.md](TODAY.md), the Control Map row and the 4 and 12 November updates of [STATUS.md](STATUS.md) and a LIVE item of
  [ROADMAP.md](ROADMAP.md) still said that the page was built once, from the night of 11 November 2026, or was not yet rebuilt
  every night; they are corrected, and the row is now labelled PAGE REBUILT NIGHTLY.
- Agent tools: exit_client.py, exit_mcp.py, exit_evidence.py and tools/exit_log_verify.py in this repository are now the files of
  release 2026-11-18.2 (https://exit-protocol.io/tools/ , archive exit-agent-tools-20261118.zip), byte for byte; the MCP server
  reports version 1.3.2 and lists 30 tools. The tools page is dated 18 November 2026, and until the commits of 21 November 2026
  this repository held the files of release 2026-11-13.2: the verifier served at https://exit-protocol.io/log/exit_log_verify.py
  did not match the SHA-256 in [README.md](README.md), so the check that TODAY.md describes failed. The README table now lists
  the values of the release. In the words of the release's own README: "Release 2026-11-18.2 includes server 1.3.2 and the corrected request/delivery/receiver identifier contracts described in AGENT-TOOLS.md. No route, research allowance, authentication rule or verifier algorithm is added."
- [AGENT-TOOLS.md](AGENT-TOOLS.md): the opening sentences, the wrapper version (1.3.2) and the section "Server 1.3.2 and client
  identifier contracts" are taken word for word from the AGENT-TOOLS.md of the release. The three texts this repository adds
  stay: the files the keyless tools need, the link to docs/CONNECT-AN-AGENT.md and the 1 August 2026 note on the three control tools.
- [STATUS.md](STATUS.md) client row and [ROADMAP.md](ROADMAP.md): server 1.3.2.
  [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md) names the current release and archive, and its section 1 commands use that archive (checked on 21 November 2026: 13
  files `OK`, 30 tools, server 1.3.2); its records of 11 and 13 November 2026 stay as recorded.
- [docs/API.md](docs/API.md), known differences between exit_client.py and the API description: the id-format difference noted on
  18 November 2026 is gone with the exit_client.py of release 2026-11-18.2, which checks the formats of the API description before
  it sends; the paragraph now says so. exit_client.py and exit_mcp.py still do not send `X-EXIT-Log-Bind`.
- [ROADMAP.md](ROADMAP.md): the nightly rebuild of the Control Map page is marked LIVE. For the Token-2022 item (by 22 November
  2026) and the beacon and diamond item (by 23 November 2026) the roadmap's own condition applies ("if that release is not installed
  by 20 November 2026, the latest date for both is 27 November 2026"): by EXIT's own record that release was not installed by
  20 November 2026 (read on 20 November 2026, 23:36 UTC, and on 21 November 2026, 00:55 UTC, the live API description is still
  version 2026-11-16.1), so the latest date for both is 27 November 2026. No other date changed.
- https://exit-protocol.io/ROADMAP.html still shows the earlier text (the Control Map page built once, the nightly rebuild and the
  22 and 23 November 2026 items as planned); the page itself is not corrected yet.
- No route, limit or answer of the service changed with these commits.

## 18 November 2026 · Record and salt of EXIT's own radar rehearsal (log leaves 200 and 201)

- [cases/radar-rehearsal-2026-10-28.md](cases/radar-rehearsal-2026-10-28.md) (added 18 November 2026): the two private records
  that EXIT's own end-to-end test of the alert pilot produced on 28 October 2026 (evidence-log leaves 200 and 201, known_at
  04:58:03, first anchored in the tree of size 204 on 29 October 2026 at 00:30:00), with their salts, and the steps to recompute
  both leaves and check them with exit_log_verify.py (`proof` and `leaf`). Both records belong to EXIT's own test account; the
  watched subject is the PYUSD mint on Solana.
- Their proof bundles are in this repository at cases/radar-rehearsal-2026-10-28/proofs/204/00000200.json and 00000201.json.
  The log's proofs.json still lists both as held; the log itself was not changed.
- No user record or salt is published. The radar event bodies are not published either, because they carry the service's
  internal watch identifier. No route, limit or log rule changed.
- Only leaves 200 and 201 are covered. Later bindings of the same watch, if any, are not covered and not claimed; whether
  any later leaf comes from this watch is UNKNOWN by design.

## 18 November 2026 · TODAY.md: what you can use today, on one page

- [TODAY.md](TODAY.md) (added 18 November 2026): one short page of what works today without a key (Control Map, case files,
  evidence log, verify one record, the verifier command), how to get a free key with its limits, the live key routes, the script
  and agent tools, and what is not available, with a pointer to [ROADMAP.md](ROADMAP.md) for planned work (no dates copied).
  Each line was checked on 18 November 2026 against the live page, file or the live API description (key routes were not
  called). No route, limit or answer changed.
- [README.md](README.md) project record and the [STATUS.md](STATUS.md) header: a link to TODAY.md.

## 18 November 2026 · Weekly note: what went live from 11 to 17 November 2026

Added 18 November 2026. This note lists only what went live in that week, with the time where one was recorded and the entry of this
file that describes it. Planned work and its dates are in [ROADMAP.md](ROADMAP.md) and are not repeated here. Times are UTC.

- Free service, 12 November 2026 (entry "higher free limits, a service-capacity view and API behaviour changes"): 50 completed answers
  and 150 attempts per key per UTC day (20 and 60 before), and a service-wide `service_capacity` block in GET /v0/early-access; a
  malformed JSON body or a duplicate JSON key answers 400. A read of https://api.exit-protocol.io/v0/early-access on 17 November 2026,
  22:11 UTC, showed these limits and the block.
- Read providers, 13 November 2026, 04:51 (entry "Roadmap: keyed chain-data providers marked live"): the on-request Ethereum and
  Solana research reads and the nightly Control Map re-read go to a keyed provider first, with the public endpoints as fallback; the
  hourly radar reads stay on public endpoints.
- Agent tools 2026-11-13.2, 13 November 2026: the verifier option `--trust github,dns,site` and the package
  exit-agent-tools-20261113.zip at https://exit-protocol.io/tools/.
- Control Map, 12 November 2026, 09:27: https://exit-protocol.io/control-map/ was built from the nightly read of 11 November 2026. It
  was built once; read on 17 November 2026, the page still names that night. Since 14 November 2026, 03:01, the daily re-read can date
  an Ethereum change by its transaction (entry "Control Map changes dated by their transaction").
- Claims check, 14 November 2026: tools/claims_check.py checks the README hash table and the schema ids in docs/API.md.
- Q1 question bank: the after-run of 5 November 2026 was published on 13 November 2026 (34 of 36 met on bank v1.2, 28 on v1.1, 24 on
  v1), and the interim rerun of 15 November 2026 on the day of the run (35 of 36 on bank v1.2, 29 on v1.1, 25 on v1). The intervals of the
  runs overlap ([docs/Q1-RESULT.md](docs/Q1-RESULT.md)).
- Case notes: Kava Lend (15 November 2026, 03:08 in this repository; linked from the homepage at 03:47) and ANSEM, TJR and LUKE
  (16 November 2026, 03:57).
- Control routes, 16 November 2026, 09:12 (this repository's copies at 09:13): API description 2026-11-16.1 and docs/API.md say that GET /v0/control_state,
  /v0/control_as_of and /v0/control_change answer only from the reference set read on 1 August 2026.
- Verify one record, 16 November 2026, 17:35: https://exit-protocol.io/verify/ (it was planned by 21 November 2026).
- Roadmap: ROADMAP.md was updated on 11, 12, 13, 15 and 16 November 2026, and the roadmap page on the site most recently on 15, 16
  and 17 November 2026 (on 17 November the verify-one-record item was marked done).
- Wording and corrections: providers called separate endpoints, not independent (15 November 2026); the privacy page names the keyed
  providers (15 November 2026); [CORRECTIONS.md](CORRECTIONS.md) counted to 16 November 2026; a correction section in the BonkDAO case
  note (16 November 2026).
- Also on 11 November 2026: [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md), and a case-file index and a documentation index on
  the site.

## 18 November 2026 · API notes: role getters, 422 refusals and client formats; Q1 bank versions in STATUS.md

- [docs/API.md](docs/API.md), Ethereum contract research: a note listing every getter the route calls (`owner()`; the AccessControl
  enumerable interface check and the `DEFAULT_ADMIN_ROLE` member count and members; `getNativeOwner()` of the reviewed smart-account
  pair; the four issuer getters of the reviewed USDC pair; `getOwners()` and `getThreshold()` on at most two named addresses that
  hold code), and that no other getter, such as `minter()`, `admin()` or `governance()`, is called, so an answer that names no
  minter does not show that nobody can mint (added 18 November 2026).
- [docs/API.md](docs/API.md): the 422 refusal codes of GET /v0/research/solana/mint (`SOLANA_MINT_ADDRESS_REQUIRED`,
  `MINT_ACCOUNT_NOT_FOUND`, `ACCOUNT_IS_NOT_A_SUPPORTED_MINT`) and of GET /v0/research/ethereum/contract
  (`ETHEREUM_CONTRACT_ADDRESS_REQUIRED`, `ETHEREUM_ADDRESS_CHECKSUM_INVALID`, `ADDRESS_HAS_NO_CONTRACT_CODE`,
  `ADDRESS_IS_A_DELEGATED_ACCOUNT`), each with what it means. The API description does not name them for these routes yet; no
  answer changed (added 18 November 2026).
- [docs/API.md](docs/API.md): the id formats the service checks (those of the API description) next to the different formats
  exit_client.py checks before it sends, with their effect (the client refuses a delivery id of fewer than eight digits, and sends
  request ids of 65 to 128 characters that the service refuses), and that exit_client.py and exit_mcp.py never send
  `X-EXIT-Log-Bind` (added 18 November 2026). exit_client.py and exit_mcp.py are unchanged.
- [STATUS.md](STATUS.md), 3 November update: one sentence called bank v1.1 "the expectation written before the run". Bank v1.1
  corrected 11 expectations after a first run had been seen and its hash was first published after the run; the only bank publicly
  dated before the run is v1 (21 of 36 met), as [docs/Q1-RESULT.md](docs/Q1-RESULT.md) says. The sentence and the result in brackets
  now name the bank of each number (corrected 18 November 2026). This is a documentation correction; no number changed.
- [STATUS.md](STATUS.md): the header date, and a pointer to the weekly note above.

## 18 November 2026 · Roadmap dates corrected; launch facts and the fork readiness case note added

- [ROADMAP.md](ROADMAP.md), PLANNED lines (latest dates, not guarantees):
  - the second-provider read of every Control Map row each night: not built yet; its build needs its own budget and
    design, which is set with the sampling design due 24 November 2026, so it has no new date yet; the nightly
    second-provider check of 12 rows stays live since 3 November 2026;
  - the Control Map page rebuilt every night after the daily anchor: planned 19 November 2026, risk 21 November 2026;
    it depends on a monitoring step that is installed first;
  - change alerts: a first step, alerts for two watches in place of one, each with an equal share of the daily call
    budget and still read once an hour, ships with the launch facts release, latest 27 November 2026, risk 2 December
    2026; change alerts within minutes: no new date yet;
  - the Token-2022 paths (22 November 2026) and beacon implementations and diamond facets (23 November 2026) ship in one
    release after another service release (if that release is not installed by 20 November 2026, the latest date for
    both is 27 November 2026);
  - Safe pending transactions (25 November 2026): not built yet; it will not be live by 25 November 2026; no new date yet;
  - added: pump.fun launch facts in the Solana mint answer, latest 27 November 2026, risk 2 December 2026;
  - added: a public case note on who can change the contracts that the proposed Ethereum Glamsterdam gas changes
    (EIP-8037 and EIP-8038) touch, latest 26 November 2026.
  Each changed line says "corrected 18 November 2026" or "added 18 November 2026". The visual roadmap page,
  https://exit-protocol.io/ROADMAP.html, carries the same dates once its update is deployed.

## 16 November 2026 · Verify one record in the browser

- [ROADMAP.md](ROADMAP.md): "a public page to verify one record in the browser" is live since 16 November 2026, 17:35 UTC
  (planned by 21 November 2026), at https://exit-protocol.io/verify/. Its code is the log's verify.js. It runs the checks of
  `exit_log_verify.py proof` in the browser (stricter for some inputs), checks that the root and the anchor are the ones in
  anchors.json and, even without the anchor transaction, that the notary key is listed in notaries.json. A held or private record
  asked for by its leaf index or pasted with its salt gives NOT PUBLISHED; a pasted proof bundle is checked as it is. When the
  chosen provider does not return the anchor transaction, the result is not VERIFIED (PARTLY CHECKED or NOT CHECKED, unless
  another check fails); `exit_log_verify.py proof` checks such an anchor with a provider that keeps older transactions.

## 16 November 2026 · Control routes: the 1 August 2026 evidence date in the API description

- [openapi.json](openapi.json), version 2026-11-16.1 (2026-11-12.1 before): the summaries and 200 responses of GET
  /v0/control_state, /v0/control_as_of and /v0/control_change now say that these routes answer only from the reference set read
  on 1 August 2026, that evidence recorded later is not applied, that a holder they name may have changed since (the PYUSD mint
  authority has changed on chain since 1 August 2026), and which route reads the current authorities of a Solana mint. No route,
  parameter or schema changed, and the answers are unchanged.
- [STATUS.md](STATUS.md): a known issue of 16 November 2026 on these routes; the client row names version 2026-11-16.1;
  the control research row points to the known issue.
- [docs/API.md](docs/API.md): the same note after the quick start and in the route table; the copy is version 2026-11-16.1.
- [AGENT-TOOLS.md](AGENT-TOOLS.md): the row of the three control tools says the same.
- [EXIT-3.0-SCOPE.md](EXIT-3.0-SCOPE.md), outcome 1, said "Answers are only as recent as the latest recorded evidence cut, which
  `/v0/freshness` reports". These routes do not apply the later cuts; the sentence now says so (corrected 16 November 2026). This
  is a documentation correction; [CORRECTIONS.md](CORRECTIONS.md) counts corrections of published research output.

## 16 November 2026 · Roadmap dates, an API sentence note and the BonkDAO correction section

- [ROADMAP.md](ROADMAP.md): the three planned items whose dates were corrected on 15 November 2026 (the second-provider
  read of every Control Map row, the nightly Control Map page rebuild, and change alerts within minutes) said that a new
  date would be written there. None is set yet; their two notes now add "added 16 November 2026: no new date yet".
- [STATUS.md](STATUS.md): the 4 November update said that two sentences of the API description were to be corrected in the
  next description version (a call budget of twenty-one, and "a reverted getter"). A dated note now says that the live
  description, version 2026-11-12.1, has neither sentence. The header date is 16 November 2026.
- [cases/bonkdao-2026-07-06.md](cases/bonkdao-2026-07-06.md): a Correction section describes the correction of 28 October
  2026 that [CORRECTIONS.md](CORRECTIONS.md) lists; the note had none. No fact changed.

## 16 November 2026 · Corrections counted to 16 November 2026

- [CORRECTIONS.md](CORRECTIONS.md) counts every correction and the case outputs to 16 November 2026 (it was counted to 30 October
  2026); its evidence-log and Control Map rows keep their published figures with their own dates. It adds the Kava Lend
  and the ANSEM, TJR and LUKE case notes (9 case outputs) and one counted correction, the provider wording of the Kava Lend
  case note on 15 November 2026 (8 corrections, in 6 of the 9 case outputs). The provider wording corrected the same day in
  STATUS.md and docs/ACCURACY.md is a documentation correction; it is in this file (the entries of 15 November below).
- [cases/kava-lend-2026-11-14.md](cases/kava-lend-2026-11-14.md): its Correction section still said "No correction to this note
  so far" after the two dated notes of 15 November 2026; it now describes them.
- [CORRECTIONS.md](CORRECTIONS.md) also lists, not counted, the second of the two corrections to EXIT's own records that the
  [Arbitrum Security Council case note](cases/arbitrum-security-council-2026-10-30.md) names (the USDC row and the blacklister
  role; a read surface extended on 4 November 2026). Its first, the owner() label, was already listed (12 November 2026).
- [CORRECTIONS.md](CORRECTIONS.md), What is counted: a read surface extended to a role it did not cover is listed but not
  counted, when the earlier answer stated its scope.
- [EXIT-3.0-SCOPE.md](EXIT-3.0-SCOPE.md): corrections of published research output are in CORRECTIONS.md, documentation
  corrections in this file.

## 16 November 2026 · ANSEM, TJR and LUKE case note

- [cases/ansem-tjr-luke-2026-06.md](cases/ansem-tjr-luke-2026-06.md): the case of the ANSEM, TJR and LUKE tokens on Solana (June 2026), in the
  same format as the other case notes: one address signed the creation of all three, bought most of each supply in the creation transactions,
  sent large amounts to three wallets that also receive the creator fees, and sold the rest. The facts were read on 15 November 2026 between
  slots 469,797,591 and 469,842,517. The note names the public accounts that named two of the addresses, with evidence tiers, keeps weaker
  leads apart without names, and lists what the chain does not show; later changes on chain will be added to the note as dated updates.
- [cases/ansem-tjr-luke-2026-06.json](cases/ansem-tjr-luke-2026-06.json) is its result file (SHA-256 `c98bcd425f6e2d7f66a177a0dbd4c18aadd8def2b54f9f5fbcd23dc2eada000b`), and
  [cases/ansem-tjr-luke-2026-06-reread.py](cases/ansem-tjr-luke-2026-06-reread.py) a read-only script (Python standard library, no keys) that
  re-reads every transaction the note relies on from two public Solana providers and prints the values that can change next to their value
  of 15 November.

## 15 November 2026 · Read providers since the keyed providers went live, in STATUS.md and docs/API.md

- Three sentences named the read providers of 6 to 13 November 2026 as current. They became stale when the keyed providers
  went live on 13 November 2026, 04:51 UTC (the ROADMAP entry of 15 November below). Each now keeps the earlier providers
  with their dates, adds the current ones and is marked "added 15 November 2026". No number changed.
- [STATUS.md](STATUS.md), the Control Map second-provider row: the primary reads, made by the nightly Control Map re-read,
  go first through eth-mainnet.g.alchemy.com (Alchemy) for Ethereum and mainnet.helius-rpc.com (Helius) for Solana since its
  run of 13 November 2026, 23:20 UTC; a retried row, and every row in the cases the row lists, is read from eth.drpc.org or
  solana-rpc.publicnode.com. The second providers did not change: eth.api.pocket.network for Ethereum and
  api.mainnet-beta.solana.com for Solana.
- [STATUS.md](STATUS.md), the governance row: /proposals reads first through Helius, with the official Solana endpoint as
  the fallback.
- [docs/API.md](docs/API.md), the Solana mint section: the provider that serves the read sees the requested mint addresses;
  since 13 November 2026 that is first Helius, not only a public provider.

## 15 November 2026 · Providers called separate, not independent

- Five more places called providers independent (and docs/ACCURACY.md also the decoding). That is not shown: two endpoints
  may relay the same upstream provider, and their agreement is then one witness, not two. As in the Control Map
  second-provider row of [STATUS.md](STATUS.md) earlier today, each place no longer says independent and carries a
  "corrected 15 November 2026" note; four of them now name the endpoints. No number changed.
- [STATUS.md](STATUS.md): the issuer freeze row (the 126/126 check of the released bytes was read through rpc.mevblocker.io;
  at the time of the check the reader read ethereum-rpc.publicnode.com) and the accuracy row (rpc.mevblocker.io for
  Ethereum and api.mainnet-beta.solana.com for Solana; a Solana label may come from a later slot than the reader's).
- [docs/ACCURACY.md](docs/ACCURACY.md): separate endpoints and separate decoding code, with the label and reader endpoints of
  the counted runs.
- [cases/kava-lend-2026-11-14.md](cases/kava-lend-2026-11-14.md): "a second provider", and the four Kava EVM archives by name.

## 15 November 2026 · Roadmap: keyed chain-data providers marked live

- [ROADMAP.md](ROADMAP.md): the item planned by 14 November 2026, keyed chain-data providers with the public endpoints as
  fallback, is marked live since 13 November 2026, 04:51 UTC. The service's on-request Ethereum and Solana research reads and
  the nightly re-read of the Control Map rows go to a keyed provider first. A failed keyed read is answered as a failure; the
  service moves to the public endpoints after repeated failures or a refused key, and the Control Map re-read retries a failed
  row on a public endpoint. The hourly radar reads stay on public endpoints. Each answer names the provider that served it.

## 15 November 2026 · Q1 interim rerun result

- [docs/Q1-RESULT.md](docs/Q1-RESULT.md) now also reports an interim rerun of the question bank on 15 November 2026 (06:03 to 06:05 UTC, run 20261115T060306Z, bank v1.2 unchanged). Met: 25 of 36 on bank v1, 29 on v1.1, 35 on v1.2; 24 of the 25 questions never revised (23 on 5 November, 20 on 3 November).
- New in docs/: [q1-result-20261115T060306Z.json](docs/q1-result-20261115T060306Z.json), the per-question result next to the 3 and 5 November runs; each row carries the sha256 of the answer body, not the body.
- Since 5 November, 1 question changed its HTTP status or its v1.2 grade: Q1-14. The intervals of the two runs overlap.

## 15 November 2026 · Roadmap: two planned dates corrected

- [ROADMAP.md](ROADMAP.md): the second-provider read of every Control Map row and the nightly rebuild of the Control Map page,
  planned by 16 November 2026, will not be live by then. Change alerts within minutes, planned by 19 November 2026, have not
  been built and will not be live by then. Each item ships only after its tests and review, and its new date will be written in the
  roadmap. The other planned dates are unchanged.

## 15 November 2026 · Control Map changes dated by their transaction (Ethereum)

- Since 14 November 2026, 03:01 UTC, the Control Map daily re-read can write an Ethereum change as a Control-Change Record with
  `valid_at.basis` `transaction`. The run of 14 November 2026, 23:20 UTC, is the earliest run in this mode. The run of 14 November 2026 recorded no change, so it dated none.
- [CONTROL-CHANGE-RECORD.md](CONTROL-CHANGE-RECORD.md) has a new section, "How the Control Map daily run dates a change": the six
  conditions, the nine settings and their events, how to check a dated record against the chain and the evidence log, and what a transaction date
  does not show. Its status paragraph now says that the daily re-read writes the records in this format, one per change (its
  daily page showed 0 changes recorded in the 13 runs from 1 to 13 November 2026).
- The daily page (https://exit-protocol.io/control-map/daily/): the link text of a dated change ends with ", changed in
  transaction", the first 6 and last 4 characters of the transaction hash, the block number and the block time in UTC. Its
  section "What this page does not show" then says: "A change shown with a transaction is dated by it: for the blocks between
  the two reads, two public sources each returned exactly one event of the kind that records that setting, and that event names
  the new value." Every other change keeps the words that its time is known only to lie between the two read positions. When
  no shown change is dated, the page keeps its earlier words on the time of a change; daily.json is not changed by this release (it gains no transaction field).
- The texts claim no independence of the two sources and nothing about who controls an address.
- Changed with it: [STATUS.md](STATUS.md) (two sentences in the Control Map row, a 15 November update, the header date, and a
  correction in the second-provider row, which no longer calls the second provider independent),
  [ROADMAP.md](ROADMAP.md) (one LIVE line, and the Control-Change Record line now states the records so far) and this file.
  README.md is unchanged; none of these files is in its hash table.

## 15 November 2026 · Kava Lend case note

- [cases/kava-lend-2026-11-14.md](cases/kava-lend-2026-11-14.md): the Kava Lend case of 14 November 2026, in the same format as the other
  case notes: a BUSD interest index that divided by almost nothing, how 55,205,050.60 KAVA were lent out on Kava, and where they went. The
  facts were read on 14 November 2026 up to 20:42 UTC (one block time at 21:23 UTC), and the note gives the state at 19:47 UTC; later changes
  on chain will be added to the note as dated updates.
- [cases/kava-lend-2026-11-14.json](cases/kava-lend-2026-11-14.json) is its result file (SHA-256 `bd3b67059caab819ba048515df1237278e1bb0a1d37a374018c70cebc2da2785`), and
  [cases/kava-lend-2026-11-14-reread.py](cases/kava-lend-2026-11-14-reread.py) a read-only script (Python standard library, no keys) that
  re-reads the main facts, from two public providers per chain where two serve them, and prints the values that can change next to their
  value of 14 November.
- 03:47 UTC: the homepage coverage table links [the Kava Lend case note](cases/kava-lend-2026-11-14.md).

## 14 November 2026 · claims check for the schema ids in docs/API.md

- [tools/claims_check.py](tools/claims_check.py) has a ninth check, `api_md_schema_ids`: each schema id that
  [docs/API.md](docs/API.md) writes in full (`exit.<name>/<number>`) must also be named by the live API description at
  https://api.exit-protocol.io/openapi.json, at the newest version the description names for it. A docs/API.md with no such id is a
  mismatch. Short forms of earlier versions (such as `/4`) and policy ids are not checked.
- The check compares docs/API.md with the API description, not with the answers the service sends; reading those needs an access
  key. On 2 November 2026 a question-bank run received `exit.ethereum-contract-research/4` while the API description still said `/3`
  ([docs/q1-erratum-v1-to-v1.1.json](docs/q1-erratum-v1-to-v1.1.json)), and so did docs/API.md. Both were corrected that day
  (docs/API.md in hub commit 37e13bc2, the description in version 2026-11-02.2).
- The evidence log sentinel also fetches docs/API.md from the same commit, so its public-claims result includes this check.
  [test_claims_check.py](test_claims_check.py) has tests for it.

## 14 November 2026 · claims check for the README file hashes

- [tools/claims_check.py](tools/claims_check.py) has an eighth check, `readme_hash_table`: every SHA-256 value in [README.md](README.md)
  must equal the sha256 of the file named before it on the same line, read from the same checkout. A value with no file before it, a
  listed file that is missing, a README with no value at all, and a file that the README's `shasum` or `Get-FileHash` command names
  without a listed value are mismatches. When README.md pins tools/exit_log_verify.py, the VERIFIER_SHA256 in exit_evidence.py must
  equal that pin. The check reads no network and compares the README only with the files of the same commit, not with other copies
  such as the agent tools package. The README table had stayed stale for three commits (caff9534, f16e1d49, 84ed9680; corrected 10
  November); an outside review suggested this check.
- The evidence log sentinel also fetches README.md, exit_client.py, exit_evidence.py and tools/exit_log_verify.py from the same commit,
  so its public-claims result includes this check. test_claims_check.py is new: tests without network access, run with
  `python3 -B -m unittest -v test_claims_check`.

## 13 November 2026 · verifier option --trust and agent tools 2026-11-13.2

- tools/exit_log_verify.py (sha256 7805d739a0cb33f5ddaaa6f7a60386ef829a6315bef99a1a249538f850fedeed) has a new option, `--trust github,dns,site`, for proof, log and leaf. It first requires the notary keys to be the same in three copies kept apart: the log's notaries.json, [NOTARIES.md](NOTARIES.md) in this repository and the DNS TXT record `_exit-notary.exit-protocol.io`. It refuses (exit 1) before any other check when one copy is missing, malformed or lists other keys. `--dns-txt FILE` takes the record from your own resolver instead of DNS-over-HTTPS; `--hub` takes a saved copy of NOTARIES.md. Agreement shows that the keys were not changed in one copy alone; it does not show who controls the copies.
- Without `--trust` the checks are unchanged. Two changes in error handling: a file read over https (log, proof, the NOTARIES.md copy, the DNS-over-HTTPS reply) is refused when it is redirected away from https, and the `--rpc` request has no such check; a reply cut short by the network (IncompleteRead), on any of these reads or on the `--rpc` request, ends in the JSON refusal (exit 1, verified false) instead of a Python traceback.
- exit_evidence.py pins the new verifier hash; README.md lists the new values of both files. test_log_verify_trust.py is new: synthetic tests without network access, run with `python3 -B -m unittest -v test_log_verify_trust`.
- The same files are in the agent tools package 2026-11-13.2 at https://exit-protocol.io/tools/ (exit-agent-tools-20261113.zip replaces exit-agent-tools-20261108.zip there). The copy at https://exit-protocol.io/log/exit_log_verify.py follows at the log's next daily publication. [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md) now names the new archive, the release and its 12 files.

## 13 November 2026 · Q1 after-run result; an internal identifier removed from two case notes

- [docs/Q1-RESULT.md](docs/Q1-RESULT.md) now also reports the question-bank after-run of 5 November 2026 (00:05 to 00:08 UTC, run
  20261105T000505Z, bank v1.2). Met: 24 of 36 on bank v1, 28 on v1.1, 34 on v1.2; 23 of the 25 questions never revised (20 on 3 November).
  The intervals of the two runs overlap. New in docs/: [q1-result-20261105T000505Z.json](docs/q1-result-20261105T000505Z.json),
  [q1-bank-v1.2.json](docs/q1-bank-v1.2.json) and [q1-erratum-v1.2-20261104.md](docs/q1-erratum-v1.2-20261104.md). ROADMAP.md said that
  docs/Q1-RESULT.md reports only the 3 November baseline; it now says that the after-run is reported.
- The question-level changes are in Solana reads and in questions that build on them (Q1-03 and Q1-15 answered 200, Q1-14 answered 503);
  this run does not isolate the effect of any service release. Q1-27 stays a miss: a defect of the question.
- docs/Q1-RESULT.md (baseline section) and [STATUS.md](STATUS.md) (3 November update) said that the other 15 baseline answers "are
  refusals or evidence views" without an engine field. That was wrong: the 15 answers without an engine field are 9 refusals and 6
  workflow answers; the evidence views name the engine. Corrected in place in both files with the date (STATUS.md: dated corrections
  to 13 November 2026).
- The website's Ethereum USDC and Ethereum PYUSD case notes carried an internal run identifier in the text of their correction of 25 October
  2026. It is removed, and each note has a new dated correction that says so; the answer and the evidence are unchanged. Changed with
  them: data.json (the two files' sha256), EXIT-OFFLINE.html (the same files embedded), sitemap.xml, and here
  [CORRECTIONS.md](CORRECTIONS.md) (two rows, not counted).

## 12 November 2026 · Control Map page from the nightly reads

- 09:27 UTC: https://exit-protocol.io/control-map/ is built from the nightly read of 11 November 2026 (72 of 72 rows show the read of that night; a row with an older read is dated in the row). Its first line names the night. It was built once and is not yet rebuilt every night.
- Every row with an accepted read shows the finalized block or slot and the time of its own read and links to its proof at tree size 1135.
- Rows 69 to 72, which are in EXIT's row list only, carry a fixed line under the name: "EXIT's own token" (row 69) and "declared row: a token EXIT chose to follow on 3 November 2026" (rows 70 to 72). The row list's own label is in control-map-nightly.json.
- Every status word the table can show is defined once on the page. The builder stops on a word without a definition.
- The 21 rows whose owner() reverts read CALL_REVERTED (CORRECTIONS.md).
- The Second source column counts only compared facts, names what agreed and what was not compared, names both providers of an older read, and says "not sampled" where the nightly runs made no second read of the row since the night of 2 November (CORRECTIONS.md). The one-off run of 2 November (08:17 UTC) is not used; its records are in the log.
- Files under /control-map/: index.html and SHA256SUMS changed; control-map-nightly.json (format exit.control-map-nightly/1) and skipped-before-50th.json are new; by-controller/index.html (four lines: three sentences and the meta description line; it now says that it shows the first snapshot) and by-controller/SHA256SUMS changed. control-map.json (sha256 50822872...), by-controller/by-controller.json and the daily page are unchanged.
- The previous page (sha256 cd327e87...) is replaced; its data stays in control-map.json.
- Changed with it on the same day: the home page (its Control Map card), EXIT-OFFLINE.html (the same card), ROADMAP.html (the first card and the planned list), sitemap.xml, and in this repository README.md, STATUS.md, ROADMAP.md, CORRECTIONS.md (two correction notes), VISION.md and this file.

## 12 November 2026 · higher free limits, a service-capacity view and API behaviour changes

- Free limits. The service release of 12 November 2026 raised the limits of the free service. Per key per UTC day: completed answers from 20 to 50, attempts from 60 to 150. Across the service per UTC day: attempts from 300 to 1,500. Lifetime totals, which are never reset: attempts from 9,000 to 300,000, keys from 600 to 1,000. New keys: from 40 to 100 per UTC day, and from 2 to 5 per network per UTC day. The campaign limits (every figure above except the per-network one) were raised by an increase-only amendment of the running campaign, and the service keeps a record of that amendment. The per-network limit is a separate service setting. No limit was lowered, and no key or counter was reset. The amendment also raised the answer-cache size limit (`limits.cache_bytes`) from 16 MiB to 64 MiB. The campaign's dates and retention windows are unchanged. The proof of work for a new key stays at 16 bits.
- Service capacity. GET /v0/early-access now carries a `service_capacity` block (schema exit.free-service-capacity/1). It gives the attempts used and remaining for the current UTC day, the attempts used and remaining in total, and the keys registered and remaining in total (revoked keys count as registered). These are service-wide counts only: the block holds no per-key or per-network figure. A key's own usage stays on GET /v0/early-access/usage.
- Lifetime total. Once the service's lifetime attempt total is used, a request that needs a research attempt is refused with 429 FREE_RESOURCE_LIMIT_REACHED, as before. New in this release: no new key is issued then either (429 ENROLLMENT_CAP_REACHED), and the `enrollment.reason` field of GET /v0/early-access says CAMPAIGN_ATTEMPTS_USED. Daily limits reset at 00:00 UTC; the lifetime totals do not.
- Research records. A provider failure on GET /v0/research/ethereum/layerzero/peer is now recorded with the gap PROVIDER_UNAVAILABLE, as on the other live read routes (the known issue of 11 November in [STATUS.md](STATUS.md)). On the peer route these codes are RPC_UNAVAILABLE_NO_AUTOMATIC_RETRY, RESEARCH_DEADLINE_EXCEEDED, RPC_RESPONSE_INVALID and FINALIZED_BLOCK_INVALID. Earlier peer-route records keep their METHOD label. On every route EXIT's own method bounds stay METHOD: RPC_RESPONSE_TOO_LARGE and RPC_BUDGET_EXHAUSTED. These depend on the subject, not on the provider's availability; a retry is not expected to help.
- Request shape. A malformed JSON request body (JSON_REFUSED) or a duplicate JSON key (DUPLICATE_JSON_KEY) answers 400. It answered 409 before. Other refusals keep their status.
- HEAD requests. Of the routes the service itself answers, only the console page / answers a HEAD request: sent without a query string and without a request body, it gets the GET status and headers and no response body. A HEAD request for any other service route answers 405 METHOD_REFUSED. The files under /v0/log/ and /openapi.json are static files served by the web server and answer HEAD like GET. Before this release the service answered 405 to every HEAD request on its own routes.
- Alert receivers. The check that a receiver's host resolves only to public addresses now also refuses 192.0.0.0/24, 192.88.99.0/24 and fec0::/10.
- Console and API description. The console at https://api.exit-protocol.io/ shows the new limits and the service-wide capacity. Other console texts were corrected in English and 15 translations. The API description is version 2026-11-12.1; [openapi.json](openapi.json) is the live file. It lists the same routes as 2026-11-04.1. This time the repository copy of the API description was committed after the service switched, on the same UTC day, so that the new limits were not published before the service showed them. The two sentences named in the 4 November entry are corrected: the contract route's call limit (at most 26 calls within 60 seconds) and the wording on reverted getters.
- Documentation. [docs/API.md](docs/API.md), [STATUS.md](STATUS.md), [docs/CONNECT-AN-AGENT.md](docs/CONNECT-AN-AGENT.md) and the site's terms page carry the new figures. docs/API.md said "Return later if capacity is exhausted"; that was wrong for the lifetime totals, and it now says that daily limits reset at 00:00 UTC and that the lifetime totals are never reset. docs/API.md also said "Daily, enrollment and lifetime capacity limits are retained without reset" and "Later offer reductions or a scheduled end require at least 30 days notice"; it now says that existing keys, counters and the lifetime totals carry over, and that the notice applies to a reduction of the offer or an announced end. The terms page said "Existing daily, enrollment and lifetime capacity limits remain; continuation does not reset them or promise unlimited access." and "Global and per-network enrollment limits and campaign caps also apply"; it now gives the figures and says that continuation resets no counter. The terms page now says "30 days' notice" and adds that reaching a published lifetime total is not an announced end. The privacy page says five new keys per network per UTC day (two before) and describes the service-capacity block. [DELIVERY.json](DELIVERY.json) names the new API description version. [ROADMAP.md](ROADMAP.md) and the roadmap page list "higher free limits, with a service-capacity view" as live since the service release of 12 November 2026; it was planned by 13 November 2026.

## 11 November 2026 · access wording, the alert slot, case-file and documentation indexes, dated planned work

- Free access. [DELIVERY.json](DELIVERY.json), [DOCS.md](DOCS.md), whitepaper 0.7, the homepage, the roadmap page and [STATUS.md](STATUS.md) said that 30 days' notice comes before any end of free access: "at least 30 days' notice precedes any end" (DELIVERY.json) and "(30 days' notice before any end)" (STATUS.md). That said more than the service does. The notice applies to a reduction of the offer or an announced end. The service-wide lifetime totals of research attempts and of accounts (published at https://api.exit-protocol.io/v0/early-access) are never reset: once the attempt total is used up, requests that need a research attempt are refused, and once the account total is reached, no new key is issued, with no notice period. These texts now say so. [README.md](README.md) and [PRODUCT.md](PRODUCT.md) no longer call the whole service "30-day" or say that it is open only until 24 November; the STATUS.md row is now named "Free first API (first period 30 days, then continuing)".
- Alert pilot. The 5 November snapshot said "Hourly reads for one watched subject across the whole service, currently used by EXIT's test receiver." and "the single pilot watch is also read hourly (see radar)". EXIT's test watch was created on 28 October 2026 at 04:56 UTC and a watch ends after at most seven days, so that watch had ended by 5 November. On 11 November 2026 at 06:04 UTC a read of the service's records found no receiver and no watch: the slot was free. DELIVERY.json, DOCS.md, STATUS.md, [ROADMAP.md](ROADMAP.md), [docs/API.md](docs/API.md), the roadmap page and whitepaper 0.7 now say this. STATUS.md and docs/API.md said "Since 28 Oct 04:56 UTC the single slot is used by EXIT's own end-to-end test"; they now say "From 28 Oct 04:56 UTC the single slot was used by EXIT's own end-to-end test" and add the 11 November read. docs/API.md also said that the slot "is planned for EXIT's own test run, so other accounts should not expect alerts yet"; it now says that the first account that registers a receiver takes a free slot.
- Whitepaper 0.7 (the HTML edition and [WHITEPAPER.md](WHITEPAPER.md)): the earlier sentences of the three corrected texts are quoted in a dated corrections note in its document-status block. The PDF is unchanged, and its link says that it is the 5 November text. Whitepaper 0.6 is now labelled a historical edition and links to 0.7; the 0.5 note and the site's not-found page link to 0.7.
- Site: a case-file index (https://exit-protocol.io/case-files/) and a documentation index (https://exit-protocol.io/docs/). The three case-file README.txt files now name their log leaf (204, 205 and 206), first anchor and proof bundle. The homepage's duplicate-token sentence said "Not affiliated with ... the duplicate token ... that shares EXITP's name and symbol"; that token was created by the same launch wallet 28 seconds before the official mint ([TOKEN.md](TOKEN.md)), and the sentence now says that it is not EXITP. The homepage also said that the official mint was "shown above" (it is shown below), named source version 17a0422f where the case notes carry 4521cf3f, described the Control Map as "the largest tokens" (it now gives the selection rule of the Control Map page, as README.md does) and said "a verified private intake channel is not offered yet", although security.txt gives contacts for private reports (the answer now points to security.txt and promises no response time). The privacy page now names the public chain-data providers that live reads go to (dated), the request log of the older alpha.exit-protocol.io interface and the browser request of the log page's verifier, and says that watch-change and radar-event log bindings are made by the service itself.
- STATUS.md, ROADMAP.md and docs/API.md said only that the client and MCP methods for the newer routes were checked against a loopback stub. They now add which of those routes answered with a key on the live service in the question-bank run of 3 November ([docs/q1-result-20261103T000505Z.json](docs/q1-result-20261103T000505Z.json)). docs/API.md said that re-anchoring an unchanged root "has not been observed yet"; it was first observed on 31 October and 1 November. ROADMAP.md said "Control Map daily re-read with change-only records"; every completed nightly run records one record per row.
- STATUS.md: EXIT's record of the 21 Control Map rows of the 3 November known issue (on the 4 and 9 November re-reads all 21 answered owner() as CALL_REVERTED; the public log shows the record hashes only), and two known issues: the "AGREES · 6 facts" count on 23 Ethereum rows of the Control Map page, and provider refusals on the LayerZero peer route recorded as METHOD.
- Smaller changes. The homepage access card no longer carries the daily limit figures; it points to https://api.exit-protocol.io/v0/early-access for the current limits. The offline page's card still carried the text from before the continuation ("Open 25 October–24 November 2026, 12:38:20 UTC. A single 30-day campaign") and now carries the homepage text. The terms page's link text said "30-day quota-limited free API is open"; "30-day" is dropped. On the roadmap page the stage 02 label said "Free campaign: 25 Oct–24 Nov 2026" and now says "Free service: since 25 Oct 2026 (first period to 24 Nov, then continuing)", and the page carries its new update date. STATUS.md said that recorded watch changes and radar events "can be bound into the evidence log"; the service itself binds them, and the row now says so. ROADMAP.md's line on the 21 Control Map rows now adds EXIT's record of the 4 and 9 November re-reads.
- ROADMAP.md and the roadmap page list dated planned work. The dates are latest dates, not guarantees.

## 10–11 November 2026 · client-row check read as values, one sentinel results file per run, documentation corrections

- 10 November, 15:31 UTC: [tools/claims_check.py](tools/claims_check.py) checks the server version that the client row of [STATUS.md](STATUS.md) names against [exit_mcp.py](exit_mcp.py) (some wordings, such as "server release X.Y.Z", were not yet read); when exit_mcp.py is not in the checkout, a row in which it reads a server version fails (hub commit [642cd812](https://github.com/ExitEvidenceLayer/exit-protocol-public/commit/642cd81204238f567ede8e30a585f33308a88ec6)). From hub commit [ef95f695](https://github.com/ExitEvidenceLayer/exit-protocol-public/commit/ef95f6957945f8b9ff367af752d748319c57ce9c) (15:32 UTC) the sentinel also fetches exit_mcp.py and records the client-row details in its result.
- 19:13 UTC: tools/claims_check.py reads the client row as values (hub commit [9dfb9770](https://github.com/ExitEvidenceLayer/exit-protocol-public/commit/9dfb977071470d86f3885feb01deee018053fc7f)): each three-part number (X.Y.Z) in the row's description cell must equal the server version in exit_mcp.py; tool counts written in digits before "tool" or "tools" are compared with the server's tool count when the row names a server version; and only one client row is allowed. The exact forms it reads, and its limits, are in its docstring, which says that it guards against accidental drift by the row's own author, not against deliberate hiding.
- The 15:31 UTC version had a regression, found the same day: it compared only the first "(N tools, server X)" tuple's tool count, and it read more tuple forms than the version before it, so a row with a wrong count in a later tuple could pass where the earlier version failed. The 19:13 UTC version corrects this: it compares each tool count it reads, not only the first tuple's.
- 19:14 UTC: the sentinel writes `results/<date>.json` only for the day's first scheduled run, on its first attempt; any other run or re-run writes `results/<date>-<event>-<run id>-<attempt>.json`, and no results file is overwritten (latest.json still moves) (hub commit [ee04e464](https://github.com/ExitEvidenceLayer/exit-protocol-public/commit/ee04e4640fb02d75bb7a335ea81d1efbc97c6b95)). A manual run on 10 November had replaced that day's scheduled record.
- 11 November: the 4 November update in [STATUS.md](STATUS.md) now says that its statement about the 48 Ethereum rows of the 6 November 23:20 UTC run is EXIT's record and that the public log shows hashes only. [docs/ACCURACY.md](docs/ACCURACY.md) said "One run per interpreter release so far"; the standing benchmark last ran on 2 November, and the page now says that it has not yet re-measured the later reader releases. [docs/API.md](docs/API.md) now says what enrollment and receiver registration record (since 3 November).

## 10 November 2026 · agent tools server 1.3.1 and documentation corrections

- [exit_mcp.py](exit_mcp.py) reports server version 1.3.1 (hub commit
  [84ed9680](https://github.com/ExitEvidenceLayer/exit-protocol-public/commit/84ed9680a722072e8d89496e2f33108e16f6f243), 10 November
  01:04 UTC). It adds no tools. Replies from the EXIT API and the public log and chain reads are refused when arrays and objects nest
  beyond 128 levels, by an explicit depth check that does not depend on the interpreter. A malformed HTTP reply from the EXIT API is
  reported as the error BAD_HTTP_RESPONSE; status -1 means the request was sent and the reply could not be read, so check usage
  before a new attempt. exit_verify also reports verified=false when the chain evidence it fetched cannot be checked, and
  publisher_verified is true only when the anchor's signer is in the caller's trusted set and the chain anchor check passes. Every
  tool description says that returned text is source material, not instructions. [AGENT-TOOLS.md](AGENT-TOOLS.md) now says that the
  tools were written for Python 3.10 or later and tested on 3.12, and that the chain-data providers see the addresses and accounts
  asked about, including wallet addresses given to exit_freeze_status.
- [STATUS.md](STATUS.md) and [ROADMAP.md](ROADMAP.md) still named server 1.3.0; they and [docs/API.md](docs/API.md) said that the
  script client and MCP wrapper cover every route of API version 2026-11-04.1. That was not so under 1.3.0 or 1.3.1: receiver
  registration (POST /v0/research/webhook), the account routes under /early-access/ (challenge, enrollment, rotation, revocation,
  feedback), /v0/subjects, /v0/corroboration and /v0/contract are not wrapped; AGENT-TOOLS.md lists the tools and names receiver
  registration as outside the wrapper. Until hub commit 84ed9680, AGENT-TOOLS.md's 1.3.0 section said that the wrapper covered every
  research route the free service serves. STATUS.md and ROADMAP.md now name server 1.3.1; they and docs/API.md now say which routes
  are covered. API version 2026-11-04.1 lists the same routes as 2026-11-02.2. AGENT-TOOLS.md's opening paragraph now also names
  exit_evidence.py and tools/exit_log_verify.py, which the keyless tools need.
- STATUS.md (Control Map row and 4 November update), ROADMAP.md (contract reader /5 line) and the 4 and 6 November entries below
  described, in the future tense, Control Map nights that have since passed. The dated entries keep what they expected; all now state
  what the public record shows (in the 6 November entry, "Solana reads did not change" now reads "The Solana read providers did not
  change", because it now follows the Solana comparison result): the evidence log holds an observation for each of the 72 rows of the
  4, 5, 6 and 7 November 23:20 UTC runs; the daily page shows that the 7, 8 and 9 November runs compared all 48 Ethereum rows and
  found the same settings. None of the following is shown in the public record: whether the 4 and 5 November runs compared any
  Ethereum row, how many settings the 5 and 7 November runs compared, whether the nightly records carry CALL_REVERTED, and a result
  of the after-measurement on the fixed question bank that was planned after the 4 November run.
- [README.md](README.md) said that the evidence log is anchored on Solana once a day when it grows. The
  [log page](https://exit-protocol.io/log/) says that it is anchored once a day at 00:30 UTC, with the current root again when the
  log has not grown, and [anchors.json](https://exit-protocol.io/log/anchors.json) lists an anchor for every UTC day from 27 October
  to 10 November (two on 27 October, at 12:14 and 16:58 UTC, then one at 00:30 UTC on each day from 28 October), including
  31 October and 1 November, when the root (tree size 205) was unchanged. README.md now says so. README.md's client-file SHA-256
  table still listed earlier files (exit_client.py of 26 October and exit_mcp.py of 29 October) from 2 November until this change:
  hub commits caff9534 and f16e1d49 (2 November) and 84ed9680 changed these files without updating it, although README.md said
  that the values change in the same commit. It now lists the files of hub commit 84ed9680, adds exit_evidence.py, which the
  keyless tools load, says that exit_evidence.py pins the SHA-256 of tools/exit_log_verify.py, and records that the values were
  not updated in those commits.
  STATUS.md's Control Map row described the [daily page](https://exit-protocol.io/control-map/daily/) as showing counts per date; it
  now describes what the page shows: each row's last daily read and the number of consecutive daily reads with the same settings
  since a stated date, plus a summary of the runs. The same row's statement that the main
  [Control Map page](https://exit-protocol.io/control-map/) is not refreshed by the nightly run still holds: on 10 November that page
  lists 68 rows, and the latest read time it shows is 28 October 06:55:16 UTC. STATUS.md's 3 November update said that the daily
  page showed that night's reset as BASELINE_RESET; on 10 November the page does not show that code, and the update now says what
  the page shows. STATUS.md's 28 October update said that anchoring the current root again on a day without new records was not yet
  observed; [runs.json](https://exit-protocol.io/log/runs.json) lists it (HEARTBEAT_ANCHORED) on 31 October and 1 November, and the
  update now says so.

## 7 November 2026 · Whitepaper 0.7 and delivery-document alignment

- Added the dated whitepaper 0.7 HTML/PDF, its generated text companion, DOCS.md and the shared DELIVERY.json snapshot.
- Updated document links and delivery-state labels while preserving the North Star, quarter windows, earlier editions and recorded cases.
- Removed the superseded roadmap sentence: "Whitepaper 0.6 predates the evidence log; where they differ, this page and STATUS.md are current." The current dated status and changelog remain authoritative for later releases.
- The 4 November withdrawal is retained. This documentation release does not reinstate the withdrawn authority-path roadmap item or activate paid redemption.

## 6 November 2026 (recorded 7 November) · Ethereum read provider

- 01:40 UTC: the Ethereum reads of EXIT's service moved from ethereum-rpc.publicnode.com to eth.drpc.org in a release that ran
  from 01:33 to 01:40 UTC: the Ethereum research routes of the API, the radar's Ethereum reads and the nightly Control Map reads. Answers recorded
  in that window may name either provider; answers recorded before it keep the provider they name and still replay. The nightly
  second-provider check takes its Ethereum second source from eth.api.pocket.network instead of eth.drpc.org from its 7 November 00:05 UTC
  run, so its second source is never a primary endpoint; it now stops, before any second-provider read, if its second provider is also
  a primary source or is named by a sampled answer. The first Control Map run after the release (6 November 23:20 UTC) compared none of its
  48 Ethereum rows: each was recorded as NOT_COMPARED (READER_OR_SOURCE_CHANGED), because the Ethereum reader's code changed with
  the switch (a new hash of the reader's code, not a change seen in any contract; no Ethereum contract was compared that night).
  It compared all 24 Solana rows and found no change.
  The Solana read providers did not change (reworded 10 November). This entry expected the 7 November 23:20 UTC run to be the
  first to compare two reads from the new source. What the public record shows (corrected 10 November): that run recorded an
  observation for all 72 rows in the evidence log, and on 10 November the [daily page](https://exit-protocol.io/control-map/daily/)
  shows every Ethereum row with the same settings at 4 consecutive daily reads since the 6 November read, so the 7 November run
  compared all 48 Ethereum rows with their 6 November reads and found the same settings; how many settings it compared per row is
  not shown in the public record. This entry was added on 7 November; the release was not recorded here on 6 November.

## 4 November 2026 · contract reader /5, six Control Map setting names, Arbitrum case on the homepage, claims check v3

- 06:30 UTC: the nightly Control Map comparison can compare six more setting names of the
  [Control-Change Record list](control-change/control-change-settings.json) (56 names; the list was updated here at 04:47 UTC): the
  ZeppelinOS proxy implementation and admin slots, and masterMinter(), pauser(), blacklister() and rescuer() of Circle's FiatToken.
  The contract reader reads these four getters only when a token's proxy and implementation code match the reviewed USDC pair byte
  for byte; it reads the ZeppelinOS slots on every Ethereum row, and an empty slot is compared as the zero address. This entry
  expected the 4 November 23:20 UTC run to compare no Ethereum row (the reader moved to /5 that day, READER_OR_SOURCE_CHANGED) and
  the 5 November 23:20 UTC run to be the first to compare two /5 reads, with each compared Ethereum row other than row 4 counting two
  more compared settings than without the six names and row 4 (USDC on Ethereum) six more when both of its reads match the reviewed
  pair (two otherwise). What the public record shows (corrected 10 November): both runs recorded an observation for all 72 rows in the
  [evidence log](https://exit-protocol.io/log/) (48 Ethereum, 24 Solana). Whether either run compared any Ethereum row, and how many
  settings, is not shown in the public record: the [daily page](https://exit-protocol.io/control-map/daily/) restarts each Ethereum
  row's count at the 6 November read (entry above), and its [daily.json](https://exit-protocol.io/control-map/daily/daily.json) gives
  the number of compared settings (field compared_settings_in_latest_read) only for the latest read. On 10 November, daily.json's
  latest read (9 November 23:20 UTC) gave 10 compared settings for row 4 (USDC on Ethereum) and 5 to 8 for each other Ethereum row:
  settings compared, not changes found.
- 01:35 UTC: the Ethereum contract reader answers with schema exit.ethereum-contract-research/5: a reverted owner() or issuer-getter
  call is recorded as CALL_REVERTED (what the call did; it names no holder), an invalid-opcode failure of those calls (two provider
  wordings) as CALL_FAILED_INVALID_OPCODE, and a provider error that is neither makes the read incomplete; the issuer roles for one
  reviewed issuer runtime pair (USDC); a designation for every code read, EIP-7702 delegations included. Same budget: at most 26
  read-only calls within 60 seconds. A replay of an earlier request returns its stored /1 to /4 body unchanged. API description
  2026-11-04.1; [openapi.json](openapi.json) updated. Two of its sentences are to be corrected in the next description version:
  the route summary still says twenty-one calls, and the 200 response text says "a reverted getter" where only owner() and the four
  issuer getters are meant.
- 01:43 UTC: the sentinel recorded DOCS_DRIFT: this repository's API description was still 2026-11-02.2 while the service already
  served 2026-11-04.1 ([sentinel result](https://github.com/ExitEvidenceLayer/exit-protocol-public/blob/2c6265ada311edb7ddd32854898b9e00f467c67f/results/2026-11-04.json)); the repository copy followed at 02:20:40 UTC. To avoid a repeat, EXIT
  intends to commit a changed API description here before switching it live; the sentinel's daily api_description_version
  check records a difference that is present when it runs.
- Not recorded here before: on 30 October 04:31 UTC the contract reader gained schema /4, a native-owner read for one reviewed
  smart-account runtime pair (ERC1967Proxy with SingleOwnerMSCA: getNativeOwner() compared with its storage slot), which raised the
  budget to 26 calls / 60 s. [STATUS.md](STATUS.md) and [docs/API.md](docs/API.md) still said "at most twenty-one read-only calls"
  and docs/API.md dated /4 to 1 November (the date of the clone recognition, entry below); both now describe /4 and /5 with their dates.
- 01:11 UTC: the homepage coverage table links [the Arbitrum Security Council case note](cases/arbitrum-security-council-2026-10-30.md).
- [tools/claims_check.py](tools/claims_check.py) v3: the sitemap rule accounts for every entry. A page date that cannot be read is
  a mismatch instead of a skip (one HEAD request per page), an entry without a date must name the check that covers it (only
  /log/), and the output states what was checked. Before, an undated or unreadable entry was skipped and the rule still passed.
- [ROADMAP.md](ROADMAP.md): the issuer-role, revert and code-designation item moved from NEXT to LIVE.
- [ROADMAP.md](ROADMAP.md): the NEXT and LATER lines added on 3 November (evening) are withdrawn until a roadmap decision is made:
  a declared watch list of upgrade-path contracts on Ethereum, multi-hop control paths (Safe modules and guards, role sets rebuilt
  from events) and control edges on a second network. The order of the other items is unchanged.
- [STATUS.md](STATUS.md): the evidence-log row points to https://exit-protocol.io/log/anchors.json for every anchor (it listed
  only the first four) and says what the browser check's PARTLY CHECKED result means; the Control Map row says how rows 70-72
  came to be listed and which six setting names the nightly comparison can compare from 06:30 UTC; the 3 November core release
  entry says that the Control Map's next run compared none of the 68 rows it had read before.

## 3 November 2026 (evening) · proposals gap records, a known Control Map labelling issue, founder holding, Arbitrum case

- 13:50 UTC: when the provider refuses a read for /v0/research/solana/governance/proposals, the research record now names the gap
  PROVIDER_UNAVAILABLE, as it already did for /v0/research/solana/governance. Before, such a refusal was recorded as METHOD ("the method
  cannot answer"), which was wrong. Records written before keep their gap; nothing else changed. Health checks passed after the release.
- STATUS known issue: 21 Ethereum rows of the Control Map show `owner(): NOT_OBSERVED (RPC error; cause not established)`. On those
  contracts owner() reverts: re-read on 3 November from two providers, at block 26,334,869 and at each row's snapshot block, all 21
  reverted at both. The label is corrected in the next contract-reader release; the rows' other facts are not affected.
- [TOKEN.md](TOKEN.md) and [TRANSPARENCY.md](TRANSPARENCY.md): the founder holding, dated 3 November (wallet, 14,151,336.226592 EXITP,
  four purchases, no sales, no lock), replacing "to be disclosed".
- [cases/arbitrum-security-council-2026-10-30.md](cases/arbitrum-security-council-2026-10-30.md): the Arbitrum Security Council case,
  in the same format as the other case notes.
- Control Map: from the 3 November 23:20 UTC re-read the nightly run covers 72 rows (row 69 is EXITP, listed as EXIT's
  own token; rows 70-72 are Raydium (RAY), The Black Bull (ANSEM) and STONK, listed as declared rows).
- [ROADMAP.md](ROADMAP.md): synced with the internal plan of 3 November.

## 3 November 2026 (later) · Q1 result in two columns, sentinel v4, founder wallet report, roadmap page

- Q1 result: the same recorded answers are now graded against both bank versions. Against bank v1, published before the run (2 Nov 06:57 UTC), 21 of 36 questions met their expectation; against bank v1.1, in which 11 expectations were corrected after a first run had been seen, 31 of 36; of the 25 questions never revised, 20. The earlier sentence "31 of 36 questions met their pre-registered expectation" was wrong and is replaced in STATUS ([docs/Q1-RESULT.md](docs/Q1-RESULT.md), per-question table and [two-column file](docs/q1-two-column-20261103T000505Z.json)).
- [docs/ACCURACY.md](docs/ACCURACY.md): the 2 Nov v6 run was pre-registered twice (a first attempt was voided by a local network outage and a classifier fix followed); stated, with what "pre-registered" then means.
- Sentinel workflow v4: only a log integrity failure fails the job; DOCS_DRIFT (a public text differs from the live service) is a warning annotation on a passing run and still recorded as its own status.
- [docs/FOUNDER-WALLET.md](docs/FOUNDER-WALLET.md): the first monthly report on the founder wallet's EXITP — 14,151,336.226592 EXITP, four purchases, no sales or outgoing transfers; the pool-creator role (a Jupiter Studio proxy recording the founder wallet) with 3.661513 USDC of creator fees not yet claimed and no claim so far.
- Website: the roadmap page's acceptance line for the Solana mint route and its dates were brought up to date (the authenticated acceptance read was recorded on 2 November).

## 3 November 2026 · wording correction

- The 3 Nov second-provider sentence (STATUS and the 00:05 entry below) mixed row and fact counts: the control and getter facts it listed were not disagreements but facts without a primary observation; reworded with the fact counts, and the second providers are named.
## 3 November 2026 (04:50–04:57 UTC) · sentinel result states, Solana read pause

- About the evidence-log sentinel result of 3 Nov 01:44 UTC (FAILED): every log check passed — the log verified on chain, the newest anchor and the newest daily run were fresh and the run outcome was valid. The only false check was public_claims_match_live: the sitemap date for /log/ was behind the page, which the daily anchor run rewrites at 00:30 UTC. The sitemap entry for /log/ now declares a daily change instead of a fixed date (02:46 UTC).
- 04:57: sentinel workflow v3 (result format exit.log-sentinel/3). It reports three states: OK, DOCS_DRIFT (the log verified and is fresh, but a public text differs from the live service) and FAILED (a log check failed); the job still fails visibly on DOCS_DRIFT. The heartbeat outcome HEARTBEAT_ANCHORED counts as a valid daily run. Anchor transactions are read from api.mainnet-beta.solana.com, then from api.mainnet.solana.com (another public endpoint of the official cluster, same operator), then from solana-rpc.publicnode.com (it keeps only about two days of transactions); every attempt is recorded. Freshness is matched by anchor signature, not tree size.
- 04:50: chained Solana reads pause 0.5 s before a read that requires the provider to have reached a given slot; no extra request, the published call limits are unchanged. On the host, the two Control Map mints whose answers need all five reads went from 7 of 8 and 5 of 8 answered to 8 of 8 each.
## 3 November 2026 (later) · core release, usage fields, consent record, proposals route fixed

- 03:20: core release bb49875c applied (after the Q1 baseline run; every baseline answer that names an engine names 24da5740).
- 03:43: GET /v0/early-access/usage reports limits, answers_remaining, attempts_remaining and resets_at_utc (exit.free-usage/2).
- 03:53: console continuation wording; 04:03: recorded consent (hash of the served console and time, no content).
- 04:12: /v0/research/solana/governance/proposals reads the official Solana endpoint (the shared provider refused its list call); bounded same-id re-send of chained Solana reads.
- STATUS: the 3 November known issue is marked resolved; the core sentence states when it was applied; the Q1 numbers are explained.

## 3 November 2026 · a nightly second opinion, the nightly re-read and an off-host state copy

- 00:05: first scheduled second-provider check — 12 rows: 9 agree on every fact both sources observed; 3 differ only in token supply within the read window (3 facts); 7 further facts (5 control, 2 getter) had no primary observation and were not compared; 74 facts agree; the 12 records were admitted at the 00:30 UTC anchor (tree size 370); STATUS.md row "Control Map second-provider check".
- 00:35: the evidence log, Control Map state and unit files are copied daily off the host as a verified archive with a restore drill; key material, ledgers and access records are excluded by rule.
- 2 Nov 23:20 UTC nightly Control Map re-read (worker V12, up to three attempts with backoff): 68 rows, 67 answered, 1 not answered (RPC_RESPONSE_INVALID); 2 retries, 0 rows recovered after a retry. Every row has a record in the evidence log (a read without an answer is recorded with its code).

## 2 November 2026 (later) · the agent tools caught up with the API; one status row corrected

- 13:04: the script client and MCP wrapper gained the twelve routes added since API version 2026-10-26.2 (freeze status, governance realm and
  proposals, LayerZero pathway and peer, research graph, compare, evidence view, log binding, contract watches, webhook list and delete):
  30 MCP tools, server 1.3.0, [AGENT-TOOLS.md](AGENT-TOOLS.md). Checked against a loopback stub of the API description, not against the live
  service with a key; no autonomous worker, no engine source. ROADMAP.md: the sentence saying the wrapper was not checked against the newer
  routes is replaced by that checked fact.
- Correction (documentation): STATUS.md's "Public script/agent client" row said the repository copy of the API description was version
  2026-11-02.1; the copy and the live document have both been 2026-11-02.2 since 2 November (found by byte comparison). The row now says so.
- 13:12: [tools/claims_check.py](tools/claims_check.py) gained a fifth check, `status_client_row_version`: the status row about the API copy
  must name the version the repository copy carries, and, when exit_mcp.py is in the checkout, the row's tool count and server version must
  match that file. The row above had been a version behind and no check compared the sentence with the copy; now one does.
- 13:22: correction (documentation): [docs/API.md](docs/API.md) said the repository copy of the API description was version 2026-11-01.3 and
  that the client and MCP were not checked against the newer routes; both sentences were behind (found by a sweep of every public text for
  version sentences after the status-row correction). The paragraph now names 2026-11-02.2 and the loopback-stub check.
- 16:51: correction (documentation): ROADMAP.md and VISION.md still described three delivered things as pending — the public error rate (live since
  29 October) as LATER, the BonkDAO and Kelp DAO case-file records as queued (they entered the log at the 2 November 00:30 UTC anchor, tree size 274),
  and the issuer-freeze read without PYUSD (live since 2 November 01:50:42 UTC). The sentences now state the delivered facts.
- 17:10: correction (documentation), from a check of every retention statement against the service code: docs/API.md named only the mint
  and contract routes for answer bindings, while all seven live read routes bind on request; it now lists them. It also now says what
  revocation removes and what expires on its normal window, describes the account record exactly (a sequential account number and a
  hash of the key) and lists the aggregate minimal metrics. STATUS.md no longer calls research records durable without saying that
  their route, subject and scope are erased after 7 days.
- 17:45: privacy (service operation and documentation). A check of every retention statement found that the reverse proxy's error lines
  carried the client's address and the request path into the server's system logs, which kept them longer than the published 7-day window.
  Since today those lines carry neither, the system journal keeps at most about 7 days, and the copies in the system log files were removed.
  docs/API.md and the privacy page now state this and correct the backup sentence: no scheduled backup of the account records exists.

## 1 November 2026 · freeze reads, scheduled re-reads, proposals, peers, reproducible case files

- 10:43: `GET /v0/research/ethereum/freeze` went live: whether one Ethereum address is on the USDT or USDC issuer blacklist at one
  finalized block, with its balances (six read-only calls; the tokens' own getters; a reverted getter is NOT_OBSERVED, never
  "not frozen"), with the same key, quotas and opt-in log binding (OpenAPI 2026-11-01.1, [openapi.json](openapi.json)). A freeze is
  not a recovery and the time of a freeze is not read.
- 12:26: the Control Map daily re-read started as a standing job: every row re-read once a day, a Control-Change Record only when
  a setting changed, the same settings re-anchored as consecutive daily reads (first scheduled run 23:20 UTC; a page for the daily
  reads follows once the first runs are anchored).
- 12:33: radar kind R-FREEZE: for Ethereum watches the subject and its named holders are read against the two blacklists at each
  research block; a listing is one open object per address and token, closed when a later read answers false. Radar kind
  R-GOV-PROPOSAL: for Solana governance watches, a newly listed or newly closed proposal is a signal.
- 12:47: `GET /v0/research/solana/governance/proposals` went live: the proposals of one supported SPL Governance V2 account counted
  by state (at most 600 listed) and the open ones decoded (at most 100; options with raw weights, deny/abstain/veto weights, times,
  threshold, name and link), three or four read-only calls (OpenAPI 2026-11-01.2, 12:51). Vote records, voters, transaction
  contents and outcomes are not read.
- 13:02: `GET /v0/research/ethereum/layerzero/peer` went live: which peer one LayerZero V2 OApp holds for one remote endpoint id
  at one finalized block (four read-only calls; a zero-padded 20-byte value is also given as an address, a reverted getter is
  NOT_OBSERVED, never "unset"; OpenAPI 2026-11-01.3). The Control-Change setting layerzero-v2:oapp.peers is now readable.
- 13:08: reproducible case files on the site: `case-files/bonkdao-2026-07-06-recorded-v1/` (20 of 21 claims recomputed from the
  retained replies and matched; one transaction not retained) and `case-files/kelpdao-rseth-2026-04-18-recorded-v1/` (20 of 23;
  two explorer-read times and one archive wrapper not recomputable). Their case_note records were queued for the daily anchor at
  00:30 on 2 November.
- Public tools hardened after an outside review: the evidence client reports publisher identity as a separate result (pass
  trusted notary keys from outside the log to verify the publisher); the sentinel verifies without write permission from one
  snapshot of the log documents, judges freshness on the anchor it confirmed and checks the last run's outcome; the MCP server and
  the Control-Change checker refuse oversized or deeply nested input instead of failing.
- Repository: public-surface inventory adds the API's `openapi.json`; the engine's creation read requests transaction version 1.
- 16:45: fix to the proposals route released. Its first keyed read (16:14) answered 503 `RPC_BUDGET_EXHAUSTED`: the shared Solana
  transport admitted three calls of three methods and the route needs a fourth method. The route now runs on its own session (four
  calls, `getProgramAccounts` admitted; body identical to the shared transport except the gate line, asserted by a test) and its
  acquisition is tested through the real transport with a stub connection. Lesson recorded: a route is ready only after a real
  read through the real transport, not after fixture replays.
- 18:56: the Ethereum contract reader recognises the canonical EIP-1167 minimal-proxy clone from the code it already reads: the
  implementation is taken from the clone's PUSH20, admin is reported as not applicable, no extra call; variants stay NOT_OBSERVED.
  Policy `ethereum-finalized-admin-surface-native-owner/2`; stored /1 answers replay unchanged. Released after a fresh benchmark
  sample over the new bytes showed no regression (benchmark notes under `docs/`).
- 20:41: the Solana mint reader interprets two Token-2022 authorities it previously only disclosed by name: the pause authority (can pause and
  resume transfers, mints and burns) and the scaled-UI-amount authority (can change the displayed multiplier). They appear as controls with
  their meaning; the state facts behind them (paused, multiplier, pending multiplier and its effective time) are reported, never followed as
  authorities. Policy `solana-finalized-mint-pair-hop/2`; stored /1 answers replay unchanged; a pre-release benchmark over fresh live mints
  matched an independent decoder on every compared fact. Engine core commit 24da5740.
- 2 November, 01:50: the freeze read covers PYUSD as well as USDT and USDC (eight read-only calls; policy `ethereum-finalized-issuer-freeze/2`;
  PYUSD's `isFrozen(address)` getter, with the PaxosTokenV2 transfer semantics stated from the published source). The radar's R-FREEZE
  scope reads the same three tokens. Stored `/1` answers replay unchanged. OpenAPI 2026-11-02.1.

## 29 October 2026 · quota-limited free continuity and verifier correction

- 12:28: `GET /v0/research/ethereum/layerzero` went live: one LayerZero V2 OApp pathway on Ethereum (OApp, remote endpoint id,
  direction): delegate, message library, raw, default and effective verifier configuration, at most eleven read-only calls, with
  the same key, quotas and opt-in log binding (OpenAPI 2026-10-29.3, [openapi.json](openapi.json)).
- [Kelp DAO case note](cases/kelpdao-rseth-2026-04-18.md): correction of the time the receiving address was blocked until
  (19 April 18:23:11, 24 hours after the block, not 00:10:55); dated correction section added. Counted in CORRECTIONS.md.
- 11:11 to 11:13: `GET /v0/research/solana/governance` went live: one supported SPL Governance V2 account and its paired realm
  and configuration, at most three read-only calls, with the same key, quotas and opt-in log binding (OpenAPI 2026-10-29.2). It reads configuration only: no proposals, votes, holdings or plugin logic.
- [CONTROL-CHANGE-RECORD.md](CONTROL-CHANGE-RECORD.md): an open format (`exit.control-change/1`) for one control-setting change,
  with 50 stable setting names (49 read by EXIT today, 1 reserved), a standard-library checker with source-bound value ranges and
  three synthetic examples in `control-change/`; meanings checked against program sources, ranges against the readers' decoders. A record enters the evidence log as an ordinary record. No records in
  this format are published yet.
- [CORRECTIONS.md](CORRECTIONS.md): every correction of a published fact in log records, Control Map rows and case notes, with
  the count per kind of output: 0 in 200 records with public proof bundles, 0 in 68 rows, 7 corrections in 6 case outputs; all
  13 correction notes are listed with whether each corrected a fact. Updated monthly.
- [LICENSE-CODE](LICENSE-CODE): the log verifiers, the evidence-log and Control-Change Record formats and the `control-change/`
  folder are now under the MIT License. Documentation stays under CC BY-ND 4.0.
- A versioned continuation is deployed before the initial 24 November boundary. Existing keys continue under the same daily, enrollment and lifetime capacity caps; no account, revocation, usage counter or profile is reset. No automatic payment, wallet or token requirement is introduced. A later announced end requires at least 30 days notice.
- First-period watches/receivers and binding lookups keep their original expiry; new-period ones keep the existing seven-day limit. Request-body and query-detail retention remain 24 hours and seven days.
- Console status, terms, privacy and OpenAPI 2026-10-29.1 describe the same service contract. HTML structure and styles are unchanged.
- Installed daily assurance now passes 26 modules / 703 executions; continuation admission/notice guards also passed four deliberate mutation checks. Finite tests are not a blanket security claim.
- Keyless evidence tools: public-log history, citation and finalized-anchor checks (`exit_history`, `exit_cite`, `exit_verify`) in the
  existing stdio MCP interface. They reuse the published pinned verifier; fixed-origin transport, no research key, no arbitrary URL
  and no automatic retry. The source bundle is at https://exit-protocol.io/tools/.
- 00:30:00: the daily run anchored tree size 204. Its new records include the 28 October re-reads of the USDC and USDG Solana rows.
  The sentinel's first scheduled run (started by GitHub at 01:37) passed.
- 09:42:53: the Control Map shows the USDC and USDG Solana rows from those re-reads (records anchored at tree size 204): 68 of 68
  deployments answered. These two rows have no second-source read yet. The by-address view was rebuilt from the same file.
- [CONTROLS.md](CONTROLS.md): EXIT's own controls (notary keys and their copies, the single-signer limit of the anchors, the
  sentinel, the token's authorities) from facts anyone can check. Administrator, registrar and server details are left out by
  design.
- [EXIT-3.0-SCOPE.md](EXIT-3.0-SCOPE.md): the EXIT 3.0 scope accepted on 26 October, item by item, with each item's status and
  limits and what it does not include.
- ROADMAP.md and VISION.md describe what is live today (evidence log and anchors, verifiers, sentinel, keyless tools, Control
  Map, research graph, radar pilot, free-tier continuation) and the order that follows from it: history that cannot be filled in
  later comes first; next the SPL Governance (Realms) and LayerZero readers the cases showed are missing; Q3 narrowed to
  control-setting anomalies with labels to be registered in advance.
- Python verifier boundary correction: ASCII memo grammar, exact integer types, malformed notary/message checks and JSON-RPC error classification. The corrected tools/ copy matches the site and API mirror. No new anchor or signature was made for this correction.


## 28 October 2026 (afternoon) · in-browser verifier, Control Map by address, revised cases

All times UTC.

- 09:48:57: the 27 October Control Map snapshot is also grouped by the address that holds each role, at
  /control-map/by-controller/. It is built only from the published control-map.json and adds no new reads.
- 11:19: both case notes were revised to the full findings, each fact re-read on chain or at its source, with the parties' and
  the press's statements in their own attributed section.
- 11:42:31: the log page gained a "Verify in this browser" button. verify.js, served next to the log and listed in its
  SHA256SUMS, runs the checks of `exit_log_verify.py log` in the reader's browser: every root rebuilt from the leaves, every
  consistency proof, and every anchor transaction fetched and compared. Log specification 1.4 lists verify.js. The page's
  Content-Security-Policy lets the browser contact the listed Solana provider only on /log/ and on the API's /v0/log/.
- 12:12:58: the provider list was reduced to solana-rpc.publicnode.com. In a real browser, api.mainnet-beta.solana.com answered
  403 to every request that carries a website origin; it was removed from the page and from the /log/ policy. The Python
  verifier still works with any provider. The button runs code served by EXIT's own site; for a check that does not depend on
  EXIT, run exit_log_verify.py.
- PRODUCT.md names the limited hourly radar pilot for owned webhook receivers (general scheduled alerts remain planned).


## 28 October 2026 (later) · answer bindings on request, a daily anchor from 29 October, an off-server sentinel, and two cases

All times UTC.

**Release with API document 2026-10-28.1** (09:03:05 to 09:03:11)
- Research answers can be bound to the evidence log on request. A 200 ANSWERED response of `/v0/research/solana/mint` or
  `/v0/research/ethereum/contract` carries `X-EXIT-Log-Binding` only when the request sends `X-EXIT-Log-Bind: 1`.
- Each key can bind at most 5 answers per UTC day; reads and answers themselves are not limited by this.
- `GET /v0/research/log-binding` returns a key's own binding and admission state for 7 days, or until the free period ends if
  that is sooner.
- When this entry was written, no answer binding had been admitted; the earliest possible admission is the 29 October 00:30 run,
  and it is not guaranteed.
- The private intake takes radar events first, then watch changes, then answers.
- From the 29 October run, the daily job is set to anchor the current root again on a day without new records. Each day the job
  runs successfully is then meant to leave one anchor, at most one per UTC day. This has not been observed yet.
- The log publishes `runs.json` with each run that recorded an outcome. It is EXIT's own unsigned statement; the anchors are what
  can be checked on chain.
- Log specification 1.3 adds a plain-words summary and rewrites the section on private records.

**Repository documents**
- openapi.json is now a copy of the live API document 2026-10-28.1.
- NOTARIES.md names the DNS copy of the notary keys.
- tools/exit_log_verify.py is the published verifier (the same SHA-256 as on the log), used by the sentinel.

**Another copy of the notary keys and an off-server check of the log**
- 07:40: the notary keys were published as the DNS TXT record `_exit-notary.exit-protocol.io`, a third copy apart from the log
  and this repository (see NOTARIES.md).
- 09:06: an outside sentinel started. It is a GitHub Actions job in this repository (`.github/workflows/log-sentinel.yml`). Every
  day at 00:45 it runs the verifier in `tools/` against the published log and Solana, and checks that the newest anchor and the
  newest run are at most 26 hours old. It writes the result to the `sentinel` branch; the job fails visibly when a check
  fails. Its first run passed.

**Control Map**
- The USDC and USDG Solana rows were not answered on 27 October (RPC_RESPONSE_INVALID: the provider's replies were not usable).
  Both were read again at 06:55; their records are due to enter the log with the next nightly root (29 October, 00:30). The page
  will be updated after that anchor.

**Cases**
- Two case notes: [BonkDAO, 6 July 2026](cases/bonkdao-2026-07-06.md) and
  [Kelp DAO rsETH, 18 April 2026](cases/kelpdao-rseth-2026-04-18.md) (chain data and times only; not an accusation).

## 28 October 2026 · anchor at tree size 200, bounded private log bindings and a notary-key rule

All times UTC.

**Evidence log**
- The first scheduled run of the daily job anchored tree size 200 at 00:30:07 (block time; slot 462273926), signed by the server
  notary key. EXIT then verified the whole log from outside its server with the published verifier against two Solana RPC
  providers: 200 leaves, roots at sizes 66, 68, 134 and 200, anchors at sizes 68, 134 and 200.

**Release with API document 2026-10-27.13** (00:48:56 to 00:49:03)
- Private log bindings, as a bounded intake: an account's watch changes and radar events (radar events come only from the limited alert pilot; see 27 October) can now be bound into the evidence log.
  The record and its salt go only to the account; the log publishes only a salted leaf and its known_at. Public leaves still
  expose timing and activity, and a hash does not prove possession of the raw evidence bytes. A service binding is not
  operator-authored public research.
- Watch rows and radar event metadata carry an admission status as side metadata (for example PENDING_ADMISSION,
  ADMITTED_NOT_ANCHORED, ADMITTED_ANCHORED, NOT_ADMITTED_EXPIRED, or NOT_BOUND with a reason; the API document lists all values).
  The bound changes and the delivery bodies never change. ADMITTED_ANCHORED is EXIT's status note; only an inclusion
  proof checked against the anchor transaction establishes anchoring.
- Intake limits: at most 128 new private leaves per UTC day, within a fixed lifetime total. Radar events keep a reserved share of
  each run's capacity, so a watch change can be NOT_BOUND (ADMISSION_CAPACITY) while radar events are still bound. (Later on 28
  October, internal per-run figures and the lifetime total were removed from this entry, and "each daily intake" was corrected to
  "each run's capacity"; they are not part of the public contract.) A private submission that is not admitted within seven days expires (NOT_ADMITTED_EXPIRED).
- Roots made after this release carry ordering=append-sequence/2 (the size-200 root above predates it): a late stated known_at does not backdate insertion or prove earlier knowledge.
- When this entry was written, no private binding had been admitted; inclusion in the next nightly root is not guaranteed.
- Alerts: EXIT's own end-to-end test took the pilot's single watch slot at 04:56; its receiver accepted signed deliveries from the
  live radar from 04:59, and the radar's first two private event bindings entered the intake at 04:58 (admission is due at the
  next nightly run, not guaranteed).
- Notary keys: the evidence-log SPEC now has a key rule. A key is added or retired only by these steps, in this order: (1) a commit to NOTARIES.md in this
  repository, (2) an anchored EXIT-NOTARY-ADD-v1 or EXIT-NOTARY-RETIRE-v1 memo signed by a key already listed and not retired, and
  (3) the updated notaries.json. An anchor signed by a key outside this chain is not an EXIT anchor. The verifier's notaries.json
  check is not an authorization check; check a signer against NOTARIES.md.
- Verifier: exit_log_verify.py gained a `leaf` mode (`leaf BINDING --log SOURCE`, with `--event` for the full radar event) that
  checks an account's own binding against the published log. It also takes `--answer BODY` (a file with the exact answer bytes)
  and a saved X-EXIT-Log-Binding header value. Both are prepared for answer bindings, which are not live: research answers do not
  carry that header yet.

**Repository documents**
- NOTARIES.md: the second copy of the notary keys, kept apart from the log, with the key rule above. The initial set is the first
  anchor key (tree size 68) and the server notary key (134, 200 and later daily anchors).
- docs/API.md, STATUS.md and openapi.json: updated to the live state on 28 October; openapi.json is now a copy of the live API
  document 2026-10-27.13.
- CHANGELOG.md: the 26 October entry on research records, on-request watches and Ethereum contract reads was moved into date
  order, wording unchanged. In "26 October 2026 · one research console", "the earlier entry below" means "26 October 2026 ·
  bounded live-token research and public adapters".

## 27 October 2026 · evidence log, Control Map, deeper reads and a limited alert pilot

All times UTC. Every item below was live on 27 October (the case study in this repository, not on the service). Routes that need
a key were checked from outside only without one. Prepared or held work is listed separately.

**Evidence log**
- EXIT's evidence log is public at https://exit-protocol.io/log/: an append-only RFC 6962 Merkle log of EXIT's own records, with
  every leaf and its known_at, every root (each one after the first with an RFC 9162 consistency proof from the previous root),
  every anchor, the notary keys, proof bundles for public records, SPEC.txt and a standalone verifier (exit_log_verify.py, Python
  standard library only).
- First Solana anchor at 12:14:06 (tree size 68, slot 462066497). A daily job on EXIT's server was installed at 16:57: at 00:30 UTC,
  when the log has grown, it sends one memo transaction signed by the server notary key
  4QuiVCiYFzBjHFNEzZnHu9WCYBAZPnUxtfHcWX9UkqJH, checks the finalized transaction and publishes the log. At most one anchor per UTC
  day, no automatic retries; a day without new records sends nothing. Tree size 134 was anchored by that key from a manual start of the installed job.
- The same files are served by the API without a key since 17:19: GET /v0/log/{file} and GET /v0/log/proofs/{size}/{leaf}.json.
- An anchor proves only that EXIT held these exact records no later than the transaction's block time. It does not prove that the
  chain facts are true, that EXIT knew them earlier, or that nothing was left out.

**Control Map** (16:59)
- https://exit-protocol.io/control-map/ lists the addresses EXIT's readers saw holding the control roles of the 50 largest tokens
  (CoinGecko market-cap order at 16:26:35) that have an Ethereum contract or a Solana mint (68 deployments), each read once at one
  finalized block or slot. 66 of 68 were answered; every answered row is a record in the evidence log with a link to its proof. A
  dated snapshot with no score and no verdict; a NOT_ANSWERED row is not "no admin". The map does not say who an address belongs
  to.

**Deeper reads** (12:37 and 13:05)
- Solana mints (exit.solana-mint-research/2): when an authority holder is a multisig or a program-owned account, the answer reads
  one hop behind it (signer accounts, owner program and its upgrade authority), in at most five read-only RPC calls.
- Ethereum contracts (exit.ethereum-contract-research/3): for up to two named addresses that hold code, the multisig interface
  getOwners()/getThreshold(); when a contract declares the AccessControl enumerable interface, the DEFAULT_ADMIN_ROLE member count
  and up to four members. At most 21 read-only calls at one finalized block. Interface answers, not proof of who holds a key.
- GET /v0/research/graph joins one to four of your own answers into one typed graph (who holds which role, one hop where read,
  conflicts listed). It fetches nothing and spends no research attempt. Since 19:49 it also shows pending-authority edges from the
  radar, only for a watch with an active alert receiver (see the pilot limits below). A pending-role edge is not a role grant;
  radar edges have no known time and say nothing between reads.

**Watches** (13:28 and 13:38)
- POST /v0/research/watch also accepts ?contract= for an Ethereum mainnet contract. Watches record changes one hop behind an
  authority when the answer was read one hop deep. Pull model: you re-read a watch with ?id=, at most every six hours, one research
  attempt each; at most 3 watches per key and 300 in total; a watch ends after seven days. Creating a watch reads nothing. This is
  not continuous monitoring; separately, a watch with an active alert receiver is also read hourly by the radar (see Alerts).

**Alerts: limited pilot** (16:19)
- /v0/research/webhook (GET, POST, DELETE) lets an account attach an HTTPS receiver to one of its own watches. The receiver passes a
  one-time challenge; deliveries are signed (X-EXIT-Signature, HMAC-SHA256) and sent at least once (not exactly once), retried
  after 1 min, 5 min, 30 min, 2 h and 6 h; three failed events in a row pause the receiver until its owner resumes it with a new
  challenge. The radar reads the watch's pending-authority scopes (Solana: durable nonce accounts, upgradeable-loader buffers,
  Squads v4 proposals; Ethereum: OpenZeppelin/Compound timelock calls, pending owner/admin transfers, default-admin transfers, Safe
  configuration) once an hour. These are hourly reads, not continuous monitoring; nothing is said between reads.
- Pilot limits: only one watch across the whole service can have a receiver; once it is taken, registrations for other watches
  are refused (429). EXIT planned to use that slot for its own rehearsal. At most two receivers per account; a bounded daily RPC
  budget; data kept for at most seven days (deleted when the radar's maintenance runs). When this entry was written, no end-to-end alert delivery from the live radar to any
  receiver was claimed; EXIT's own rehearsal with its test receiver did not run on 27 October.

**Research console and documents**
- Research console: one-hop and AccessControl answers, a "Watch this contract" action, and "Records & watches" moved above "The
  answer has a trail". English is the main language; the other languages stay selectable.
- Case study: cases/drift-2026-04-01.md, what the chain showed before the Drift admin takeover on 1 April 2026.

**Prepared, not live on 27 October**
- Account-private bindings of watch changes and radar events into the evidence log (held for a security review, then reworked;
  see 28 October).
- Token-2022 pause and scaled-amount authority interpretation; second-source corroboration of the Control Map's 66 answered rows.

## 26 October 2026 · one research console

- The browser interface at api.exit-protocol.io is now one research console in 16 languages: one address field that recognises a Solana token mint or an Ethereum contract, an evidence graph with times and limits, records and watches, a developer section and a limits and privacy section.
- Live Ethereum contract reads, research records and on-request watches are open in the same free service; the earlier entry below records the state before they opened.
- README and PRODUCT describe the live scope; the outdated sentence about a separate older alpha was removed.
- OpenAPI: refusal codes are explained, including ENROLLMENT_NETWORK_LIMIT_REACHED (two new free keys per network per UTC day).
- test_agent_records.py: an internal working label was removed from the module docstring.

## 2026-10-26 — research records, on-request watches and Ethereum contract reads

- Records name the unresolved question and evidence gap. Supported transient Solana provider failures allow explicit bounded follow-ups; a recorded reason is not an answer.
- Solana authority watches re-read only on request, at most every six hours.
- Ethereum current-contract reads inspect declared proxy slots, owner() observations, code identities and named holder account types at a provider-reported finalized block.
- Published client/MCP additions expose these same live routes. Transport and privacy safeguards remain in force.
- Public-HTTPS operator acceptance: 21 checks passed, 4 attempts / 2 answered / 0 credits, replay exact, test access revoked and denied. Finite acceptance is not a universal coverage or security guarantee.

## 26 October 2026 · bounded live-token research and public adapters

- Documented the live any-Solana-mint authority endpoint separately from recorded reference history and public Ethereum case notes.
- Closed the one-shot authenticated own-mint acceptance, including replay, usage and access revocation.
- Added a public standard-library Python client, stdio MCP wrapper, OpenAPI document and synthetic security regressions; HTTP redirects cannot forward bearer keys. Ethereum contract calls remain capability-gated and not live.
- Linked the visual roadmap and preserved the conditional growth windows.
- Applied API/alpha security headers with live checks, without widening research routes or changing campaign limits.
- Research records and pull watches remain a private candidate under separate review; no public migration or continuous detection claim.
- Removed internal role terminology from current public descriptions; historical dated delivery records remain historical.


## 25 October 2026 · reviewed successor

- Published illustrated whitepaper 0.6 with actual token/free-access facts and an explicitly future paid-integration boundary; retained the historical 0.5 edition.
- Corrected a Solana-case overstatement: an account’s owner program alone does not identify its deriving/signing program or prove runtime execution. Source observations remain unchanged, with a dated correction and all eight case locales updated.
- Verified the deployed overview against all eight locale catalogs; added case-schema documentation and clearer contribution/transparency guidance.
- Applied backed-up site security headers, www-to-apex redirect and a real 404 response while preserving the separate API/alpha blocks.
- Recorded separate v4 source-review acceptance and actual-host time synchronization ordering. No campaign reset, token transaction, private engine publication or paid API Pass activation.


## 25 October 2026 · actual free-service opening

- Opened https://api.exit-protocol.io/ at 12:38:20 UTC for one quota-limited 30-day campaign.
- Added anonymous key issuance, structured-query quick start, limits, expiry and no-payment boundary.
- Verified actual public HTTPS answer/replay/restart/revocation and encrypted state restore in an isolated copy; historical alpha remains separate.
- Published the official EXITP mint after two finalized read-backs; replaced obsolete “no mint” and “not open” current-status wording.
- Recorded that token creation preceded API activation; preserved historical records and v0.5 paper.
- Token-to-credit/paid API Pass redemption remains future integration, not an effect of buying or holding EXITP.

### Earlier same-day documentation snapshots (historical)

## 25 October 2026 · Current venue, free-first sequence and source corrections

- Free API: private corrected candidate, not yet open; the month-end is not a token-creation gate. Historical R8 operating closure remains distinct from the new free-serving layer.
- Website case presentation: five Solana signer observations, event versus observation block labels, event-window attribution, and explicit not-read versus unknown boundaries. Old evidence identities and dated paper v0.5 are preserved.
- TOKEN.md: the token is to be created through Jupiter Studio on the Meteora Dynamic Bonding Curve program after the free early-access API opens; the official mint address is published after creation. The earlier venue preference is withdrawn.
- TRANSPARENCY.md: financial reporting names operator revenue from the service and, if any, from the token's trading venue, replacing the earlier fee wording.
- WHITEPAPER.md: wording of the reserved launch actions simplified (the PDF edition is regenerated separately).
- README.md: "Official identity" (non-affiliation) and "License" sections added; LICENSE file added (CC BY-ND 4.0 for the documentation; names and marks are not licensed; engine, datasets and API remain proprietary).

This entry records documentation changes only. The creation venue is selected. No token mint address, launch date, sale or claim process is announced.

## 25 October 2026 · Public reading and correction workflow

- Added the illustrated whitepaper as a downloadable, 14-page PDF.
- Added public access and service FAQ, search metadata and a minimal sitemap.
- Added contribution guidance, a pull request checklist and structured forms for public website problems and source-linked corrections.
- Kept sensitive security reports outside public issues. These forms are not research orders, bounty offers or guaranteed service commitments.

This update concerns public presentation and documentation. The API remains restricted and the API Pass remains a private prototype; operating and launch acceptance are separate.

## 2026-10-24 · Research and service documentation expanded

- Broadened the project identity to evidence-based blockchain research and monitoring,
  while retaining control and change analysis as the first specialization.
- Added product, technology, delivery status, roadmap, token/service-rights,
  transparency, support and private security-reporting guides.
- Added conceptual graphics for the research pipeline and post-launch growth.
- Distinguished available recorded research, restricted API access and the privately
  tested API Pass prototype from public production availability.
- Reflected the unanswered-primary-query no-charge rule and bounded research intake.
- Separated first-service readiness, later token decisions and conditional Q1–Q4 growth.
- Removed incidental platform-specific expansion examples from the main positioning.

This entry records documentation changes. It does not announce a software release,
live API deployment, token mint, financial transaction or completed launch gate.

## 24 October 2026 · Public vision and whitepaper edition 0.5

- Published the illustrated public whitepaper and a versioned text mirror.
- Added a system map connecting the first specialization to the wider research vision.
- Aligned post-launch quarter numbering and added measurable long-term development boundaries.
- Preserved recorded case identities, restricted-alpha status and the prototype/production distinction.
