# EXIT token and service rights

## Official status · verified 25 October 2026

| Field | Read-back / current status |
|---|---|
| Name / symbol | EXIT Protocol / EXITP |
| Network | Solana mainnet |
| Official mint | `5vPz2s8NtkasmVRDz5ySz27V1E8UdSpzqc9xN678jups` |
| Studio page | https://studio.jup.ag/tokens/5vPz2s8NtkasmVRDz5ySz27V1E8UdSpzqc9xN678jups |
| Token program | Standard SPL Token: `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA` |
| Decimals | 6 |
| Observed supply | At creation, 25 October 2026: 1,000,000,000 tokens; atomic supply `1000000000000000`. Read on 28 November 2026: 675,000,000 tokens; atomic supply `675000000000000`. The difference is four burns of 24 November 2026 from the founder wallet's token account (see [Founder holding](#founder-holding-disclosed-3-november-2026)) |
| Mint authority / freeze authority | Both `null` |
| Observations | Two finalized keyless RPC reads, slots 461256701 and 461256702, 25 Oct 2026 ~12:26:04 UTC. Read again on 28 November 2026 at two providers (finalized, slots 475049819 and 475049822): mint authority and freeze authority `null`, supply as above |
| Free research access | Open; no token or payment required |
| Token-to-credit / paid API Pass redemption | **NOT LIVE** |

**Duplicate token — not EXITP.** A second token with the same name and symbol,
`3ev5LvQN8weDndULdFwNwEgfJueaoGYLdBPtnHhnjups`, was created by the same launch wallet 28 seconds
before the official mint (12:14:29 UTC, slot 461,253,427) during the launch flow. Its metadata cannot
be changed, and when re-checked on 26 October 2026 at 12:32 UTC it had no transaction other than its
creation. Always check the mint address.

EXIT Protocol created the token through Jupiter Studio / Meteora DBC at 12:14:57 UTC on
25 October 2026, before the API opened at 12:38:20 UTC. The actual sequence supersedes the
earlier plan; it is not backdated. Matching names or tickers do not identify this asset.
Authority revocation is a narrow token-program fact, not a guarantee about price,
liquidity, distribution, beneficial ownership or investment safety.

The live free research service is independent of token ownership. Proposed paid
usage rights require a later implemented integration. A Studio description that says
EXITP already “redeems” for research credits or API Pass should be read as a proposed
future use, **not a current capability**. This current record states the actual boundary.

## Service rights

The proposed optional API Pass redeems an accepted token payment for a quoted
number of service credits on supported research routes. A private adapter has
undergone local tests; it is not yet offered as a public paid service.

| Question | Intended rule |
|---|---|
| What does a payment buy? | The exact service credits and scope in an accepted quote. |
| When is a research request charged? | Only when the declared primary question receives a supported delivered answer. |
| What happens to an unanswered or conflicting result? | No credit charge; bounded follow-up intake where capacity permits. |
| Does a later token transfer move redeemed credits? | Redeemed account credits do not automatically transfer with a later token sale. |
| Does merely holding the token activate unlimited access? | No. A holding balance is not a redeemed payment receipt. |
| Does payment change the evidence? | No. Research conclusions and evidence identity remain independent of payment. |
| What remains before a paid API Pass release? | Exact commercial terms, serving integration, actual payment rehearsal and final security/operating acceptance. |

The proposed token grants no automatic equity, project-income share, return, control
over findings or access to restricted investigations. This is the present utility
design, not a general ban on future business models. Any material rights change
would need a new concrete design, review, decision and disclosure.

## Venue selection

EXIT Protocol created the token through Jupiter Studio on the Meteora
Dynamic Bonding Curve program on Solana.
The token program, decimals
and authorities above were read back from the chain after creation;
the earlier venue preference is withdrawn. The choice of venue does not bias EXIT's
research toward or against any platform.

The research service never signs wallet transactions. No launch date, token price,
guaranteed distribution outcome or investment return is announced here.

## What the final official record must contain

Continue updating actual operational and financial disclosures with verified facts:

- Network, exact mint address and token program; decimals and relevant authorities/extensions.
- Exact initial service right, conversion/quote rules, quotas, expiry and service conditions.
- Supply and actual distribution mechanics; any founder purchase, its fraction and any verifiable lock (the founder's
  holding is disclosed below and reported monthly).
- Treasury custody and access policies, actual fee mechanics and operating-budget reporting.
- Final venue and release/whitepaper versions, official links and any material unresolved limitations.

These are future disclosure requirements, not executed transactions or commitments
to an unselected allocation or lock product.

## Founder holding (disclosed 3 November 2026)

