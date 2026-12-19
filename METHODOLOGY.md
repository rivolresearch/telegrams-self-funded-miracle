# Methodology, Statistical Controls, and Attribution Boundaries

Every empirical figure in *Telegram's Self-Funded Miracle: How $2.33B in TON's "Ecosystem" Reserves Turned Losses Into Profit* reconciles to primary public records through **December 18, 2026** (TON mainnet masterchain anchor `mc_seqno = 112,674,182`, live Binance `GRAMUSDT = $0.7500`; daily close `$0.7510`), Ethereum mainnet logs, U.S. federal court filings (*SEC v. Telegram*, 740/740 public PDFs audited), U.S. SEC EDGAR filings (`Form NPORT-P`, `Form 497`, `10-K`, `10-Q`, `S-3ASR`, `20-F`, `Form D`), Swiss commercial gazette (`SHAB`) XML records, Cayman Islands and GLEIF LEI registries, Dubai VARA public registers, Internet Archive Wayback Machine captures, public Git histories, and verbatim video and channel transcripts.

No paywalls, CAPTCHAs, or private non-public APIs were bypassed. Private Regulation S bondholder financial statements, paywalled *Financial Times* sub-lines, and exchange KYC databases sit outside public visibility and are explicitly bounded below.

---

## 1. Terminology, Address Formats, Price-Valuation Waterfall & Provenance

| Term / Convention | Plain-English Definition |
|---|---|
| **`GRAM` vs `TON`** | User-facing currency unit is **`GRAM`** (rebranded from Toncoin in June 2026). **`TON`** is reserved strictly for the blockchain, protocol, official legal names (`The Open Network Stiftung`, `TON Foundation`, `TON Core`, `TON Strategy Co.`), `.ton` domains, code identifiers, and verbatim historical quotes. |
| **`RAW` / `UQ` / `EQ` addresses** | Three deterministic encodings of the exact same TON smart-contract address: `RAW` (`workchain:64-hex`, where `0:` is basechain and `-1:` is masterchain), `UQ` (non-bounceable user-friendly base64 with `CRC16-XMODEM`), and `EQ` (bounceable user-friendly base64). |
| **Symmetric Non-Zero Opcode Auditing (`in_op != 0`)** | Standard TON indexers filter for plain transfers (`in_op = 0`) and silently omit value transfers carrying non-zero internal opcodes. All treasury, validator, and grant ledgers in this repository audit `in_op != 0` flows symmetrically across both inflows and outflows (recovering Tonstakers v2 unstakes, legacy reserve outflows, and auction settlements). |
| **Canonical Tether `USDt` Only** | All stablecoin accounting filters strictly on canonical Tether USDt on TON and Ethereum, discarding unsolicited scam or spoof tokens. |
| **Live TVM Liquid-Staking Valuation** | Liquid-staking tokens are valued strictly via on-chain TVM contract getters rather than thin DEX quotes: Hipo `hGRAM` via `get_treasury_state` (`1.21608843 GRAM/hGRAM`) and Tonstakers v2 `tsTON` via `get_pool_full_data` (`1.00733272 GRAM/tsTON`). |
| **Exchange Deposit Tag Cardinality Gate (`global_n <= 20`)** | Exchange deposit addresses or memos touched by more than 20 distinct senders across 7-year mainnet history are strictly quarantined as shared omnibuses and never used for entity attribution. |

