#!/usr/bin/env python3
"""
Telegram's Self-Funded Miracle (Episode 2) - Standalone Zero-Dependency Verifier
================================================================================
Verifies 100% of on-chain datasets, off-chain documentary archives, bond and SEC
Form NPORT-P ledgers, public-statement tables, statistical recomputations,
epistemic firewalls, OPSEC/hygiene gates, and SHA-256 digests using Python 3.10+
standard library only:

  1. Repository structure (zero .zip, zero __pycache__, all 12 CSVs + docs + scripts)
     and 100% cryptographic SHA256SUMS.txt verification (aligned PNG figure globs)
  2. Strict UTF-8, address & TX-hash format validation, live-verified TON Ecosystem
     Reserve (OLD) anchor check, zero secrets, zero local path leaks, and zero
     em/en dashes across ALL 12 CSVs, docs, and scripts (with zero self-exemption)
  3. Exact arithmetic conservation & raw-row recomputations across all 9 on-chain
     CSVs (2,820 rows):
       - reserve_pipe_748m_transfers.csv (19 transfers == 748.46M GRAM / $2.329B;
         recomputed 11-unit TWAP mean/SD/CV/log-log R^2=0.9988 & Jan 15 4.0001x)
       - ter_17_basechain_donors_and_roundtrips.csv (17 donors + 17 sisters +
         223 monopoly blocks + recomputed 99.86% direct / 99.91% w/ yield provenance)
       - five_axis_1945_wallet_benchmark.csv (2,291 wallets, 1,947 active, 105,420 txs)
       - five_axis_clock_and_tontech_summary.csv (18 clock + 4 repl + 12/12 tontech)
       - tf_50_wallets_grants_2022_2026.csv (50 TON + 1 ETH EVM check + recomputed
         T0 12-wallet sum + zero flat placeholder + T0-T6 arithmetic + $771,724 runway)
       - tf_monthly_payees_and_crown_2024_2026.csv (recomputed 2025 & 2025-2026 spend,
         Jul-Dec open grants $2,401.87, DEC26_P01..15 == $204,533, Crown $10,037,519)
       - telegram_2026_treasury_stars_validators.csv (recomputed 438.21M GRAM /
         $44.16M USDt, 1,424,363 Stars withdrawals, Durov 0.0000 GRAM firewall)
       - feb2027_unlock_and_validators.csv (171 frozen == 1,081,402,573.83 GRAM +
         recomputed validator voting shares 57.73% Cycle A / 61.23% Cycle B)
       - insider_18_tgwallets_and_gram_foundation.csv (18 leadership cohort counts,
         Tsivarev $0.08, Seoul 1 / 460 / 1 GRAM 3-hop sequence)
  4. Off-chain documentary, bond & statement audits across all 3 off-chain CSVs
     (112 rows):
       - primary_documents_and_archives.csv (78 unique ARC records, 8 buckets, 100%
         HTTPS, recomputed 8-peer Swiss SHAB median=86.5d & 653/86.5=7.55x ratio)
       - bond_xs3081780648_and_nport_exits.csv ($3.99B cash / $4.05B face + exits)
       - official_statements_and_scrubs.csv (16 unique STMT records, 100% HTTPS)
  5. Standing epistemic firewall & attribution boundary locks.

Usage:
    python scripts/verify_offline.py
"""
import csv
import hashlib
import math
import pathlib
import re
import statistics
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

TON_RAW_RE = re.compile(r"^(-1|0):[0-9a-f]{64}$")
TON_TX_RE = re.compile(r"^[0-9a-f]{64}$")
EVM_ADDR_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
OVERLONG_TON_RE = re.compile(r"(?<!\w)(-1|0):[0-9a-fA-F]{65,}")
OVERLONG_EVM_RE = re.compile(r"(?<!\w)0x[0-9a-fA-F]{41,63}(?!\w)|(?<!\w)0x[0-9a-fA-F]{65,}")
TON_FRIENDLY_MASK_RE = re.compile(r"[EU][Qf][A-Za-z0-9_-]{46}")

VERIFIED_TER_OLD_ADDR = "0:21137b0bc47669b3267f1de70cbb0cef5c728b8d8c7890451e8613b2d8998270"

# Concatenated markers so this script can scan itself with zero self-exemption
SECRET_MARKERS = [
    "begin " + "openssh private key",
    "begin " + "rsa private key",
    "begin " + "ec private key",
    "begin " + "private key",
]
LOCAL_PATH_LEAK_RE = re.compile(
    r"[A-Za-z]:\\Us" + r"ers\\|/Us" + r"ers/[A-Za-z0-9._-]+/|/ho" + r"me/[A-Za-z0-9._-]+/",
    re.I,
)

FIGURE_GLOBS = [
    ("figures/covers", "*.png"),
    ("figures/charts", "chart_*.png"),
    ("figures/receipts", "receipt_*.png"),
]

ONCHAIN_CSVS = [
    "data/onchain/reserve_pipe_748m_transfers.csv",
    "data/onchain/ter_17_basechain_donors_and_roundtrips.csv",
    "data/onchain/five_axis_1945_wallet_benchmark.csv",
    "data/onchain/five_axis_clock_and_tontech_summary.csv",
    "data/onchain/tf_50_wallets_grants_2022_2026.csv",
    "data/onchain/tf_monthly_payees_and_crown_2024_2026.csv",
    "data/onchain/telegram_2026_treasury_stars_validators.csv",
    "data/onchain/feb2027_unlock_and_validators.csv",
    "data/onchain/insider_18_tgwallets_and_gram_foundation.csv",
]

OFFCHAIN_CSVS = [
    "data/offchain/primary_documents_and_archives.csv",
    "data/offchain/bond_xs3081780648_and_nport_exits.csv",
    "data/offchain/official_statements_and_scrubs.csv",
]

REQUIRED_CSVS = ONCHAIN_CSVS + OFFCHAIN_CSVS

PUBLIC_DOCS = [
    "README.md",
    "METHODOLOGY.md",
    "RECEIPTS.md",
]

ROOT_SUPPORT = [
    "LICENSE",
    "requirements.txt",
    ".gitignore",
]

REPRO_SCRIPTS = [
    "scripts/verify_offline.py",
    "scripts/verify_live.py",
    "scripts/build_sha256sums.py",
]

