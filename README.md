# Telegram's Self-Funded Miracle: How $2.33B in TON's "Ecosystem" Reserves Turned Losses Into Profit

This repository contains the on-chain datasets, primary off-chain documentary archive, bond and SEC filing tables, public-statement audit ledger, visual exhibits, and zero-dependency Python verification scripts backing *Telegram's Self-Funded Miracle: How $2.33B in TON's "Ecosystem" Reserves Turned Losses Into Profit* (Episode 2 of the Rivol Research TON investigation). Full statistical and accounting methodology, price-valuation waterfall, KYC ceilings, and attribution boundaries are documented in [METHODOLOGY.md](METHODOLOGY.md); one-click links to every primary filing, archived post, on-chain receipt, CSV table, and visual exhibit live in [RECEIPTS.md](RECEIPTS.md).

## Quickstart Verification

All scripts require Python 3.10+ standard library only (zero external packages, zero API keys).

```bash
# Verify all 12 CSV datasets (2,932 rows), statistical recomputations, hygiene & SHA-256 digests
python scripts/verify_offline.py

# Cross-check 42 flagship TON TXs (Acts I-V), 14 wallets, ConfigParam 44, ETH wallet, SEC EDGAR, GitHub, Wayback, GLEIF & SHAB
python scripts/verify_live.py

# Optional: also poll live mutable telemetry (tontech.io supply, Bondfish dealer quote, RDAP)
python scripts/verify_live.py --include-live-telemetry

# Verify cryptographic digests directly
sha256sum -c SHA256SUMS.txt
```

Sample offline output:

```text
[PASS] Exact 748,459,573.60 GRAM ($2,328,722,229.63) conservation across 19/19 reserve transfers (gram=748,459,573.60, usd=$2,328,722,229.63)
[PASS] Recomputed 11-unit 2025 TWAP directly from raw transfers (mean=$83.10M, SD=$0.79M, R^2=0.9988, 33.4x CV collapse)
[PASS] Five-axis offline signing benchmark: 105,420 txs, 2/2 targets match vs 0/1,945 controls
[PASS] Exact $3,990,000,000.00 cash / $4,050,000,000.00 face across 4 bond issuances
[PASS] Exact 1,081,402,573.83 GRAM across 171/171 frozen Feb 21, 2027 unlock wallets
[PASS] 100% SHA-256 cryptographic match across all sealed files (mismatches=0)
FINAL AUDIT RESULT: 100% PASS (81 PASSED, 0 FAILED, 0.00 DRIFT, 0 OPSEC LEAKS)
```

## Key Findings Scorecard

| Forensic Pillar | Headline Figure | Primary Proof |
|---|---:|---|
| Reserve-to-Telegram Pipe (19 transfers) | `748.46M GRAM` (`$2.33B`) | `353.32M` sister vault + `395.14M` active multisig; `0.00` open-market buys |
| Reserve Genesis Provenance | `99.86%` genesis farm | `0.0000%` syndicate; `17` basechain donors (`106.90M`) + `17` sisters (`100.55M`) |
| Five-Axis Signing Benchmark | `0 / 1,945` controls | `105,420` decoded external txs across `2,291` wallets (`1,947` active) |
| Active Reserve Working Clock | `+6.1h to +6.4h` shift | `6,200+` txs; `p < 1e-9` vs Foundation, `p = 0.179` vs Telegram treasury |
| Causal Replenishment & `tontech.io` | `12 / 12` supply drops | `100,000`-trial block-shift Monte Carlo `p = 2.00e-05`; `2,591`-day tape |
| 4.5-Year Grants & Sponsorships (`T3`) | `$23.72M` (`4.10%` of pledge) | `6.98M GRAM`-equiv across `50` TON + `1` ETH Foundation wallets (`1,664` daily closes) |
| Live Foundation Runway & Payees | `$771,724` / `15` payees | Down `-90.1%` from `151` payees (`Nov 2024` peak); `$10.04M` Zug router to Crown-linked CEX |
| Telegram 2026 Treasury & Stars | `438.21M GRAM` (`$372.82M`) | `52` sovereign validators (`220.89M`); `$298.12M` Stars (`1,424,363` withdrawals; `-54.79%` YTD MTM) |
| Bond Exits & Live Dealer Tape | `89.5c` (`12.85%` YTM) | Blackstone (`Q4 2025`) & BlackRock HPS (`Q2 2026`) `100%` exits on SEC `NPORT-P` |
| Corporate & Governance Audit | `653d` Swiss lag / `0 / 13` VARA | `8` Swiss SHAB peers (`74d-324d`, median `86.5d`, `7.55x`); `6 / 10` unincorporated vehicles; `0 / 78` SEC |
| February 21, 2027 Unlock Overhang | `1,081.40M GRAM` (`$811.05M`) | `171` frozen wallets (`155.0x` 4.5-yr grants; `4.28x` remaining reserves; `+36.96%` supply) |

## Repository Map & Data Dictionary