### 1.1 Price-Valuation Waterfall & Core Statistical Formulas
Because Binance listed `TONUSDT` perpetual futures on **March 1, 2024** and `TONUSDT` spot on **August 8, 2024** (migrating to `GRAMUSDT` spot in July 2026), historical USD valuation uses an explicit three-tier daily waterfall with zero missing dates:
1. **Pre-Binance Daily Closes (`2022-05-30` to `2024-02-29`):** `MEXC GRAMUSDT` (`155` daily closes in 2022), `KuCoin GRAM-USDT` (`137` daily closes), and `Gate GRAM_USDT` (`294` daily closes), with `CoinGlass/Market` (`$2.32/GRAM`, range `$2.31-$2.33`) anchoring the December 31, 2023 New Year's Eve transfer.
2. **Binance Futures Daily Candles (`2024-03-01` to `2026-12-18`, `1,023` daily candles):** Used for June 26, 2024 (`$7.6312`) and August 6, 2024 (`$5.7479`) transfers prior to Binance spot listing.
3. **Binance Spot Daily Candles (`2024-08-08` to `2026-06-30`, `692` `TONUSDT` daily candles; plus `2026-07-02` to `2026-12-18`, `170` post-rebrand `GRAMUSDT` daily candles):** Combined with harmonized `TonAPI v2` daily closes (`2024-01-01` to `2026-12-18`), yielding **1,664 gap-free daily closes** from May 30, 2022 through December 18, 2026. Live Dec 18, 2026 balance-sheet valuations use the round `$0.7500` live spot anchor, while the 22-wallet TON Foundation runway (`$771,724.00` = `$445,794.00` USDt + `$325,930.00` for `433,971.15` GRAM/hGRAM) reflects the exact Dec 18, 2026 Binance daily close tick (`$0.75104/GRAM`; `$771,272.36` at `$0.7500`).

Core mathematical formulas enforced across datasets and scripts:
- **Monthly OHLC4 TWAP:** `TWAP(m) = (1 / N_m) * sum_{d in m} ((Open_d + High_d + Low_d + Close_d) / 4)` across all trading days `d` in billing month `m`.
- **Transfer-Day `GRAM`-Equivalent (`GRAM-eq`):** `GRAM_eq = GRAM_native + sum_i (USDt_i / P_close(d_i))`, converting each stablecoin transfer `i` at its exact transfer-day daily close `P_close(d_i)`.
- **Five-Axis Conservative Likelihood Ratio (`LR >= 649.8x`):** For `0 / 1,945` independent active control matches, the exact one-sided 95% Clopper-Pearson upper bound on false-positive rate is `p_upper = 1 - 0.05^(1/1945) = 0.0015390`, giving `LR >= 1 / p_upper = 649.77x` (`>= 649.8x`), alongside exact non-parametric pair coincidence probability `p = 1 / C(1947, 2) = 5.279e-7`.

### 1.2 Shipped Raw Tables vs. Derived Summary Provenance
Every flagship figure is reproducible from the 12 shipped CSVs (`2,932` rows), with transparent distinction between raw row-level exports and derived summaries of multi-gigabyte upstream corpora:
- **Shipped Row-by-Row (Cold-Recomputable Directly From CSVs):** All `19` reserve-to-Telegram transfers (`tx_hash`, `amount_gram`, spot & OHLC4 TWAP); `17` basechain donors + `17` dormant sisters + `8` non-giver inflows; `2,291` five-axis benchmark wallets (`1,947` active); `50` TON + `1` ETH Foundation wallets; `31` monthly payee/spend rows + `15` surviving Dec 2026 payees; `11` Telegram core wallets + `52` sovereign validators + `12` monthly Stars rows + `3` Durov firewall wallets; `171` frozen + `9` escaped Feb 2027 wallets + two-cycle validator coalitions; `18` leadership wallets + Seoul 3-hop chain; `78` primary off-chain archive rows (including all `8` individual Swiss SHAB peer foundations `ARC-071..ARC-078`); `18` bond/NPORT-P/dealer rows; and `16` official statements.
- **Derived Summaries of Large Raw Corpora (Documented With Exact Parameters):** Individual raw BoC payloads (`105,420` decoded external-in BoCs across `1,947` wallets; `4,000` raw 2020 PoW BoCs), `6,200+` individual circadian external-in timestamps & `100,000`-trial Monte Carlo shuffles, the `1,664`-day price series and tx-level `T1-T6` grant classifications, full texts of `78` U.S. SEC filings (`0/78` reserve disclosures), and the six-surface silence corpus (`8,034` TG channel posts + `1,158,363` local chat messages) are shipped as audited per-wallet, per-cohort, or per-tier summary tables due to multi-gigabyte raw size.