checks_passed = 0
checks_failed = 0


def check(cond: bool, label: str, detail: str = "") -> None:
    global checks_passed, checks_failed
    if cond:
        checks_passed += 1
        print(f"  [PASS] {label}" + (f" ({detail})" if detail else ""))
    else:
        checks_failed += 1
        print(f"  [FAIL] {label}" + (f" :: {detail}" if detail else ""))


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_csv(rel_path: str) -> list:
    with (REPO_ROOT / rel_path).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def near(actual: float, expected: float, tol: float = 0.02) -> bool:
    return abs(actual - expected) <= tol


def is_truthy(val: str) -> bool:
    return str(val).strip().lower() in ("true", "1", "yes")


def ols_r2(xs: list[float], ys: list[float]) -> float:
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0.0 or syy == 0.0:
        return 0.0
    return (sxy ** 2) / (sxx * syy)


def main() -> int:
    print("=" * 78)
    print("TELEGRAM'S SELF-FUNDED MIRACLE (EPISODE 2) - OFFLINE VERIFICATION AUDIT")
    print("=" * 78)

    # 1. Repository cleanliness, inventory & SHA256SUMS.txt
    print("\n[1] Repository Structure & SHA256SUMS.txt Cryptographic Verification")
    zips = list(REPO_ROOT.rglob("*.zip"))
    check(len(zips) == 0, "Zero .zip archives in repository", f"found={len(zips)}")
    pycaches = list(REPO_ROOT.rglob("__pycache__"))
    check(len(pycaches) == 0, "Zero __pycache__ directories in repository", f"found={len(pycaches)}")
    html_portals = list(REPO_ROOT.rglob("index.html")) + list(REPO_ROOT.rglob("build_portal.py"))
    check(len(html_portals) == 0, "Zero legacy HTML portal files", f"found={len(html_portals)}")

    for rel in REQUIRED_CSVS + PUBLIC_DOCS + ROOT_SUPPORT + REPRO_SCRIPTS:
        check((REPO_ROOT / rel).is_file(), f"Exists: {rel}")

    readme_txt = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    check(
        "https://t.me/rivolresearch" in readme_txt and "https://x.com/realRivol" in readme_txt,
        "README.md includes Rivol Research attribution links",
    )
    missing_in_readme = [pathlib.Path(c).name for c in REQUIRED_CSVS if pathlib.Path(c).name not in readme_txt]
    check(
        len(missing_in_readme) == 0,
        "README.md documents all 12 canonical CSV datasets",
        f"missing={missing_in_readme}",
    )

    fig_files = []
    for sub, pat in FIGURE_GLOBS:
        sd = REPO_ROOT / sub
        if sd.is_dir():
            for p in sorted(sd.glob(pat)):
                if p.is_file():
                    fig_files.append(p.relative_to(REPO_ROOT).as_posix())

    sums_path = REPO_ROOT / "SHA256SUMS.txt"
    check(sums_path.is_file(), "SHA256SUMS.txt present at repository root")
    if sums_path.is_file():
        listed = {}
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 2:
                listed[parts[1].lstrip("*")] = parts[0].lower()
        expected_sealed = set(REQUIRED_CSVS + PUBLIC_DOCS + REPRO_SCRIPTS + ["LICENSE", "requirements.txt"] + fig_files)
        check(
            set(listed.keys()) == expected_sealed,
            "SHA256SUMS.txt seals all canonical repo files + published PNG figures",
            f"entries={len(listed)}, expected={len(expected_sealed)}, figures={len(fig_files)}",
        )
        mismatches = []
        for rel_str, expected_hash in listed.items():
            fp = REPO_ROOT / rel_str
            if not fp.is_file():
                mismatches.append(f"MISSING:{rel_str}")
            elif sha256_file(fp) != expected_hash:
                mismatches.append(f"MISMATCH:{rel_str}")
        check(len(mismatches) == 0, "100% SHA-256 cryptographic match across all sealed files", f"mismatches={len(mismatches)}")
        all_csvs_on_disk = {p.relative_to(REPO_ROOT).as_posix() for p in REPO_ROOT.rglob("*.csv")}
        unlisted_csvs = sorted(all_csvs_on_disk - set(listed.keys()))
        check(len(unlisted_csvs) == 0, "Zero unlisted CSV files on disk", f"unlisted={unlisted_csvs}")

    # 2. UTF-8, Address Integrity, Zero-Secrets, Zero-Local-Path & Clean-Prose Gate
    print("\n[2] UTF-8, Address Integrity, Zero-Secrets, Zero-Path-Leak & Hygiene Gate")
    bad_utf8 = []
    opsec_hits = []
    overlong_hits = []
    dash_hits = []
    ter_old_found = False

    em_dash = chr(0x2014)
    en_dash = chr(0x2013)
    audit_targets = REQUIRED_CSVS + PUBLIC_DOCS + ["LICENSE", "requirements.txt"] + REPRO_SCRIPTS
    dash_targets = set(audit_targets)

    for rel in audit_targets:
        p = REPO_ROOT / rel
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            bad_utf8.append(f"{rel}: {e}")
            continue
        if VERIFIED_TER_OLD_ADDR in txt:
            ter_old_found = True

        # Scan every file including verify_offline.py itself (zero self-exemption)
        masked = TON_FRIENDLY_MASK_RE.sub("", txt)
        low = masked.lower()
        for sm in SECRET_MARKERS:
            if sm in low:
                opsec_hits.append(f"{rel}:secret({sm})")
        for m_lp in LOCAL_PATH_LEAK_RE.findall(txt):
            opsec_hits.append(f"{rel}:local_path({m_lp})")
        if rel in dash_targets:
            if em_dash in txt:
                dash_hits.append(f"{rel}:em_dash")
            if en_dash in txt:
                dash_hits.append(f"{rel}:en_dash")
        if rel in REQUIRED_CSVS:
            if OVERLONG_TON_RE.search(txt):
                overlong_hits.append(f"overlong TON addr in {rel}")
            if OVERLONG_EVM_RE.search(txt):
                overlong_hits.append(f"overlong EVM hex in {rel}")

    check(len(bad_utf8) == 0, "100% valid UTF-8 across all CSVs, docs & scripts", f"errors={len(bad_utf8)}")
    check(len(opsec_hits) == 0, "ZERO secrets & local path leaks across all files (incl. self-scan)", f"hits={opsec_hits}")
    check(len(overlong_hits) == 0, "Zero overlong TON (>64-hex) or EVM (>40-hex) addresses", f"hits={overlong_hits}")
    check(ter_old_found, "Live-verified TON Ecosystem Reserve (OLD) address present in repo", VERIFIED_TER_OLD_ADDR[:18] + "...")
    check(len(dash_hits) == 0, "ZERO em-dashes or en-dashes across ALL 12 CSVs, docs & scripts", f"hits={dash_hits}")

    # 3. On-Chain Datasets Conservation & Statistical Recomputations (9 CSVs, 2,820 rows)
    print("\n[3] On-Chain Datasets Conservation & Raw-Row Statistical Proofs (9 CSVs)")

    # 3.1 Reserve-to-Telegram 748.46M Pipe + Live TWAP Recomputations
    r_pipe = load_csv("data/onchain/reserve_pipe_748m_transfers.csv")
    pipe_txs = [r for r in r_pipe if r["record_type"] == "RESERVE_PIPE_TRANSFER"]
    pipe_gram = sum(float(r["amount_gram"]) for r in pipe_txs)
    pipe_usd = sum(float(r["spot_usd_value"]) for r in pipe_txs)
    sub_rows = {r["transfer_seq"]: r for r in r_pipe if r["record_type"].startswith("SUMMARY_")}
    bad_pipe_addrs = [
        r["transfer_seq"]
        for r in pipe_txs
        if not (TON_RAW_RE.match(r["source_address"]) and TON_RAW_RE.match(r["destination_address"]))
        or not r["explorer_url"].startswith("https://")
    ]
    bad_pipe_txhashes = [
        r["transfer_seq"]
        for r in pipe_txs
        if not TON_TX_RE.match(r["tx_hash"])
        or r["explorer_url"] != f"https://tonviewer.com/transaction/{r['tx_hash']}"
    ]
    all_hashed_rows = [r for r in r_pipe if r["tx_hash"]]
    bad_all_txhashes = [r["transfer_seq"] for r in all_hashed_rows if not TON_TX_RE.match(r["tx_hash"])]
    check(len(r_pipe) == 34 and len(pipe_txs) == 19, "reserve_pipe_748m_transfers.csv exact row counts", f"rows={len(r_pipe)}, transfers={len(pipe_txs)}")
    check(
        near(pipe_gram, 748459573.60, 0.01) and near(pipe_usd, 2328722229.63, 0.05),
        "Exact 748,459,573.60 GRAM ($2,328,722,229.63) conservation across 19/19 reserve transfers",
        f"gram={pipe_gram:,.2f}, usd=${pipe_usd:,.2f}",
    )
    sub_sister = float(sub_rows["SUBTOTAL_SISTER_VAULT"]["amount_gram"])
    sub_active = float(sub_rows["SUBTOTAL_ACTIVE_MULTISIG"]["amount_gram"])
    cex_buys = float(sub_rows["EXCHANGE_BUYS"]["amount_gram"])
    check(
        near(sub_sister + sub_active, pipe_gram, 0.01) and cex_buys == 0.0,
        "Sister vault (353.32M) + active multisig (395.14M) == 748.46M & 0.00 open-market buys",
        f"sister={sub_sister:,.2f}, active={sub_active:,.2f}, cex_buys={cex_buys:.2f}",
    )
    check(
        len(bad_pipe_addrs) == 0 and len(bad_pipe_txhashes) == 0 and len(bad_all_txhashes) == 0,
        "All 19 reserve-pipe & 27 hashed rows pass TON_RAW_RE, TON_TX_RE & exact Tonviewer URL lock",
        f"hashed_rows={len(all_hashed_rows)}, bad_addrs={len(bad_pipe_addrs)}, bad_txs={len(bad_all_txhashes)}",
    )

    # Recompute 11-unit 2025 TWAP formula directly from raw transfer rows 8..19
    twap_units: dict[str, list[tuple[float, float]]] = {}
    for r in pipe_txs:
        bm = r["billing_month"].strip()
        if bm and bm >= "2025-02":
            twap_units.setdefault(bm, []).append((float(r["amount_gram"]), float(r["billing_month_ohlc4_twap_usd"])))
    unit_grams = [sum(g for g, _ in vals) for _, vals in sorted(twap_units.items())]
    unit_twaps = [vals[0][1] for _, vals in sorted(twap_units.items())]
    unit_usds = [g * p for g, p in zip(unit_grams, unit_twaps)]
    twap_mean = statistics.mean(unit_usds)
    twap_sd = statistics.stdev(unit_usds)
    twap_cv = twap_sd / twap_mean
    raw_gram_cv = statistics.stdev(unit_grams) / statistics.mean(unit_grams)
    r2_loglog = ols_r2([math.log(p) for p in unit_twaps], [math.log(g) for g in unit_grams])
    jan15_row = next(r for r in pipe_txs if r["transfer_seq"] == "7")
    jan15_twap_usd = float(jan15_row["amount_gram"]) * float(jan15_row["billing_month_ohlc4_twap_usd"])
    jan15_mult = jan15_twap_usd / (1_000_000_000.0 / 12.0)
    check(
        len(unit_usds) == 11
        and near(twap_mean, 83102356.07, 50.0)
        and near(twap_sd, 787229.30, 50.0)
        and near(r2_loglog, 0.99883, 0.0002)
        and (raw_gram_cv / twap_cv) > 33.0,
        "Recomputed 11-unit 2025 TWAP directly from raw transfers (mean=$83.10M, SD=$0.79M, R^2=0.9988, 33.4x CV collapse)",
        f"n={len(unit_usds)}, mean=${twap_mean:,.2f}, sd=${twap_sd:,.2f}, R^2={r2_loglog:.5f}, cv_ratio={raw_gram_cv/twap_cv:.2f}x",
    )
    check(
        near(jan15_twap_usd, float(sub_rows["TWAP_JAN15_4X_TRANCHE"]["billing_month_twap_usd_value"]), 0.05)
        and near(jan15_mult, 4.0001, 0.0002),
        "Recomputed Jan 15, 2025 opening tranche == $333,343,239.92 (4.0001x $83.33M)",
        f"usd=${jan15_twap_usd:,.2f}, mult={jan15_mult:.4f}x",
    )

    # 3.2 17 Basechain Donors & 17 Dormant Sisters + Recomputed Provenance
    r_ter17 = load_csv("data/onchain/ter_17_basechain_donors_and_roundtrips.csv")
    d17 = [r for r in r_ter17 if r["section"] == "BASECHAIN_17_RESERVE_DONORS"]
    s17 = [r for r in r_ter17 if r["section"] == "DORMANT_17_BASECHAIN_SISTERS"]
    ng8 = [r for r in r_ter17 if r["section"] == "ACTIVE_RESERVE_NONGIVER_INFLOWS"]
    prov = {r["record_id"]: r for r in r_ter17 if r["section"] == "PROVENANCE_SUMMARY"}
    d17_mined = sum(float(r["lg_mined_gram"]) for r in d17)
    d17_wired = sum(float(r["wired_to_reserve_gram"]) for r in d17)
    d17_mono_donors = sum(1 for r in d17 if is_truthy(r["monopoly_window_flag"]))
    d17_mono_wins = sum(int(float(r["monopoly_wins_count"])) for r in d17)
    s17_bal = sum(float(r["live_balance_dec18_gram"]) for r in s17)
    direct_pct = (
        float(prov["SUM_748M_PIPE"]["wired_to_reserve_gram"])
        / float(prov["SUM_748M_PIPE"]["lg_mined_gram"])
        * 100.0
    )
    yld_row = next(r for r in ng8 if r["record_id"] == "ACTIVE_YLD_01")
    pro_rata_yld = float(yld_row["wired_to_reserve_gram"]) * (
        sub_active / float(prov["SUM_ACTIVE_RESERVE"]["lg_mined_gram"])
    )
    with_yield_pct = (
        (float(prov["SUM_748M_PIPE"]["wired_to_reserve_gram"]) + pro_rata_yld)
        / float(prov["SUM_748M_PIPE"]["lg_mined_gram"])
        * 100.0
    )
    check(
        len(r_ter17) == 46 and len(d17) == 17 and len(s17) == 17 and len(ng8) == 8,
        "ter_17_basechain_donors_and_roundtrips.csv exact cohort counts",
        f"rows={len(r_ter17)}, donors={len(d17)}, sisters={len(s17)}, non_givers={len(ng8)}",
    )
    check(
        near(d17_mined, 107100000.00, 0.01)
        and near(d17_wired, 106900194.63, 0.05)
        and near(s17_bal, 100546303.28, 0.05)
        and d17_mono_donors == 9
        and d17_mono_wins == 223,
        "Recomputed 17 donors (107.10M mined / 106.90M wired / 9 donors / 223 monopoly blocks) & 17 sisters (100.55M)",
        f"mined={d17_mined:,.2f}, wired={d17_wired:,.2f}, mono={d17_mono_donors}/17 ({d17_mono_wins} blks)",
    )
    check(
        near(direct_pct, 99.86, 0.01) and near(with_yield_pct, 99.91, 0.01),
        "Recomputed 748.46M weighted genesis provenance == 99.86% direct / 99.91% incl. own validator yield",
        f"direct={direct_pct:.4f}%, with_yield={with_yield_pct:.4f}%",
    )

    # 3.3 Five-Axis 1,945-Wallet Offline Signing Benchmark
    r_5ax = load_csv("data/onchain/five_axis_1945_wallet_benchmark.csv")
    targets = [r for r in r_5ax if r["cohort_role"] == "TARGET"]
    controls = [r for r in r_5ax if r["cohort_role"] == "CONTROL"]
    active = [r for r in r_5ax if is_truthy(r["is_active_decoded"])]
    ctrl_active = [r for r in controls if is_truthy(r["is_active_decoded"])]
    tgt_matches = [r for r in targets if is_truthy(r["full_5of5_match"])]
    ctrl_matches = [r for r in ctrl_active if is_truthy(r["full_5of5_match"])]
    decoded_txs = sum(int(float(r["decoded_ext_tx_count"])) for r in active if r["decoded_ext_tx_count"])
    bad_5ax_addrs = [r["wallet_address"] for r in r_5ax if not TON_RAW_RE.match(r["wallet_address"])]
    check(
        len(r_5ax) == 2291 and len(active) == 1947 and len(targets) == 2 and len(ctrl_active) == 1945,
        "five_axis_1945_wallet_benchmark.csv exact universe (2,291 total / 1,947 active / 1,945 controls)",
        f"total={len(r_5ax)}, active={len(active)}, targets={len(targets)}, active_controls={len(ctrl_active)}",
    )
    check(
        decoded_txs == 105420 and len(tgt_matches) == 2 and len(ctrl_matches) == 0,
        "Five-axis offline signing benchmark: 105,420 txs, 2/2 targets match vs 0/1,945 controls",
        f"decoded_txs={decoded_txs:,}, targets={len(tgt_matches)}/2, controls={len(ctrl_matches)}/{len(ctrl_active)}",
    )
    check(len(bad_5ax_addrs) == 0, "All 2,291 benchmark wallet addresses are valid canonical raw TON addresses", f"bad={len(bad_5ax_addrs)}")

    # 3.4 Working Clock, Causal Replenishment & tontech.io 12/12
    r_clk = load_csv("data/onchain/five_axis_clock_and_tontech_summary.csv")
    clk_prof = [r for r in r_clk if r["section"] == "CIRCADIAN_TIMEZONE_PROFILE"]
    repl = [r for r in r_clk if r["section"] == "CAUSAL_REPLENISHMENT_CHAIN"]
    tt12 = [r for r in r_clk if r["section"] == "TONTECH_SUPPLY_DROP_12OF12"]
    tt_inf = [r for r in r_clk if r["section"] == "TONTECH_INFLATION_SUMMARY"]
    check(
        len(r_clk) == 36 and len(clk_prof) == 18 and len(repl) == 4 and len(tt12) == 12 and len(tt_inf) == 1,
        "five_axis_clock_and_tontech_summary.csv exact section counts (18 clock + 4 repl + 12/12 tontech)",
        f"rows={len(r_clk)}, tt_drops={len(tt12)}",
    )
    check(
        near(float(tt_inf[0]["metric_primary_count_or_gram"]), 153526233.16, 0.05),
        "tontech.io 2026 inflation summary exact (153,526,233.16 GRAM)",
        f"val={tt_inf[0]['metric_primary_count_or_gram']}",
    )

    # 3.5 TON Foundation 50+1 Wallet Perimeter & T0-T6 Grants Census
    r_tf50 = load_csv("data/onchain/tf_50_wallets_grants_2022_2026.csv")
    tf_ton = [r for r in r_tf50 if r["record_type"] == "WALLET_PERIMETER_TON"]
    tf_eth = [r for r in r_tf50 if r["record_type"] == "WALLET_PERIMETER_ETH"]
    tiers = {r["tier_or_rank"]: r for r in r_tf50 if r["record_type"] == "ACCOUNTING_TIER_SUMMARY"}
    runway = [r for r in r_tf50 if r["record_type"] == "LIVE_RUNWAY_DEC18_2026"]
    bad_tf_ton = [r["tier_or_rank"] for r in tf_ton if not TON_RAW_RE.match(r["wallet_address"])]
    bad_tf_eth = [r["tier_or_rank"] for r in tf_eth if not EVM_ADDR_RE.match(r["wallet_address"])]
    flat_placeholder_hits = [
        r["tier_or_rank"]
        for r in tf_ton
        if float(r["external_gram"]) > 100.0
        and abs((float(r["external_gram_spot_usd"]) / float(r["external_gram"])) - 1.3730) < 0.0005
    ]
    t0_wallets = [r for r in tf_ton if r["accounting_tier_scope"] == "T0 Dedicated Grants"]
    t0_gram_sum = sum(float(r["external_gram"]) for r in t0_wallets)
    t0_usd_sum = sum(float(r["external_gram_spot_usd"]) for r in t0_wallets)
    tier_math_bad = [
        k
        for k, r in tiers.items()
        if not near(
            float(r["external_gram_spot_usd"]) + float(r["external_usdt_or_usdc_usd"]),
            float(r["combined_spot_usd"]),
            0.02,
        )
    ]
    check(
        len(r_tf50) == 61 and len(tf_ton) == 50 and len(tf_eth) == 1 and len(tiers) == 7,
        "tf_50_wallets_grants_2022_2026.csv exact perimeter (50 TON + 1 ETH + T0-T6 tiers)",
        f"rows={len(r_tf50)}, ton={len(tf_ton)}, eth={len(tf_eth)}, tiers={len(tiers)}",
    )
    check(
        len(bad_tf_ton) == 0 and len(bad_tf_eth) == 0,
        "All 50 TON wallets pass TON_RAW_RE and canonical ETH wallet passes EVM_ADDR_RE",
        f"eth={tf_eth[0]['wallet_address']}",
    )
    check(
        len(flat_placeholder_hits) == 0 and len(tier_math_bad) == 0,
        "Zero flat $1.3730 placeholder rows & 100% T0-T6 GRAM+USDt == combined_spot_usd arithmetic",
        f"placeholder_hits={len(flat_placeholder_hits)}, bad_tiers={tier_math_bad}",
    )
    check(
        len(t0_wallets) == 12
        and near(t0_gram_sum, float(tiers["T0"]["external_gram"]), 0.02)
        and near(t0_usd_sum, float(tiers["T0"]["external_gram_spot_usd"]), 0.05),
        "Recomputed T0 12-wallet native GRAM sum matches T0 summary row exact (1,140,837.82 G / $2,923,801.22)",
        f"n={len(t0_wallets)}, gram={t0_gram_sum:,.2f}, usd=${t0_usd_sum:,.2f}",
    )
    t3_usd = float(tiers["T3"]["combined_spot_usd"])
    t3_gram = float(tiers["T3"]["gram_equivalent_at_spot"])
    runway_usd = float(runway[0]["combined_spot_usd"])
    check(
        near(t3_usd, 23718052.72, 0.05)
        and near(t3_gram, 6975064.41, 0.05)
        and tiers["T3"]["pct_of_170m_pledge"] == "4.10%"
        and tiers["T2"]["vs_telegram_748m_multiple"] == "123.9x",
        "Headline T3 ($23.72M / 6.98M GRAM / 4.10%) & T2 multiple (123.9x) exact",
        f"t3_usd=${t3_usd:,.2f}, t3_gram={t3_gram:,.2f}, t2_mult={tiers['T2']['vs_telegram_748m_multiple']}",
    )
    check(
        near(runway_usd, 771724.00, 0.05),
        "Live Dec 18, 2026 TON Foundation operating runway exact ($771,724.00)",
        f"runway=${runway_usd:,.2f}",
    )

    # 3.6 Monthly Payees Decay & Zug Router to Max Crown CEX Accounts
    r_pay = load_csv("data/onchain/tf_monthly_payees_and_crown_2024_2026.csv")
    m31 = [r for r in r_pay if r["section"] == "MONTHLY_PAYEES_AND_SPEND"]
    p15 = [r for r in r_pay if r["section"] == "DEC_2026_SURVIVING_15_PAYEES"]
    gov = {r["period_or_record_id"]: r for r in r_pay if r["section"] == "GOVERNANCE_AND_VESTING_FACT"}
    sum_pay = next(r for r in r_pay if r["period_or_record_id"] == "SUMMARY_2024_2026_DECAY")
    spend_2025 = sum(float(r["total_net_usdt_spend"]) for r in m31 if r["date_or_month_utc"].startswith("2025-"))
    spend_2526 = sum(
        float(r["total_net_usdt_spend"])
        for r in m31
        if r["date_or_month_utc"].startswith(("2025-", "2026-"))
    )
    grants_h1_26 = sum(
        float(r["external_grants_and_society_usdt"])
        for r in m31
        if "2026-01" <= r["date_or_month_utc"] <= "2026-06"
    )
    grants_h2_26 = sum(
        float(r["external_grants_and_society_usdt"])
        for r in m31
        if "2026-07" <= r["date_or_month_utc"] <= "2026-12"
    )
    p15_sum = sum(float(r["total_net_usdt_spend"]) for r in p15)
    m_dec26 = next(r for r in m31 if r["period_or_record_id"] == "M_202612")
    crown_monthly_sum = sum(float(r["zug_router_to_crown_okx_bybit_usdt"]) for r in m31)
    crown_okx = float(gov["CROWN_OKX_ACCOUNT"]["total_net_usdt_spend"])
    crown_bybit = float(gov["CROWN_BYBIT_ACCOUNT"]["total_net_usdt_spend"])
    crown_comb = float(gov["CROWN_COMBINED_ZUG_TOTAL"]["total_net_usdt_spend"])
    check(
        len(r_pay) == 52 and len(m31) == 31 and len(p15) == 15,
        "tf_monthly_payees_and_crown_2024_2026.csv exact rows (31 months + 15 Dec payees)",
        f"rows={len(r_pay)}, months={len(m31)}, dec_payees={len(p15)}",
    )
    check(
        near(spend_2025, 29179594.50, 0.05)
        and near(spend_2526, float(sum_pay["total_net_usdt_spend"]), 0.05)
        and near(spend_2526, 40213007.11, 0.05)
        and near(grants_h1_26, 660768.25, 0.05)
        and near(grants_h2_26, 2401.87, 0.05),
        "Recomputed monthly spend sums (2025=$29.18M, 2025-2026=$40.21M, Jul-Dec grants=$2,401.87 vs $660.77k H1)",
        f"s25=${spend_2025:,.2f}, s2526=${spend_2526:,.2f}, h2_grants=${grants_h2_26:,.2f}",
    )
    check(
        near(p15_sum, 204533.00, 0.02) and near(p15_sum, float(m_dec26["total_net_usdt_spend"]), 0.02),
        "Recomputed DEC26_P01..15 sum == $204,533.00 == M_202612 exact",
        f"p15_sum=${p15_sum:,.2f}",
    )
    check(
        near(crown_okx + crown_bybit, crown_comb, 0.01)
        and near(crown_comb, 10037519.00, 0.05)
        and near(crown_monthly_sum, crown_comb, 0.05),
        "Recomputed Zug router -> Crown OKX ($9,637,519) + Bybit ($400,000) == $10,037,519.00 == monthly sum",
        f"okx=${crown_okx:,.2f}, bybit=${crown_bybit:,.2f}, monthly=${crown_monthly_sum:,.2f}",
    )

    # 3.7 Telegram 2026 Treasury, 52 Sovereign Validators, Stars & Durov Firewall
    r_tg = load_csv("data/onchain/telegram_2026_treasury_stars_validators.csv")
    c11 = [r for r in r_tg if r["section"] == "TELEGRAM_CORE_11_WALLETS_DEC18"]
    ts1 = [r for r in r_tg if r["section"] == "TELEGRAM_STAKING_POOL_DEC18"]
    v52 = [r for r in r_tg if r["section"] == "TELEGRAM_52_SOVEREIGN_VALIDATORS"]
    st12 = [r for r in r_tg if r["section"] == "TELEGRAM_STARS_2026_MONTHLY"]
    du3 = [r for r in r_tg if r["section"] == "DUROV_PERSONAL_FIREWALL"]
    tg_sum = {r["record_id"]: r for r in r_tg if r["section"] == "TREASURY_SUMMARY_DEC18"}
    c11_gram = sum(float(r["amount_gram"]) for r in c11)
    c11_usdt = sum(float(r["usdt_amount"]) for r in c11)
    ts1_gram = sum(float(r["amount_gram"]) for r in ts1)
    v52_gram = sum(float(r["amount_gram"]) for r in v52)
    live_total_gram = c11_gram + ts1_gram + v52_gram
    st12_usd = sum(float(r["spot_usd_value"]) for r in st12)
    st12_cnt = sum(int(float(r["tx_or_unit_count"])) for r in st12)
    du_gram = sum(float(r["amount_gram"]) for r in du3)
    du_usdt = sum(float(r["usdt_amount"]) for r in du3)
    check(
        len(r_tg) == 84 and len(c11) == 11 and len(v52) == 52 and len(st12) == 12 and len(du3) == 3,
        "telegram_2026_treasury_stars_validators.csv exact rows (11 core + 52 validators + 12 Stars + 3 Durov)",
        f"rows={len(r_tg)}, v52={len(v52)}, stars={len(st12)}, durov={len(du3)}",
    )
    check(
        near(v52_gram, 220891261.84, 0.05)
        and near(st12_usd, 298118422.94, 0.05)
        and st12_cnt == 1424363
        and st12_cnt == int(float(tg_sum["SUM_STARS_2026_TOTALS"]["tx_or_unit_count"])),
        "Recomputed 52 validators (220.89M GRAM) & Stars 2026 ($298.12M across 1,424,363 withdrawals exact)",
        f"v52={v52_gram:,.2f} G, stars=${st12_usd:,.2f}, withdrawals={st12_cnt:,}",
    )
    check(
        near(live_total_gram, float(tg_sum["SUMMARY_LIVE_HOLDINGS"]["amount_gram"]), 0.05)
        and near(c11_usdt, float(tg_sum["SUMMARY_LIVE_HOLDINGS"]["usdt_amount"]), 0.05)
        and near(float(tg_sum["SUMMARY_LIVE_HOLDINGS"]["combined_usd_value"]), 372818074.70, 0.05),
        "Recomputed Telegram live balance sheet exact (438.21M GRAM + $44.16M USDt = $372.82M excl. cold reserve)",
        f"gram={live_total_gram:,.2f}, usdt=${c11_usdt:,.2f}",
    )
    check(
        du_gram == 0.0 and du_usdt == 0.0,
        "Pavel Durov 3 personal wallets firewall strictly 0.0000 GRAM / $0.00 USDt",
        f"gram={du_gram:.4f}, usdt=${du_usdt:.2f}",
    )

    # 3.8 February 21, 2027 Unlock & Validator Coalitions
    r_feb = load_csv("data/onchain/feb2027_unlock_and_validators.csv")
    fr171 = [r for r in r_feb if r["section"] == "CP44_FROZEN_WALLET"]
    es9 = [r for r in r_feb if r["section"] == "CP44_ESCAPED_ACTIVE_WALLET"]
    vc7 = [r for r in r_feb if r["section"] == "LIVE_VALIDATOR_COALITION_SHARE"]
    fr_gram = sum(float(r["balance_or_stake_gram"]) for r in fr171)
    bad_fr_addrs = [r["wallet_address"] for r in fr171 if not TON_RAW_RE.match(r["wallet_address"])]
    val_blocs = [r for r in vc7 if r["record_id"] != "VAL_07"]
    val_tot = next(r for r in vc7 if r["record_id"] == "VAL_07")
    val_stake_sum = sum(float(r["balance_or_stake_gram"]) for r in val_blocs)
    val_a_sum = sum(float(r["cycle_a_share_pct"].rstrip("%")) for r in val_blocs)
    val_b_sum = sum(float(r["cycle_b_share_pct"].rstrip("%")) for r in val_blocs)
    check(
        len(r_feb) == 193 and len(fr171) == 171 and len(es9) == 9 and len(vc7) == 7,
        "feb2027_unlock_and_validators.csv exact rows (171 frozen + 9 escaped + 7 coalitions)",
        f"rows={len(r_feb)}, frozen={len(fr171)}, escaped={len(es9)}",
    )
    check(
        near(fr_gram, 1081402573.83, 0.05) and len(bad_fr_addrs) == 0,
        "Exact 1,081,402,573.83 GRAM across 171/171 frozen Feb 21, 2027 unlock wallets",
        f"frozen_gram={fr_gram:,.2f}, bad_addrs={len(bad_fr_addrs)}",
    )
    check(
        near(val_stake_sum, float(val_tot["balance_or_stake_gram"]), 1.0)
        and near(val_a_sum, float(val_tot["cycle_a_share_pct"].rstrip("%")), 0.02)
        and near(val_b_sum, float(val_tot["cycle_b_share_pct"].rstrip("%")), 0.02),
        "Recomputed validator voting coalition shares exact (402.92M G / 57.73% Cycle A / 61.23% Cycle B)",
        f"stake={val_stake_sum:,.0f}, cycle_a={val_a_sum:.2f}%, cycle_b={val_b_sum:.2f}%",
    )

    # 3.9 18 Leadership tg-wallets, GRAM Foundation & Seoul Triangle
    r_ins = load_csv("data/onchain/insider_18_tgwallets_and_gram_foundation.csv")
    w18 = [r for r in r_ins if r["section"] == "OFFICIAL_18_LEADERSHIP_TGWALLETS"]
    gf2 = [r for r in r_ins if r["section"] == "GRAM_FOUNDATION_SUMMARY"]
    se3 = [r for r in r_ins if r["section"] == "SEOUL_SUNDAY_TRIANGLE"]
    subst_cnt = sum(1 for r in w18 if r["donation_classification"].startswith("SUBSTANTIVE_DONOR"))
    dust_cnt = sum(1 for r in w18 if r["donation_classification"].startswith("DUST_TEST"))
    zero_cnt = sum(1 for r in w18 if r["donation_classification"].startswith("ZERO_DONATION"))
    se_by_id = {r["record_id"]: r for r in se3}
    check(
        len(r_ins) == 23 and len(w18) == 18 and len(gf2) == 2 and len(se3) == 3,
        "insider_18_tgwallets_and_gram_foundation.csv exact rows (18 leadership + 2 GF + 3 Seoul)",
        f"rows={len(r_ins)}",
    )
    check(
        subst_cnt == 2
        and dust_cnt == 1
        and zero_cnt == 15
        and near(float(se_by_id["SEOUL_HOP_01"]["gram_foundation_donated_gram"]), 1.0, 0.001)
        and near(float(se_by_id["SEOUL_HOP_02"]["gram_foundation_donated_gram"]), 460.0, 0.001)
        and near(float(se_by_id["SEOUL_HOP_03"]["gram_foundation_donated_gram"]), 1.0, 0.001),
        "Recomputed 18 leadership counts (2 substantive + 1 dust $0.08 + 15 zero) & Seoul 1 / 460 / 1 GRAM hops",
        f"subst={subst_cnt}, dust={dust_cnt}, zero={zero_cnt}, seoul_hop2={se_by_id['SEOUL_HOP_02']['gram_foundation_donated_gram']} G",
    )

    total_onchain_rows = sum(len(load_csv(c)) for c in ONCHAIN_CSVS)
    check(total_onchain_rows == 2820, "Total on-chain dataset rows == 2,820 across 9 CSVs", f"rows={total_onchain_rows}")

    # 4. Off-Chain Documentary, Bond & Statement Datasets (3 CSVs, 112 rows)
    print("\n[4] Off-Chain Documentary, Bond & Statement Audits (3 CSVs)")

    # 4.1 Primary Documents & Archives + Recomputed Swiss SHAB Peer Benchmark
    r_arc = load_csv("data/offchain/primary_documents_and_archives.csv")
    arc_ids = [r["record_id"] for r in r_arc]
    arc_cats = sorted(set(r["category_group"] for r in r_arc))
    bad_arc_urls = [r["record_id"] for r in r_arc if not r["primary_url"].startswith("https://")]
    arc_blob = "\n".join(str(r) for r in r_arc)
    core_ids = ["0001557794", "0001752019", "XS3081780648", "CHE-255.944.727", "CHE-250.610.584", "242", "497", "VARA"]
    missing_core = [cid for cid in core_ids if cid not in arc_blob]
    shab_peers = [r for r in r_arc if r["category"] == "SWISS_SHAB_PEER_BENCHMARK"]
    peer_lags = []
    for pr in shab_peers:
        m = re.search(r"lag_days=(\d+)", pr["registry_or_docket_id"])
        if m:
            peer_lags.append(int(m.group(1)))
    peer_med = statistics.median(peer_lags) if peer_lags else 0.0
    peer_ratio = round(653.0 / peer_med, 2) if peer_med else 0.0
    check(
        len(r_arc) == 78 and len(set(arc_ids)) == 78 and len(arc_cats) == 8,
        "primary_documents_and_archives.csv exact 78 unique ARC records across 8 category buckets",
        f"rows={len(r_arc)}, unique_ids={len(set(arc_ids))}, buckets={len(arc_cats)}",
    )
    check(
        len(bad_arc_urls) == 0 and len(missing_core) == 0,
        "100% HTTPS URLs & all core SEC/Swiss/UAE/Bond identifiers present",
        f"bad_urls={bad_arc_urls}, missing_ids={missing_core}",
    )
    check(
        len(peer_lags) == 8
        and min(peer_lags) == 74
        and max(peer_lags) == 324
        and near(peer_med, 86.5, 0.01)
        and near(peer_ratio, 7.55, 0.01),
        "Recomputed 8-peer Swiss SHAB benchmark directly from ARC-071..078 (74d-324d, median=86.5d, 653/86.5=7.55x)",
        f"n={len(peer_lags)}, lags={sorted(peer_lags)}, median={peer_med:.1f}d, ratio={peer_ratio:.2f}x",
    )

    # 4.2 Bond Issuance Ledger, SEC Form NPORT-P Exits & Live Dealer Tape
    r_bond = load_csv("data/offchain/bond_xs3081780648_and_nport_exits.csv")
    b_iss = [r for r in r_bond if r["section"] == "BOND_ISSUANCE_LEDGER"]
    b_np = [r for r in r_bond if r["section"] == "SEC_NPORT_QUARTERLY_HOLDINGS"]
    b_tape = [r for r in r_bond if r["section"] == "LIVE_SECONDARY_DEALER_TAPE"]
    par_sum = sum(float(r["par_or_principal_usd"]) for r in b_iss)
    cash_sum = sum(float(r["cash_proceeds_or_fair_value_usd"]) for r in b_iss)
    np_by_id = {r["entry_id"]: r for r in b_np}
    bx_exit = float(np_by_id["NPORT-BX-03"]["par_or_principal_usd"])
    br_exit = float(np_by_id["NPORT-BR-05"]["par_or_principal_usd"])
    bid_px = float(b_tape[0]["price_pct_of_par"])
    ask_px = float(b_tape[1]["price_pct_of_par"])
    check(
        len(r_bond) == 18 and len(b_iss) == 4 and len(b_np) == 12 and len(b_tape) == 2,
        "bond_xs3081780648_and_nport_exits.csv exact rows (4 issuance + 12 NPORT-P + 2 live tape)",
        f"rows={len(r_bond)}",
    )
    check(
        near(cash_sum, 3990000000.00, 0.01) and near(par_sum, 4050000000.00, 0.01),
        "Exact $3,990,000,000.00 cash / $4,050,000,000.00 face across 4 bond issuances",
        f"cash=${cash_sum:,.2f}, face=${par_sum:,.2f}",
    )
    check(
        bx_exit == 0.0 and br_exit == 0.0 and near(bid_px, 89.375, 0.001) and near(ask_px, 89.625, 0.001),
        "100% Blackstone (Q4 2025) & BlackRock HPS (Q2 2026) exits + live Bondfish 89.375/89.625",
        f"bx_q4_par={bx_exit:.2f}, br_q2_par={br_exit:.2f}, tape={bid_px:.3f}/{ask_px:.3f}",
    )

    # 4.3 Official Statements & Scrubs
    r_stmt = load_csv("data/offchain/official_statements_and_scrubs.csv")
    stmt_ids = [r["statement_id"] for r in r_stmt]
    bad_stmt_urls = [r["statement_id"] for r in r_stmt if not r["primary_url"].startswith("https://")]
    stmt_blob = "\n".join(str(r) for r in r_stmt)
    stmt_anchors = ["gram/393", "durov/250", "ton.org/grants", "ton-assets", "bEAvwSvZAe4", "6761"]
    missing_stmt = [a for a in stmt_anchors if a not in stmt_blob]
    check(
        len(r_stmt) == 16 and len(set(stmt_ids)) == 16 and len(bad_stmt_urls) == 0 and len(missing_stmt) == 0,
        "official_statements_and_scrubs.csv exact 16 unique STMT records, 100% HTTPS & key anchors",
        f"rows={len(r_stmt)}, missing_anchors={missing_stmt}",
    )

    total_offchain_rows = len(r_arc) + len(r_bond) + len(r_stmt)
    check(
        total_offchain_rows == 112 and (total_onchain_rows + total_offchain_rows) == 2932,
        "Combined repository census == 2,932 data rows across 12 CSVs (2,820 on-chain + 112 off-chain)",
        f"onchain={total_onchain_rows}, offchain={total_offchain_rows}, total={total_onchain_rows + total_offchain_rows}",
    )

    # 5. Epistemic Firewall & Attribution Boundary Locks
    print("\n[5] Epistemic Firewall & Attribution Boundary Locks")
    meth_txt = (REPO_ROOT / "METHODOLOGY.md").read_text(encoding="utf-8")
    rec_txt = (REPO_ROOT / "RECEIPTS.md").read_text(encoding="utf-8")
    docs_blob = (readme_txt + "\n" + meth_txt + "\n" + rec_txt).lower()
    check(
        "0.0000 gram" in docs_blob and "personal enrichment" in readme_txt.lower(),
        "Pavel Durov personal firewall (0.0000 GRAM / no personal enrichment claim) locked in docs",
    )
    check(
        "248.22m" in docs_blob and "formal legal title" in docs_blob,
        "Operational continuity vs. formal legal title (248.22M cold reserve excluded) locked in docs",
    )
    check(
        "not as an allegation of theft" in readme_txt.lower() or "never theft" in docs_blob or "not theft" in docs_blob,
        "Max Crown $10.04M governance/commingling framing (not theft) locked in docs",
    )
    check(
        "vara sanctioned ton foundation" not in docs_blob and "golden visa" in docs_blob,
        "UAE ICP/SCA/VARA July 7, 2025 Golden Visa repudiation precision locked in docs",
    )

    print("\n" + "=" * 78)
    status = "100% PASS" if checks_failed == 0 else "FAILED"
    drift_str = "0.00 DRIFT" if checks_failed == 0 else f"{checks_failed} CHECK(S) FAILED"
    print(f"FINAL AUDIT RESULT: {status} ({checks_passed} PASSED, {checks_failed} FAILED, {drift_str}, {len(opsec_hits)} OPSEC LEAKS)")
    print("=" * 78)
    return 0 if checks_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