All `12` canonical CSVs (`2,932` data rows total: `2,820` on-chain + `112` off-chain) use strict UTF-8 encoding with exact on-chain addresses, hashes, timestamps, and archive URLs. Datasets are labeled by provenance (**Raw Row-Level** = every audited entity/transfer row shipped directly for cold recomputation; **Derived Summary** = aggregated from large multi-gigabyte upstream corpora documented in [METHODOLOGY.md](METHODOLOGY.md)).

### On-Chain Datasets (`data/onchain/` - 9 files, 2,820 rows)

| File | Rows | Provenance | Key Columns | Scope |
|---|---:|---|---|---|
| [reserve_pipe_748m_transfers.csv](data/onchain/reserve_pipe_748m_transfers.csv) | 34 | Raw Row-Level | `transfer_seq`, `timestamp_utc`, `source_address`, `destination_address`, `amount_gram`, `spot_usd_value`, `billing_month_ohlc4_twap_usd`, `tx_hash` | All 19 reserve-to-Telegram transfers (`748.46M GRAM` / `$2.33B`), `$83.33M/mo` TWAP formula, Fragment sweeps, `0.00` CEX buys |
| [ter_17_basechain_donors_and_roundtrips.csv](data/onchain/ter_17_basechain_donors_and_roundtrips.csv) | 46 | Raw Row-Level + PoW Summary | `section`, `wallet_address`, `monopoly_wins_count`, `lg_mined_gram`, `wired_to_reserve_gram`, `live_balance_dec18_gram`, `median_pow_expiry_sec` | 17 basechain reserve donors (`106.90M`), 17 dormant sisters (`100.55M`), 8 non-giver inflows, weighted `99.86%`/`99.91%` provenance (4,000 PoW BoCs summarized per wallet) |
| [five_axis_1945_wallet_benchmark.csv](data/onchain/five_axis_1945_wallet_benchmark.csv) | 2,291 | Raw Wallet-Level (105,420 TXs Aggregated) | `cohort_role`, `wallet_address`, `is_active_decoded`, `decoded_ext_tx_count`, `trait_1..5`, `full_5of5_match`, `okx_online_delay_43800_med_sec` | Full 5-axis offline signing benchmark (`2` targets + `1,945` active controls + `344` passive; `105,420` decoded external txs aggregated per wallet) |
| [five_axis_clock_and_tontech_summary.csv](data/onchain/five_axis_clock_and_tontech_summary.csv) | 36 | Derived Summary + Event-Level | `section`, `record_id`, `date_or_span_utc`, `metric_primary_count_or_gram`, `utc_peak_hour_or_delta`, `window_17_23_utc_share_or_pct`, `statistical_test_p_value` | Circadian working-clock profiles (`6,200+` txs summary), 4 causal replenishment chains (`100k`-trial MC summary), `12/12` `tontech.io` supply drops |
| [tf_50_wallets_grants_2022_2026.csv](data/onchain/tf_50_wallets_grants_2022_2026.csv) | 61 | Wallet-Level + Derived Tier Summary | `record_type`, `tier_or_rank`, `wallet_address`, `external_gram`, `external_gram_spot_usd`, `external_usdt_or_usdc_usd`, `combined_spot_usd`, `gram_equivalent_at_spot` | Complete `50` TON + `1` ETH Foundation wallet perimeter at tx-day historical spot, `T0-T6` accounting tiers (`$23.72M` `T3`; derived from tx-level ledger & 1,664 daily closes), `$771,724` live runway |
| [tf_monthly_payees_and_crown_2024_2026.csv](data/onchain/tf_monthly_payees_and_crown_2024_2026.csv) | 52 | Raw Monthly + Payee-Level | `section`, `period_or_record_id`, `date_or_month_utc`, `unique_external_payees_ge500`, `total_net_usdt_spend`, `external_grants_and_society_usdt`, `zug_router_to_crown_okx_bybit_usdt` | 31-month payee/spend decay (`June 2024 - Dec 2026`), 15 surviving Dec 2026 payees (`$204,533`), `$10.04M` Zug router to Crown-linked CEX accounts |
| [telegram_2026_treasury_stars_validators.csv](data/onchain/telegram_2026_treasury_stars_validators.csv) | 84 | Raw Wallet/Validator + Monthly Stars | `section`, `record_id`, `wallet_address`, `amount_gram`, `spot_usd_value`, `usdt_amount`, `combined_usd_value`, `tx_or_unit_count` | Telegram 11 core wallets, `52` sovereign validators (`220.89M`), 12-month Stars burns (`$298.12M`, `1,424,363` withdrawals), `0.0000` Durov personal firewall |
| [feb2027_unlock_and_validators.csv](data/onchain/feb2027_unlock_and_validators.csv) | 193 | Raw Wallet-Level + Coalition Summary | `section`, `record_id`, `wallet_address`, `account_status`, `unlock_timestamp_utc`, `balance_or_stake_gram`, `cycle_a_share_pct`, `cycle_b_share_pct` | All `171` frozen Feb 21, 2027 wallets (`1,081.40M GRAM`), `9` escaped wallets, unlock multiples, live two-cycle validator coalition shares |
| [insider_18_tgwallets_and_gram_foundation.csv](data/onchain/insider_18_tgwallets_and_gram_foundation.csv) | 23 | Raw Wallet & Event-Level | `section`, `record_id`, `person_or_entity`, `wallet_address`, `live_balance_gram`, `gram_foundation_donated_gram`, `event_timestamp_utc` | 18 official leadership `tg-wallet` attributions, unincorporated GRAM Foundation (`$16.32K`), Seoul Sunday `stGram` triangle (`1 / 460 / 1 GRAM`) |