- Wallet: `9JL2gfGKaGJzJkY2vxjLq9kdiPTGqxHnPixaEfmUiiV7`, announced on X on 3 November 2026
  ([post](https://x.com/exitprotocolL/status/2117505721147486643)).
- Holding: **14,151,336.226592 EXITP**, about 1.415% of the supply of 1,000,000,000 EXITP. Read again on 3 November 2026 at
  14:49–14:58 UTC from two Solana providers (equal at both).
- How it was acquired: four purchases on the public pool between 25 and 29 October 2026, paid in USDC. No sales and no outgoing
  transfers so far.
- Lock: none. The tokens are in the wallet's own token account, not in a lock program.
- The wallet also appears, through a Jupiter Studio proxy account, as the pool's creator; the creator trading fees it has not claimed
  are listed in the report.

**Update, 28 November 2026.** The five lines above describe 3 November 2026. Read on 28 November 2026 at 18:08 UTC (slot 475048720; the balances at two providers, the transactions at one):

- Since 3 November 2026 the wallet bought 414,101,117.847060 EXITP in 10 swaps that it signed (2 paid in USDC, 8 in SOL).
- On 24 November 2026 it burned 325,000,000.000000 EXITP in four transactions, and moved 103,252,454.073651 EXITP into two lock contracts of the Streamflow program. Sender and recipient of both contracts are this wallet; the two instructions set the net amounts to unlock on 9 October 2030 and 9 November 2033, 21:00 UTC, and withdrawal is not automatic. The terms are decoded from the instructions; EXIT did not test what the program enforces.
- The wallet's token account now holds 0.000001 EXITP; the two lock accounts hold 102,738,760.272291 EXITP (the lock program took 513,693.801360 EXITP as its fee). Together that is 15.2206% of the current supply of 675,000,000. Sales: none.
- As of 28 November 2026 EXIT has received no statement of purpose from the founder for the burns and the locks; EXIT states none and infers none.

Every signature is in the report of 28 November 2026 in [docs/FOUNDER-WALLET.md](docs/FOUNDER-WALLET.md). The evidence-log record of that report had not been delivered to the log when this update was published.

**Update, 1 January 2027.** Read on 2027-01-01 01:23 UTC (slot 488408625; the balances at two providers). Since the report of 28 November 2026 the wallet bought 39,642,526.160882 EXITP in 4 swaps that it signed (2 paid in USDC, 2 in SOL), burned nothing and moved 36,502,480.074265 EXITP into 1 new lock contract of the Streamflow program (14 December 2026). Sales: none. The new contract 2M8fmMJJ… names this wallet as sender and recipient and sets the net amount of 36,320,875.695787 EXITP to unlock on 10 December 2035; withdrawal is not automatic. The wallet's token account holds 3,140,046.086618 EXITP and the 3 lock accounts hold 139,059,635.968078 EXITP; together 21.0666% of the current supply of 675,000,000.000000. As of 1 January 2027 EXIT has received no statement of purpose from the founder; EXIT states none and infers none.

The monthly report ([docs/FOUNDER-WALLET.md](docs/FOUNDER-WALLET.md)) lists every signature, and each report is also an evidence-log
record. If tokens leave the wallet, the founder states the purpose and EXIT records that statement as the founder's statement. (See the update of 28 November 2026 above: no statement had been received by then.)

[Release status](STATUS.md) · [Roadmap](ROADMAP.md) · [Transparency](TRANSPARENCY.md)

## Venue documentation and remaining facts

Jupiter’s [official Studio documentation](https://docs.jup.ag/user-docs/launch/studio/graduation-and-fees), checked 25 October 2026, describes a 1% buy/sell fee split equally between creator and Jupiter, plus an additional launch anti-sniper fee described as decaying from 99% to 0% during the first 15–60 seconds, allocated to the creator. It describes graduation to Meteora DAMM v2 and permanent locking of the initial graduated LP. Those published generic mechanics do not verify the actual EXIT pool configuration, every later-added liquidity position or personal purchases. The mint fields above were verified separately.

The selected venue and created mint identity are known. Actual pool fees, liquidity positions, distribution and any personal financial actions require their own read-back and dated disclosures. DBC supports different token-program configurations; do not infer one from the venue name.

The [reviewed DBC SPL initializer](https://github.com/MeteoraAg/dynamic-bonding-curve/blob/91e696eef6a3764157220f6c104f079b7830fc04/programs/dynamic-bonding-curve/src/instructions/initialize_pool/ix_initialize_virtual_pool_with_spl_token.rs#L227-L254) issues the initial configured supply and revokes mint authority. The [standard Token-2022 initializer path](https://github.com/MeteoraAg/dynamic-bonding-curve/blob/91e696eef6a3764157220f6c104f079b7830fc04/programs/dynamic-bonding-curve/src/instructions/initialize_pool/process_initialize_virtual_pool_with_token2022.rs#L127-L166) likewise revokes mint authority for a configuration without a retained-mint option; the non-transfer-hook entry rejects that option. This is source-level evidence for the expected mechanism, not a source-to-deployed-binary match. The actual EXIT mint authorities were observed separately above. Read-back still establishes the actual asset state.