---

## 2. Genesis Provenance & 17 Basechain Reserve Donors (4,000 Raw PoW BoCs)

Episode 1 audited all `248 / 248` summer 2020 Large Giver wallets (`4,800,000,000.00 GRAM`, `48,000` solves, `0.00 GRAM` drift) and separated two non-overlapping industrial farms:
- **Telegram's summer 2020 genesis farm:** `158` wallets capturing `4,345.00M GRAM` (`90.52%`), including `9,875` consecutive payouts (`987.50M GRAM`) during a `9.60`-day pre-mining monopoly ending `2020-07-16T04:32:57Z`.
- **The Gram Vault / Blackmoon syndicate:** `84` wallets capturing `419.40M GRAM` (`8.74%`).
- **Core protocol bootstrap & solo miners:** `2` core developer wallets (`30.30M GRAM`) and `4` solo miners (`5.30M GRAM`).

To close the final provenance gap on the `17` early basechain `wallet_v1r3` donors that sent `106.90M GRAM` into the original 2022 Ecosystem Reserve (`0:21137b0b...`), we decoded **4,000 live raw `0x4d696e65` Proof-of-Work submission BoCs** covering all `17/17` basechain donors (`n = 96`), `17` dormant basechain sister wallets (`n = 113`), the second syndicate (`n = 206`), and the masterchain genesis farm (`n = 3,370`):

1. **Monopoly-window capture:** `9 / 17` basechain reserve donors (`62.10M GRAM` mined total through July 26) won **`22.30M GRAM` across `223` blocks** strictly inside Telegram's 9.6-day July 2020 pre-mining monopoly before `2020-07-16T04:32:57Z`, before the first external solo miner won a payout.
2. **Scripted deployment bursts:** Five automated bursts deployed them in `16` to `24` seconds with zero-overlap shift handoffs.
3. **PoW expiry timing separation:** Median expiry (`894.0s`) matches Telegram's dormant basechain sister wallets (`894.0s`, Kolmogorov-Smirnov `D = 0.054`, `p = 0.998`; Mann-Whitney `z = -0.65`, `p = 0.514`) while separating sharply from the second syndicate's `897.0s` pipeline (Mann-Whitney `z = -5.44`, `p = 5.43e-8`; KS `D = 0.334`, `p = 5.64e-7`).
4. **Sovereign single-transfer custody:** `16 / 17` basechain reserve donors executed literally one outbound transaction in 6.4 years (`seqno = 1`, `send_mode = 3`), and all `17 / 17` dormant sister wallets still hold `100.55M GRAM` (`100,546,303.28 GRAM`) untouched as of December 18, 2026.
5. **Active reserve multisig non-giver audit:** `81.46%` (`4.87M GRAM`) of non-giver inflows into the active reserve multisig (`0:ccae1e65...`) were own-coin round-trips from Foundation hubs and Hipo unstakes, plus `457,100 GRAM` in own validator yield. An external `500,750 GRAM` transfer from market maker Wintermute (`0:d0a7db3c...`) is strictly quarantined as an external omnibus inflow and excluded from the genesis-farm numerator.

Combining every vault yields **`99.8577%` (`747.39M / 748.46M GRAM`) direct genesis-farm provenance** (`99.9108%` including own staking yield; worst-case fungibility floor `>= 99.8373%` direct), against **`0.0000%` (`0.0000 GRAM`)** from the Gram Vault / Blackmoon syndicate.

---

## 3. The 1,947-Wallet / 105,420-TX Five-Axis Offline Signing Benchmark (`0 / 1,945` Controls)