### Off-Chain Datasets (`data/offchain/` - 3 files, 112 rows)

| File | Rows | Provenance | Key Columns | Scope |
|---|---:|---|---|---|
| [primary_documents_and_archives.csv](data/offchain/primary_documents_and_archives.csv) | 78 | Raw Primary Index (incl. 8 Swiss SHAB Peers) | `record_id`, `category_group`, `category`, `registry_or_docket_id`, `document_date_utc`, `primary_url`, `archive_url`, `verbatim_quote_or_excerpt` | 70 master off-chain evidence records (SEC `NPORT-P`/`497`/`10-Q`/`Dkt. 242.0`, Swiss SHAB, UAE VARA/ICP/SCA, Wayback, GitHub, YouTube) + `8` Swiss SHAB peer foundation rows (`ARC-071..ARC-078`, `74d-324d`, median `86.5d`, `7.55x`) |
| [bond_xs3081780648_and_nport_exits.csv](data/offchain/bond_xs3081780648_and_nport_exits.csv) | 18 | Raw Filing & Quote-Level | `entry_id`, `section`, `isin_or_figi`, `issue_or_report_date_utc`, `par_or_principal_usd`, `cash_proceeds_or_fair_value_usd`, `price_pct_of_par`, `ytm_pct` | Full `$3.99B` cash / `$4.05B` face bond issuance ledger, 6-quarter Blackstone & BlackRock HPS `NPORT-P` exits, live Bondfish tape |
| [official_statements_and_scrubs.csv](data/offchain/official_statements_and_scrubs.csv) | 16 | Raw Verbatim Record (6-Surface Silence Summarized) | `statement_id`, `record_type`, `speaker_or_surface`, `event_date_utc`, `primary_url`, `archive_url`, `verbatim_quote_or_edit` | Verbatim public promises, 8 deleted transparency posts, `ton.org/grants` DOM scrub, `ton-assets` stealth revert, post-Nov 2023 silence (`8,034` posts / `1.16M` messages summarized) |

Supporting directories: `scripts/` ([verify_offline.py](scripts/verify_offline.py), [verify_live.py](scripts/verify_live.py), [build_sha256sums.py](scripts/build_sha256sums.py)), `figures/` (publication covers, data charts, and documentary receipt plates catalogued in [RECEIPTS.md](RECEIPTS.md)), and root [SHA256SUMS.txt](SHA256SUMS.txt).

## Scope & Epistemic Firewalls

- **No personal enrichment claim against Pavel Durov:** Seven-year tracing of Pavel Durov's three attributed personal wallets records **`0.0000 GRAM` and `$0.00 USDt`** from the Ecosystem Reserve, TON Foundation, or Telegram corporate vaults. This investigation audits corporate accounting, reserve governance, and public disclosure.
- **Operational continuity vs. formal legal title:** Cryptographic signing signatures, working clocks, and causal replenishment prove shared operational infrastructure between Telegram's treasury desk and the Ecosystem Reserve. Operational continuity is not formal legal title; accordingly, the **`248.22M GRAM`** single-key cold reserve is excluded from Telegram's **`438.21M GRAM` (`$372.82M`)** live corporate balance sheet.
- **Governance contradiction, not theft:** The `$10.04M USDt` routed from the Zug operational router to OKX and Bybit deposit addresses linked to Max Crown's wallet is presented strictly as a documented governance, commingling, and public-disclosure contradiction against public claims of automated Deel/Coinbase payroll, not as an allegation of theft or beneficial ownership behind exchange KYC walls.
- **UAE regulatory scope:** On July 7, 2025, UAE federal and Dubai authorities (ICP, SCA, and VARA) issued a joint statement repudiating TON's Golden Visa marketing claims, and zero of 13 named ecosystem entities hold a VARA license; no claim is made that VARA formally sanctioned TON Foundation.
- **Exchange, custodian, and fiat ceilings:** Data cutoff is December 18, 2026. Off-chain fiat settlement records at Swiss banks, Copper, BitGo, OKX, Bybit, and OTC desks sit behind private KYC walls; our `T0-T6` accounting ladder reports every tier transparently from narrowest direct grants (`T0`) to absolute upper bound (`T6`).

## License, Citation & Corrections

Datasets, documentation, and figures are licensed **CC-BY-4.0**; Python scripts under `scripts/` are **MIT** ([LICENSE](LICENSE)). Cite as *Telegram's Self-Funded Miracle - Open-Evidence Repository* (Rivol Research, December 2026). Submit documented factual corrections via GitHub issue or pull request.

Investigation & open-evidence dataset by Rivol Research: [Telegram (@rivolresearch)](https://t.me/rivolresearch) | [X (@realRivol)](https://x.com/realRivol)
