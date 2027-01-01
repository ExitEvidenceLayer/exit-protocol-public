# EXITP founder wallet report: 1 January 2027

EXIT reports the founder wallet's EXITP balance every month, read-only from public Solana RPC (no wallet connection, no signing), with every movement since the previous report. This report covers the time since the report of 28 November 2026.

- Wallet: `9JL2gfGKaGJzJkY2vxjLq9kdiPTGqxHnPixaEfmUiiV7`
- EXITP mint: `5vPz2s8NtkasmVRDz5ySz27V1E8UdSpzqc9xN678jups` (token account `J6Qmi6Kesrwgc2hWq7bQbcZMgjEksWgVUkxCtCFbh8KV`)
- Balance: **3,140,046.086618 EXITP** at slot 488408625 (2027-01-01 01:23:20 UTC); a second provider matches (slot 488408627)
- Supply read in the same run: **675,000,000.000000 EXITP** (slot 488408630). It was 1,000,000,000 at creation; the difference of 325,000,000.000000 is exactly the 4 burns on the wallet's account, listed in the reports of their time.
- Since the previous report: bought **39,642,526.160882**; burned **0.000000**; moved into locks **36,502,480.074265**; sales: **none**; other outgoing transfers: **none**; other incoming transfers: **none**.
- Paid for the purchases: 200.000000 USDC, and in the purchases paid in SOL the wallet's SOL fell by 8.000013106 SOL in total, which includes network fees and account rent.
- In locks now: **139,059,635.968078 EXITP**. Wallet balance plus locks: 21.0666% of the current supply.

| Time | Signature | EXITP | Paid | What happened on chain |
|---|---|---|---|---|
| 2026-12-11 22:02:39 UTC | `2MwBTMwq7yhMmSwR33DV69Nc7kWifJTHrbruPrk78HA31rwUvxJ4suXosnZYi3LU47o96QEFt4MLdDT44zByDn2X` | +6,356,615.540198 | 100.000000 USDC | purchase: USDC to EXITP swap |
| 2026-12-12 18:08:22 UTC | `3di3W2PHYqxNA9PgxwhvfvhDyP3qzftv1bHdYDQzb57fyDS9Q7QUghrukb6rJxQ6c4WHXUhKXz8ZBdqb7tufeme9` | +6,225,621.847451 | 100.000000 USDC | purchase: USDC to EXITP swap |
| 2026-12-14 15:29:55 UTC | `4m6NMRm5drKBF1H2uQVh1rr5yHMx4PTaNZBDVpdNrCUX5Qwa4CxR6WYF9jGQ8KWYZkKbM4tLtKsF55TGT52Q3tBr` | +23,920,242.686616 | SOL change -7.000006148 | purchase: SOL to EXITP swap |
| 2026-12-14 15:49:43 UTC | `5xH1w431oWrdFWbYnnHwb6gL7q3HGpQs5jmt9zDNG6FFcbVZTuE29B2g4ECFXzipxCfGrjDFKXi9xjcEi8yFuux8` | -36,502,480.074265 | — | moved into a Streamflow lock (see below) |
| 2026-12-14 18:07:18 UTC | `oyroZsD6mc23wVsPkxKeDqn5QbRsMR711oAmNJAYL5mmL36FQeHTDz2D88k6Q7ZjFKDcRYpMz7Jj5mBPvuFQ37s` | — | — | no EXITP moved on the wallet's account (the lock program collected its fee from a lock's escrow) |
| 2026-12-16 03:00:17 UTC | `4NF6YKCdNo8BDWHZarBfipPz5RMegmPu4N8Xx7jeej5R2s9oeBpRSiDiD6pMZaUoeAv21sRYt7NTijzqXpCaUQuZ` | +3,140,046.086617 | SOL change -1.000006958 | purchase: SOL to EXITP swap |

Previous balance plus these movements equals the balance above, to the last unit. Each signature can be checked on any Solana explorer.