No Ed25519 signing keys are shared between the reserve vaults and Telegram's corporate cold treasury (verified across `26` core public keys, `66.8M` indexed deployments, and `1,196` live cross-version/cross-workchain `StateInit` probes with `100%` calibration recall and `0` hidden cross-entity siblings, `0` plugins/extensions, and `0` `SETCODE` upgrades). Instead, we tested whether the single-key cold reserve (`0:66cd6e30...`) and Telegram's **sole main corporate cold treasury** (`0:8c397c43...`, holding `49.12M GRAM` liquid today and receiving all `748.46M GRAM` from the reserves - distinct from the untouched `109.63M GRAM` Ads wallet `0:5e69bec3...` and automated hot contracts) share an exclusive offline signing ceremony.

### Non-Selective Control Universe & Window-Scan vs. Full-History Reconciliation
To avoid cherry-picking, we ran a broad network-wide scan of **2,291 high-value mainnet wallets** spanning major exchanges, foundations, staking hubs, market makers, and top holders, successfully decoding **105,420 raw external-in BoCs across 1,947 active wallets** (`2` targets + `1,945` independent controls, including `516` matched `wallet_v3r2` controls using the default `subwallet_id = 698983191`).

To guarantee apples-to-apples scoring across all `1,947` wallets, [five_axis_1945_wallet_benchmark.csv](data/onchain/five_axis_1945_wallet_benchmark.csv) records each wallet's **standardized cross-wallet scan window** (up to 400 recent external-in txs per wallet, yielding `11` txs on the cold reserve and `375` txs on Telegram's cold treasury: median offline carry delay `970.5s` / `404.0s`, `87` shared-expiry async pairs, `6` / `194` strict `<= 43,200s` txs, and lifetime pre-shift `max_ttl = 86,260s` / `171,939s` before transitioning from `+24h` to `+12h`). The dedicated deep-history BoC audit of the two targets below decodes **100% of Telegram cold treasury's lifetime `595` external-in transactions** (`244/244` fixed-TTL offline batches: `5/5` on the cold reserve at median `852s` and `239/239` on Telegram's cold treasury at median `204s`, `113` shared-expiry batches covering `451/595` txs, and `0/332` post-shift txs exceeding `43,200s`). Both the standardized window scan and full-history audit yield identical `2/2` target vs `0/1,945` control separation.

### Explicit Separation of Raw 12-Hour Expiry (OKX / OKJ Control)
Raw 12-hour transaction expiry is **not** unique on TON and is never cited in isolation: `157 / 1,945` control wallets (`8.072%`) emit roughly 12-hour windows, and **`152 / 157` (`96.8%`) belong to OKX and OKJ automated exchange fleets**. Byte-level decoding cleanly separates all `152 / 152` OKX/OKJ wallets from the offline ceremony:
- **OKX Fleet A (`83 / 83`):** Runs `highload_v3r1` (`subwallet_id = 4269`) automated Jetton sweepers (different contract architecture).
- **OKX Fleet B (`69 / 69`):** Runs `wallet_v3r2` hardcoded to **`+12 hours and 10 minutes` (`+43,800s`)** with a **`14.0s` median online signing delay** (`69/69` exceed `43,200s`; `0/152` match strict `<= 43,200s`).