10 different transactions were read for this report at api.mainnet-beta.solana.com: the 6 in the table and every transaction on the 3 escrow accounts of the locks. The tool also asks public.rpc.solanavibestation.com and stops asking after two failures in a row; no transaction was returned there on the day of the report, so the transactions rest on one provider. The balances were read at two.

## The locks

Each lock is a contract of the Streamflow program (`strmRqUCoQUgGUan5YhzUZa6KqdzwX5L6FpUxfmKg5m`). The sender and the recipient named in each contract are the founder wallet.

- Contract `A3wDnbNCpKotNCR5Z3Hxu3son1A4k8aFqwG5zBgSbvXY`, created 2026-11-24 13:23:54 UTC in `3k2SZDkodDS9DNGT9T4hpjwCtZhs1yKQxtjdZYKWx2DcjgmCRfCYNz4izVpHn36mj1EsjCLTKmSickjB4p9D4sxP`.
  - Moved in: 96,547,326.836376 EXITP. Taken out of the escrow account since: 480,334.959384 EXITP (the program's fee, step ClaimRoutedFee). In the escrow account `2BEpcsHTGDWaKHL16WYyrtdcUsTcfAQNx45j41HpTYVm` now: **96,066,991.876992 EXITP**; second provider: matches.
  - Terms in the Create instruction: the whole net amount (96,066,991.876992 EXITP) unlocks at 2030-10-09 21:00:00 UTC; withdrawal is not automatic. Flags set to no: cancelable by sender, cancelable by recipient, transferable by sender, transferable by recipient, can topup, automatic withdrawal.
- Contract `E7p5b3S79oiHwzNVqQrhepXxKBtRRKo5Bad1shfKPWpv`, created 2026-11-24 14:06:04 UTC in `4S8xagMfXLCqhVnnWLzsBJBqFNHoo2zwZjsBsdXVvrbYpigwvmsbWhWMr4AHTUR3rBeGJK4qPAsNpMuPL1zowBmw`.
  - Moved in: 6,705,127.237275 EXITP. Taken out of the escrow account since: 33,358.841976 EXITP (the program's fee, step ClaimRoutedFee). In the escrow account `9hKvFLHX4poGtM3xKijvQCVv3vd1QcbZyMcD9jfrEo1r` now: **6,671,768.395299 EXITP**; second provider: matches.
  - Terms in the Create instruction: the whole net amount (6,671,768.395299 EXITP) unlocks at 2033-11-09 21:00:00 UTC; withdrawal is not automatic. Flags set to no: cancelable by sender, cancelable by recipient, transferable by sender, transferable by recipient, can topup, automatic withdrawal.
- Contract `2M8fmMJJ92aXQZaQhBhBb4ChWq3QphBETXfXaYjA73tW`, created 2026-12-14 15:49:43 UTC in `5xH1w431oWrdFWbYnnHwb6gL7q3HGpQs5jmt9zDNG6FFcbVZTuE29B2g4ECFXzipxCfGrjDFKXi9xjcEi8yFuux8`.
  - Moved in: 36,502,480.074265 EXITP. Taken out of the escrow account since: 181,604.378478 EXITP (the program's fee, step ClaimRoutedFee). In the escrow account `C5fidx8YJyo7SsHhTg4BaemwDFzCr95ggtkFxRbwJVB8` now: **36,320,875.695787 EXITP**; second provider: matches.
  - Terms in the Create instruction: the whole net amount (36,320,875.695787 EXITP) unlocks at 2035-12-10 21:00:00 UTC; withdrawal is not automatic. Flags set to no: cancelable by sender, cancelable by recipient, transferable by sender, transferable by recipient, can topup, automatic withdrawal.

The terms are decoded with the instruction layout that the Streamflow SDK publishes. EXIT did not test whether the program enforces them as its documentation says.

## Purpose (the founder's statement)

The chain shows what happened, not why. The report of 3 November 2026 said that if tokens leave the wallet, the founder states the purpose and EXIT records it as the founder's statement.

As of 1 January 2027 EXIT has received no statement of purpose from the founder for these movements. EXIT states none and infers none. If the founder gives one later, it is added here as a dated note and recorded as the founder's statement.

## The pool-creator role

Pool `J3mPv9st8YeBzWHbth4KcRn87BkMrAFniVYWy6xy5YU4` (not migrated). Creator trading fees not yet claimed: **41.985906 USDC**. Claims since the previous report: **none**. New transactions on the proxy account `dtsvMPr3mNMPfm4TGU9UeCQZkZy7iXjAwhYEz9HMYK7` since the previous report: 0.

Limits:

- Covers the wallet's current EXITP token account (every signature on it); a closed earlier token account, or EXITP held by another wallet of the same person, would not appear.
- Kinds describe the on-chain action; the purpose of a burn, a lock or an outgoing transfer is stated by the founder and recorded as the founder's statement.
- Lock terms are decoded from the Create instruction with the layout the Streamflow SDK publishes; whether the program enforces them as its documentation says was not tested.
- The SOL change of a purchase includes network fees and account rent, so it is an upper bound on the price paid.
- Who controls the wallet is not shown by the chain.

Machine-readable report: [founder-report-2027-01-01-v3.json](founder-report-2027-01-01-v3.json) (format `exit.founder-wallet-report/3`, SHA-256 `453fd12b45a786370ecfa8293403091143dd6222ecc8346e8a78a24507a57680`). The JSON field named `purpose` holds the label of the on-chain action, not a purpose. Its evidence-log record had not been delivered to the log when this page was published.

---

The earlier reports follow unchanged.

# EXITP founder wallet report: 28 November 2026

EXIT reports the founder wallet's EXITP balance every month, read-only from public Solana RPC (no wallet connection, no signing), with every movement since the previous report. This report covers the time since the report of 3 November 2026. It is outside the monthly schedule.

- Wallet: `9JL2gfGKaGJzJkY2vxjLq9kdiPTGqxHnPixaEfmUiiV7`
- EXITP mint: `5vPz2s8NtkasmVRDz5ySz27V1E8UdSpzqc9xN678jups` (token account `J6Qmi6Kesrwgc2hWq7bQbcZMgjEksWgVUkxCtCFbh8KV`)
- Balance: **0.000001 EXITP** at slot 475048720 (read at 2026-11-28 18:08:24 UTC from api.mainnet-beta.solana.com); a second provider, solana-rpc.publicnode.com, matches (slot 475048723)
- Supply read in the same run: **675,000,000.000000 EXITP** (slot 475048725). It was 1,000,000,000 at creation; the difference of 325,000,000.000000 is exactly the 4 burns listed below.
- Since the previous report: bought **414,101,117.847060**; burned **325,000,000.000000**; moved into locks **103,252,454.073651**; sales: **none**; other outgoing transfers: **none**; other incoming transfers: **none**.
- Paid for the purchases: 7.044744 USDC, and in the purchases paid in SOL the wallet's SOL fell by 53.838451264 SOL in total, which includes network fees and account rent.
- In locks now: **102,738,760.272291 EXITP**. Wallet balance plus locks: 15.2206% of the current supply.

| Time | Signature | EXITP | Paid | What happened on chain |
|---|---|---|---|---|
| 2026-11-05 09:08:46 UTC | `5nrB196dXp9dXsJpTehY29PteZYgpXHWPV5Nq7ofLrVc15JcB88rzTNAg9hj3pDVbZHarj4Y8xixopifwkA2xPNY` | +451,175.590079 | 2.497104 USDC | purchase: USDC to EXITP swap |
| 2026-11-07 03:01:35 UTC | `55g9vZ1dXDniQ7FbScdGLRTVoSiQG116kMffjUXfhEKBa4MhuK8JquQ91ppNqMokwtGwhZM5SE8hR9XSC1F8yHFj` | +863,809.764305 | 4.547640 USDC | purchase: USDC to EXITP swap |
| 2026-11-11 11:49:22 UTC | `4auh7EmBgjBNHJvh35hnjgzhTYMF43hctFyp48mXkesopNmMG4mrDjGixmjMCR9YHHXxJ1oVLuUZ8TPgbU56N8KS` | +15,705,128.021691 | SOL change -1.000010339 | purchase: SOL to EXITP swap |
| 2026-11-21 18:22:55 UTC | `5nUULNcXiAdHFqt67sqVdKEqJg7643mhpxoi9edeszs9d2XusvPw27sxCMCoccm463UxhUsdqGN49fQuxSeSD8pF` | +164,145,501.402683 | SOL change -15.000056174 | purchase: SOL to EXITP swap |
| 2026-11-24 09:42:58 UTC | `2Jkdyi7toNmZWeGGin3jd58zQYiUCBMZsGNsmmy9LFDkfekjYAvVeCiDwqPdPoDrggsHP1QLkWiYjAzAcPjHWCpE` | -150,000,000.000000 | — | burn (burnChecked): the tokens were destroyed |
| 2026-11-24 10:21:50 UTC | `2G71jvK3KiM7fHhCiCnJigy6jUarVzPmMmqGvESYV7jDUGUFMzbq39zmwAucEzE2Y3MeHyyKPVjz89Y5ptdSNdsK` | -25,000,000.000000 | — | burn (burnChecked): the tokens were destroyed |
| 2026-11-24 13:07:30 UTC | `3MF4XshZ8xm5rJ3WR9D491djBNg81Q948xJS5neGB3wtMft3r7jgpVBoEFmohNVoekwPrTfH754wLopL4SUqkXC2` | +143,312,429.007181 | SOL change -19.284718055 | purchase: SOL to EXITP swap |
| 2026-11-24 13:08:19 UTC | `2o9w1UpDhK2feHXfmMMRCfbkNijC9hg4qJnZcaMeBRmUwVxUV6MS9nqochb7z3vfWg1J76wmtRwgGnAgVyLLHayi` | -100,000,000.000000 | — | burn (burnChecked): the tokens were destroyed |
| 2026-11-24 13:14:01 UTC | `3h7tVuZAehEyvLdCtWay4aSTmfaiXQcKcdkbYapAg6zgqSg1ajqeRY7ZzXF4iHckNi5JoCMTUtqrmcDTYE5kyrib` | +49,935,098.017927 | SOL change -9.642348120 | purchase: SOL to EXITP swap |
| 2026-11-24 13:14:24 UTC | `5kKcXQ2nKYA6HNGaJRTNzdHLoEeRj3oRjMUBQjtHuTvksBNCGP9FA6kt2Vu8EC9qcyNapnWLvYbSw3zc71r9oUkf` | -50,000,000.000000 | — | burn (burnChecked): the tokens were destroyed |
| 2026-11-24 13:14:47 UTC | `4aSqjKNV4Cyu5pMVYQb2xtFr5neXymaGz8yh51nnh5GaLEKtxzGbssWfZ25boyh1naNsyetxkRHFaRguLvVL7C5p` | +22,374,774.171917 | SOL change -4.821182602 | purchase: SOL to EXITP swap |
| 2026-11-24 13:22:30 UTC | `5RS4eHoAYZAFUdMq1fVVQx4qF6PwpRi3w4XWuVJ8j3WzznxrTmfY4dMcRcpauGaVzoBgTj3sewKTCEWoMdbkuTUo` | +10,608,074.634002 | SOL change -2.410573760 | purchase: SOL to EXITP swap |
| 2026-11-24 13:23:54 UTC | `3k2SZDkodDS9DNGT9T4hpjwCtZhs1yKQxtjdZYKWx2DcjgmCRfCYNz4izVpHn36mj1EsjCLTKmSickjB4p9D4sxP` | -96,547,326.836376 | — | moved into a Streamflow lock (see below) |
| 2026-11-24 14:05:14 UTC | `4jhDViEtoRzBHe6jRe1pr3EzxzfQS3weTsqDmpYv3Wm5P4LAVrgU5e9b6Bi6rA3P7miCw5ZEcbnDDKYdzuXpjN2Z` | +4,487,799.210296 | SOL change -1.119731134 | purchase: SOL to EXITP swap |
| 2026-11-24 14:05:21 UTC | `EfSZo3ggWCBbqn1twe3MwCj2ZXQuKNM51CsSmGMt23SiABnkr5dKmbHVbEQX7Wfcrt2J2wKb8kww7CBSwYfP1Si` | +2,217,328.026979 | SOL change -0.559831080 | purchase: SOL to EXITP swap |
| 2026-11-24 14:06:04 UTC | `4S8xagMfXLCqhVnnWLzsBJBqFNHoo2zwZjsBsdXVvrbYpigwvmsbWhWMr4AHTUR3rBeGJK4qPAsNpMuPL1zowBmw` | -6,705,127.237275 | — | moved into a Streamflow lock (see below) |
| 2026-11-24 18:07:20 UTC | `HVq1m1PrMEZEU2YdSazsnhYifiiN3oXbFkRoGKsuij8DRMrNgr3cB1Ub2Cgs78RCD6mhz7njTFDG4PgkyiALsL7` | — | — | no EXITP moved on the wallet's account (the lock program collected its fee from a lock's escrow) |
| 2026-11-24 18:07:24 UTC | `ZcJihzFuawztuMH7vc19HdeHmNzfuF6xsK7bBM4qDT9f4F1vbvGrbCHcQKcdvG3e2DtbzU5c4HfhNLpnvhJNT29` | — | — | no EXITP moved on the wallet's account (the lock program collected its fee from a lock's escrow) |

Previous balance plus these movements equals the balance above, to the last unit. Each signature can be checked on any Solana explorer.

The 18 transactions of this report were read at api.mainnet-beta.solana.com (four of them are also the only transactions on the two escrow accounts). The tool asked public.rpc.solanavibestation.com for the first two; neither was returned and it then stopped asking, so no transaction was read at a second provider. The balances were read at two.

## The locks

Each lock is a contract of the Streamflow program (`strmRqUCoQUgGUan5YhzUZa6KqdzwX5L6FpUxfmKg5m`). The sender and the recipient named in each contract are the founder wallet.

- Contract `A3wDnbNCpKotNCR5Z3Hxu3son1A4k8aFqwG5zBgSbvXY`, created 2026-11-24 13:23:54 UTC in `3k2SZDkodDS9DNGT9T4hpjwCtZhs1yKQxtjdZYKWx2DcjgmCRfCYNz4izVpHn36mj1EsjCLTKmSickjB4p9D4sxP`.
  - Moved in: 96,547,326.836376 EXITP. Taken out of the escrow account since: 480,334.959384 EXITP (the program's fee, step ClaimRoutedFee). In the escrow account `2BEpcsHTGDWaKHL16WYyrtdcUsTcfAQNx45j41HpTYVm` now: **96,066,991.876992 EXITP**; second provider: matches.
  - Terms in the Create instruction: the whole net amount (96,066,991.876992 EXITP) unlocks at 2030-10-09 21:00:00 UTC; withdrawal is not automatic. Flags set to no: cancelable by sender, cancelable by recipient, transferable by sender, transferable by recipient, can topup, automatic withdrawal.
- Contract `E7p5b3S79oiHwzNVqQrhepXxKBtRRKo5Bad1shfKPWpv`, created 2026-11-24 14:06:04 UTC in `4S8xagMfXLCqhVnnWLzsBJBqFNHoo2zwZjsBsdXVvrbYpigwvmsbWhWMr4AHTUR3rBeGJK4qPAsNpMuPL1zowBmw`.
  - Moved in: 6,705,127.237275 EXITP. Taken out of the escrow account since: 33,358.841976 EXITP (the program's fee, step ClaimRoutedFee). In the escrow account `9hKvFLHX4poGtM3xKijvQCVv3vd1QcbZyMcD9jfrEo1r` now: **6,671,768.395299 EXITP**; second provider: matches.
  - Terms in the Create instruction: the whole net amount (6,671,768.395299 EXITP) unlocks at 2033-11-09 21:00:00 UTC; withdrawal is not automatic. Flags set to no: cancelable by sender, cancelable by recipient, transferable by sender, transferable by recipient, can topup, automatic withdrawal.

The terms are decoded with the instruction layout that the Streamflow SDK publishes. EXIT did not test whether the program enforces them as its documentation says.

## Purpose (the founder's statement)

The chain shows what happened, not why. The report of 3 November 2026 said that if tokens leave the wallet, the founder states the purpose and EXIT records it as the founder's statement.

As of 28 November 2026 EXIT has received no statement of purpose from the founder for these movements. EXIT states none and infers none. If the founder gives one later, it is added here as a dated note and recorded as the founder's statement.

## The pool-creator role

Pool `J3mPv9st8YeBzWHbth4KcRn87BkMrAFniVYWy6xy5YU4` (not migrated). Creator trading fees not yet claimed: **32.244627 USDC**. Claims since the previous report: **none**. New transactions on the proxy account `dtsvMPr3mNMPfm4TGU9UeCQZkZy7iXjAwhYEz9HMYK7` since the previous report: 0.

Limits:

- Covers the wallet's current EXITP token account (every signature on it); a closed earlier token account, or EXITP held by another wallet of the same person, would not appear.
- Kinds describe the on-chain action; the purpose of a burn, a lock or an outgoing transfer is stated by the founder and recorded as the founder's statement.
- Lock terms are decoded from the Create instruction with the layout the Streamflow SDK publishes; whether the program enforces them as its documentation says was not tested.
- The SOL change of a purchase includes network fees and account rent, so it is an upper bound on the price paid.
- Who controls the wallet is not shown by the chain.

The JSON field named `purpose` holds the label of the on-chain action, not a purpose. No statement of purpose was received for this report.

Machine-readable report: [founder-report-2026-11-28-v3.json](founder-report-2026-11-28-v3.json) (format `exit.founder-wallet-report/3`, SHA-256 `e3e39183bbca87273926c237318cf6d7422d713bd9e8b4000b77ef4b5cd25445`). Its evidence-log record had not been delivered to the log when this page was published; this page will name the leaf when it is in the log.

---

The earlier report follows unchanged.

# EXITP founder wallet report — 3 November 2026

EXIT reports the founder wallet's EXITP balance on the 1st of every month, read-only from public Solana RPC (no wallet connection, no
signing), with every movement since the previous report. This first report covers the wallet's whole history.

- Wallet: `9JL2gfGKaGJzJkY2vxjLq9kdiPTGqxHnPixaEfmUiiV7`
- EXITP mint: `5vPz2s8NtkasmVRDz5ySz27V1E8UdSpzqc9xN678jups` (token account `J6Qmi6Kesrwgc2hWq7bQbcZMgjEksWgVUkxCtCFbh8KV`)
- Balance: **14,151,336.226592 EXITP** at slot 464805581 (2026-11-03 06:55 UTC); a second provider matches (slot 464805583)
- Sales: **none**. Outgoing transfers: **none**.

| Time | Signature | EXITP | USDC | What happened on chain |
|---|---|---|---|---|
| 2026-10-25 12:15:44 UTC | `4ebFBMoCi4jAi7dgkQ8kzPWDMsDXLDKmnqKaMQFTM8vjnhmJ5gxR37HzuRCZ4isRMjMdby1ak8wKFg6W16D3Gzu8` | — | — | failed transaction; no tokens moved |
| 2026-10-25 12:15:53 UTC | `3RPNcTmMheEdjkewwugvs1iNQDSRUbCiyVkmSsQ7qbxRnXnmW5GQNE5qD19LYrxUzktzxzeYz2u1qMBLdpdnERoj` | — | — | failed transaction; no tokens moved |
| 2026-10-25 12:16:05 UTC | `GWmb53ugxMA5Jkpb59bDz9myBaXSYc21kEWdAuWjyPouP1MQvv2yynSe5eMKHhrvjxGifLMaQBLDQDvt1RcsD4f` | +8,852,036.224443 | -50.000000 | purchase: USDC to EXITP swap |
| 2026-10-26 14:58:03 UTC | `3RQxxhgF2KmLBtHpkevTxj9KR6ekoarSS8wJU4MNp7koR2d7Z6Z3eH7rTU2HMqK4ZXv9xGM2t1WzmiY7GmHZGq7L` | +2,901,491.283451 | -15.009587 | purchase: USDC to EXITP swap |
| 2026-10-27 10:37:40 UTC | `jsQXt8yrQHfnKfLMkjZjASuLw4Tnbbi4n5kdFwzC7TehCDRxZApgZtWJCZLfWqtYCPJm4LbRzdvj4vDYqSHQN2U` | +1,588,895.309029 | -8.255266 | purchase: USDC to EXITP swap |
| 2026-10-29 12:26:43 UTC | `4E7hssgjxvJanxpVsX89peJM4kXbfq8zayBjmBTFi6mZxwMBxhu7XMKeAi1rgnptLdEfnxFvGKrSxZg51ZAhDk9h` | +808,913.409669 | -4.540403 | purchase: USDC to EXITP swap |

The four purchases add up exactly to the balance. Each signature can be checked on any Solana explorer.

## The pool-creator role

EXITP trades on a Meteora bonding-curve pool (`J3mPv9st8YeBzWHbth4KcRn87BkMrAFniVYWy6xy5YU4`, not migrated). Its creator role belongs to a
Jupiter Studio proxy account (`dtsvMPr3mNMPfm4TGU9UeCQZkZy7iXjAwhYEz9HMYK7`, derived from the seeds "proxy" + the mint) that records the
founder wallet. The founder created the pool and handed the creator role to the proxy in one transaction on 25 October 2026
(`5fdBc94NX75AqavrRD2nQDG3yq6aMSxJouwNn7C5CRDsZhzymme7q3Ki7GjEHHS6YBJ8KpYnGJ5uGgvhF8kbFn4`); it is the only transaction on the proxy.
Creator trading fees not yet claimed: **3.661513 USDC**; claims so far: **none**. The proxy's program
(`GL6kwZxTaXUXMGAvmmNZSXxANnwtPmKCHprHBM82zYXp`) is upgradeable; its upgrade authority is
`CvQZZ23qYDWF2RUpxYJ8y9K4skmuvYEEjH7fK58jtipQ`, whose holder EXIT does not know. Every future claim is listed in the next report.

Machine-readable reports: [founder-report-2026-11-03-v1.json](founder-report-2026-11-03-v1.json) (whole history) and
[founder-report-2026-11-03-v2.json](founder-report-2026-11-03-v2.json) (the same day with the creator role). Each one is committed to the
evidence log as a research observation whose result hash is the report file's sha256 (delivered 3 November, admitted at the next daily
anchor), so the log entry and this file can be checked against each other.

Limits: the report covers the wallet's current EXITP token account (every signature on it); a closed earlier token account would not
appear. The labels describe the on-chain action; if tokens leave the wallet, the founder states the purpose (reward, gift, bounty or
lock) and EXIT records it as the founder's statement.