### The Five-Axis Offline Ceremony (`0 / 1,945` Control Matches)
Both the single-key cold reserve and Telegram's cold treasury simultaneously satisfy all five operational and byte-level axes:
1. Standard `wallet_v3r2` bytecode with default `subwallet_id = 698983191` and `send_mode = [3]` message routing.
2. Strict `<= 43,200s` (12-hour) expiry ceiling (`0/332` post-shift transactions exceed `43,200s`; max observed `42,672s` on cold reserve and `43,133s` on cold treasury) after transitioning from `+24h` windows.
3. Strictly positive offline carry delays (`244 / 244` full-history batches: `5/5` on the cold reserve at `140s-3,510s`, median `852s`; `239/239` on Telegram's cold treasury at `62s-14,477s`, median `204s`).
4. Bit-identical `valid_until` expiry timestamps binding small `10 GRAM` or `1 GRAM` test transactions to multi-million-GRAM main transfers signed in the same offline session (`4/4` withdrawals on the cold reserve; `113` full-history batches spanning `451/595` transactions on Telegram's cold treasury).
5. Joint presence across all five traits: **`0 / 1,945` control wallets match** (exact non-parametric pair probability `p = 1 / C(1947, 2) = 5.279e-7`, conservative Clopper-Pearson 95% likelihood ratio `>= 649.8x`; **`0 / 516` matched `wallet_v3r2` peers**, `p = 7.468e-6`).

*(Note: Four raw unsolicited scam-jetton rows carrying opcode `0xefe46d54` hit the cold reserve on May 27, 2026; raw transaction checks confirm the cold reserve signed zero transactions that day and those rows are excluded as unsolicited spoofs.)*

---

## 4. Working-Clock Analysis (`>6,200` TXs), 100,000-Trial Monte Carlo & `$83.33M/mo` TWAP Formula

### Six-Hour Working-Clock Split
Decoding timestamps across **more than 6,200 signed external-in transactions** across 25 cohorts (deduplicated into 30-minute signing slots, tested with 2,000-permutation Watson `U^2` circular statistics and 5,000-iteration day-block bootstraps):
- **TON Foundation operating desk:** Main operating multisig (`n = 327`, peak `07:40 UTC`, `0 / 327` signatures during `17:00-23:00 UTC`, weekend/weekday ratio `0.01`) and its rotating seat on the active reserve multisig (`n = 442`, peak `08:15 UTC`) run Monday through Friday on an Asia-Pacific and early-Dubai schedule.
- **Reserve permanent anchors & Telegram cold treasury:** The active reserve multisig's two permanent anchor signers (`n = 86`, peak `14:02 UTC`, weekend/weekday ratio `0.26`, `27/86 = 31.4%` of signatures inside `17:00-23:00 UTC` where TON Foundation logged `0/327`) and the September 2023 sister vault (`n = 61`, peak `12:22 UTC`) operate `6.1` to `6.4` hours later without daylight-saving shifts, matching Telegram's cold treasury (`n = 202`, peak `14:56 UTC`, `61/202 = 30.2%` in `17:00-23:00 UTC`; Watson `U^2 = 0.1277`, `p = 0.179`) while separating from TON Foundation at **`p < 1e-9`** (`Watson U^2 = 1.3141`).

### 100,000-Trial Block-Shift Monte Carlo & New Year's Eve Handshake
- **Causal replenishment chains:** Three reserve-to-Telegram top-up chains (`17.78h` cold reserve refill before July 2025's TONX wire; `26.31h` May 4-5, 2026 replenishment where the active multisig queued a 6-validator unstake `83` minutes *before* Telegram finished locking `200M GRAM`; and `23.13h` cold reserve refill before May 31's final wire) were tested against **100,000 uniform circular block-shift permutations**, rejecting independent timing at **`p_max = 2.00e-5`** (`2/100,000`) and `p_sum = 9.00e-5`. A `+14`-day non-causal negative control cleanly passes the null (`p = 0.425`).
- **New Year's Eve 2023 handshake:** On December 31, 2023 at `14:21:10 UTC`, after staging funds for `110` days, the relay wired `285.11M GRAM` (`$661.46M`) to Telegram's cold treasury with typo memo `'Trasferring funds to cold storage'`. Exactly **`1,028` seconds** (`17m 08s`) later, Telegram's Fragment wallet swept `12.56M GRAM` to the identical vault with `'Transferring to cold storage'` (uniform 110-day coincidence `p = 2.16e-4`).

### `$83.33M/Month` (`$1.00B/Year`) Average-Price Settlement Formula
Evaluating all `11` monthly 2025 settlement units wired by the active reserve multisig (`21.58M GRAM` in early 2025 up to `53.39M GRAM` across May 2026's two-part catch-up for December 2025) against billing-month **Binance daily OHLC4 average prices** (`692` `TONUSDT` spot daily candles `2024-08-08..2026-06-30` + `170` `GRAMUSDT` spot candles `2026-07-02..2026-12-18` + `1,023` futures daily candles `2024-03-01..2026-12-18`) collapses raw GRAM coefficient of variation (`31.62%`) **`33.38`-fold** to **`0.947%`** (`$83.10M +/- $0.79M/month`, within `0.28%` of `$83,333,333.33 = $1.00B/12`; log-log `R^2 = 0.99883`, `0 / 100,000` random price permutations, `p < 1e-5`). The opening `55.01M GRAM` wire on January 15, 2025 equals `$333.34M` at December 2024's average price (`4.0001 x $83.333M`, off by `0.003%`).

---

## 5. `tontech.io` 2,591-Day Supply-Oracle Audit

Extracting all **2,591 daily snapshots** from `https://tontech.io/api/v2/status` (the Moscow-time `+03:00` oracle feeding CoinMarketCap and CoinGecko) and joining them against on-chain reserve flows proves:
- **`12 / 12` exact-event drops (`+/-24h`, `0` competing candidates):** Every monthly wire from the active reserve multisig into Telegram's cold treasury dropped reported circulating supply the next day by the exact wire size.
- **Asymmetric lock classification:** The feed hardcodes Telegram's cold treasury (`0:8c39...`) as excluded from circulating supply, yet counts both the single-key cold reserve (`248.22M GRAM`) and `149.10M GRAM` in 4-year-locked TONX PIPE tokens as circulating.
- **2026 inflation jump:** Total supply grew `+153.53M GRAM` (`5,148.54M -> 5,302.07M` across Dec 17, 2025 to Dec 17, 2026, **`+2.98%/yr`**; `5,303.14M` on Dec 18), roughly five times the `0.35%-0.61%` annual rates of 2020-2025.

---

## 6. 4.5-Year `T0-T6` Grants, TON Society & Sponsorships Census (`50` Wallets, `1,664` Daily Closes)

Auditing **all 50 TON Foundation, Grants, Bounties, Hackathon, legacy, and Reserve wallets** from **May 30, 2022 through December 18, 2026** against **1,664 gap-free daily market closes** (MEXC/KuCoin/Gate pre-2024 + harmonized TonAPI v2/Binance 2024-2026, per §1.1), **4,443 live non-zero-opcode contract scans**, and TON Foundation's canonical Ethereum wallet (`0x8cbd345cc700991b2ee84d48d02C1A9521E2B618`, `$3.19M` external):
- **Internal round-trip netting:** Stripped `447.11M GRAM` and `$70.72M USDt` in intra-cluster transfers, `47.71M GRAM` and `$5.49M USDt` in staking/DeFi returns, and a `$2.00M` May 21, 2025 58-minute Copper self-bounce.
- **Accounting tiers (`T0` through `T6`):**
  - **Dedicated grants, bounty, and hackathon wallets (12, native GRAM only):** `1.14M GRAM` / `$2.92M` (`0.67%` of `170M` pledge; `WALLET_33`'s `$13,366.00` external USDt in 2025-2026 is booked inside `T1` to prevent double-counting).
  - **All pure external developer grants (`T1`):** `3.48M GRAM` + `$2.96M USDt` = `$16.91M` (`4.56M GRAM-eq`, `2.68%`).
  - **Developer grants + TON Society (`T2`):** `4.22M GRAM` + `$5.34M USDt` = `$21.44M` (`6.04M GRAM-eq`, `3.55%` direct / `3.56%` rounded sub-tier sum; `123.9x` smaller than Telegram's pipe).
  - **All grants + TON Society + sponsorships/events (`T3`, Headline Census):** **`4.41M GRAM` + `$7.17M USDt` = `$23.72M` (`6.98M GRAM-eq`, `4.10%` of `170M`)** - `107.3x` smaller than Telegram's `748.46M GRAM`.
  - **Broadest operating ceiling (`T4`)** *(adding Open League, Earn, bounties, RSquad, TOP, cold retainer)*: `28.69M GRAM` + `$20.20M USDt` = `$169.72M` (`36.82M GRAM-eq`, `21.66%`).
  - **Absolute upper bound (`T6`)** *(adding `37.21M GRAM` opaque lockups + `$3.19M` ETH)*: `65.90M GRAM` + `$23.39M USDt/USDC` = `$250.62M` (`76.16M GRAM-eq`, `44.80%`).
- **Off-chain fiat boundary:** Separate from direct builder transfers, Foundation and reserve hubs sent `68.10M GRAM` (`$190.66M` spot) to exchange, Copper, and OTC desks (plus `9.00M GRAM` to Binance Launchpool), funding the `$61.70M` on-chain USDt treasury plus any unobservable Swiss fiat invoices, legal bills, or cash grants.
- **September 16, 2026 bug-bounty classification:** All `16 / 16` recipients of the `$350,800` September 16 batch (`shiny-giraffe.ton`, `tonfuse.t.me`, and peers) were verified external security bug-bounty / `contest.com` researchers, never misclassified as staff layoffs (though external bounties also dropped to `$0.00` in October-December 2026).

---

## 7. Off-Chain SEC EDGAR, Swiss SHAB, Dubai VARA & Corporate Registry Audits

1. **SEC EDGAR `Form NPORT-P` & Bond Venues:** Audited all `3` Bloomberg `OpenFIGI v3` Telegram bonds (`XS2317279060`, `BBG01HDMDM78`, `XS3081780648`), `10` European/offshore bond venues, `41/41` 2026 TONX and AlphaTON filings, global SEC EDGAR EFTS full-text searches, and all quarterly `Form NPORT-P` / `N-CSR` / `N-CSRS` filings for Blackstone Alternative Investment Funds (`CIK 0001557794`) and BlackRock HPS Credit Strategies Fund (`CIK 0001752019`) from Q2 2025 through Q3 2026.
2. **78-Filing U.S. SEC Disclosure Audit:** Full-text audit across `78` unique U.S. SEC filings (`28` TONX, `24` AlphaTON, `26` crypto ETFs including 21Shares `TKNS`, Valkyrie-CoinShares, ProShares, and Cryptex `BAGZ`) confirming `0 / 78` disclosures of the Ecosystem Reserve vaults, September 2023 sister vault, or February 21, 2027 `1.081B` unlock, contrasted against explicit SUI/SEI ecosystem reserve disclosures in peer ETF prospectuses.
3. **740/740 *SEC v. Telegram* Federal Docket Closure:** Full audit of all `740` cataloged public PDFs (including `285` OCR'd scanned exhibits), cross-checking Steve Yun (`Dkt. 122-54`, `122-99`, `187-9`), Koinvestor (`Dkt. 201-9`), Final Judgment (`Dkt. 242.0`), and negative controls (`Dkt. 222-12` confirming `0/740` hits for Kingsway Capital or Manuel Stotz).
4. **Swiss `SHAB` 311-XML Peer Benchmark:** Parsed `311` raw official Swiss gazette XML filings across `8` peer Swiss crypto foundations (shipped individually as `ARC-071..ARC-078` in [primary_documents_and_archives.csv](data/offchain/primary_documents_and_archives.csv), including `3` audited by Copartner Revision AG and `1` domiciled at Sielva Management SA), computing exact days from SHAB incorporation publication to federal supervision under Switzerland's Federal Department of Home Affairs (Bern): peer median `86.5` days (range `74-324` days) versus `653` days (`7.55x` median) for `The Open Network Stiftung` (`CHE-418.000.792`).
5. **Dubai VARA & Global Unincorporated Census:** Live scan of Dubai VARA's public register (`784,225 B` HTML, Dec 18, 2026) confirming `0 / 13` licensed TON/GRAM vehicles; accurate citation of the July 7, 2025 joint UAE ICP/SCA/VARA Golden Visa repudiation; multi-jurisdiction registry checks (`SHAB`, `Zefix`, `GLEIF`, `SEC EDGAR`, `UK Companies House`, `VARA`) establishing `6 / 10` headline vehicles hold zero publicly disclosed corporate registration.
6. **Six-Surface Official Silence Audit (Nov 3, 2023 - Dec 18, 2026):** Audited `14` Telegram channels (`8,034` live posts), `1,158,363` local chat messages, `269` GitHub API sweeps across `8` organizations, `1,297` archived `tonresear.ch` topics, `1,883` resolved X posts, and `111+` YouTube transcripts, confirming `0` official explanations of cold-reserve control, the single-key downgrade, or the `$2.33B` Telegram flows.

---

## 8. Standing Attribution Firewalls & What We Could Not See

Every dataset, script, and narrative claim enforces six strict epistemic boundaries:

1. **Zero Personal Enrichment of Pavel Durov:** Strictly **`0.0000 GRAM` and `$0.00 USDt`** flowed from any Ecosystem Reserve vault, TON Foundation wallet, Telegram corporate treasury, Fragment, Stars contract, or Believers Fund into Pavel Durov's three verified personal wallets (`0:d8cd999f...`, `0:a355d7c7...`, `0:45502481...`), and `0.0000 GRAM` moved from Pavel Durov to GRAM Foundation.
2. **Operational Continuity vs. Formal Legal Title:** Shared five-axis offline signing tooling (`0/1,945`), aligned working hours (`p = 0.179` vs TF `p < 1e-9`), synchronized refills (`p_max = 2.00e-5`), the `$83.33M/mo` average-price formula (`R^2 = 0.99883`), and `99.86%` genesis-farm provenance establish unified operational infrastructure and circular self-funding. Without unredacted off-chain contracts, they do not establish formal paper title to the single-key cold reserve; its **`248.22M GRAM` is excluded from Telegram's corporate balance sheet throughout this repository**.
3. **Private Regulation S Statements & Offshore Bondholders:** Telegram's FY2025 and H1-2026 financial statements remain behind private Reg S NDAs; paywalled *Financial Times* sub-lines are cited strictly as press-reported bondholder figures; U.S. `Form NPORT-P` filings cover only regulated U.S. `1940-Act` funds (`$5.72M` / `0.34%` of the `$1.70B` issue), not offshore accounts at BlackRock, Mubadala, or Citadel.
4. **Exchange KYC Ceilings (Max Crown & Seoul Triangle):** On Zug's `$10.04M USDt` payroll flows into OKX (`2` senders) and Bybit (`3` senders) deposit accounts linked to Max Crown's wallet, on-chain evidence stops at exchange KYC walls; we assert neither beneficial ownership of those exchange accounts nor theft, framing the record strictly as a Swiss non-profit governance, apparent commingling, and Deel/Coinbase disclosure contradiction. Likewise, on October 11, 2026's `3h 07m 45s` Seoul transfer chain, Liam im's wallet remains unactivated with zero links to GRAM Foundation or `mix-ton`, and no claim is made that Koinvestor is TVM Ventures's undisclosed miner.
5. **Unactivated Frozen Mega-Safe Private Keys:** Across `303,800` `StateInit` key derivations, `0 / 33` frozen `ConfigParam 44` masterchain safes (`1,081.09M GRAM`) matched any active on-chain public key. No blockchain scan can prove prior to `2027-02-21T06:00:00Z` whether their private keys survive or were lost.
6. **Legal Entity Separation & Unadjudicated Litigation:** Telegram Group Inc. / Telegram Messenger Inc. and Nasdaq-listed TON Strategy Co. (`TONX`) are distinct legal entities. Shared Swiss fiduciary or board roles (e.g., Bastion Digital AG and The Open Network Stiftung) do not by themselves prove common ownership. Pending civil shareholder suits involving `TONX` are unadjudicated allegations, and Manuel Stotz executed `0` `Form 4` stock sales.
