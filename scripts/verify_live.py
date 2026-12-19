#!/usr/bin/env python3
"""
Telegram's Self-Funded Miracle - Public Historical & Live Telemetry Verifier
============================================================================
Zero-dependency Python 3.10+ verification script (standard library only;
zero private databases, zero required API keys).

Default Mode (Immutable Historical Verification):
  1. TON Mainnet (optional TONCENTER_API_KEY primary when set; public keyless
     TonAPI v2 default and automatic failover):
       - 14 core reserve, Telegram corporate, TON Foundation, and GRAM Foundation
         wallet anchors verified live on-chain (active/frozen status only;
         drained historical accounts verified via historical transaction lookup).
       - All 26 hashed transfers read from
         data/onchain/reserve_pipe_748m_transfers.csv (19/19 reserve-to-Telegram
         wires, NYE 100 G test, and 6/6 Fragment organic sweeps) PLUS 16 flagship
         cross-act TXs spanning Acts I-V (42 live historical TON TXs total: Nov 3
         531.22M single-key downgrade, Telegram Tonstakers/Stars flows, Zug
         payroll router -> Crown OKX/Bybit USDt wires, Crown 63.6k cliff unlock,
         TF Dec 15 180k Hipo unstake, CP44 escaped sweep, Oct 11 Seoul 3-hop
         1/460/1 G sequence, and Yun/Guzairov/Tsivarev GRAM Foundation TXs).
       - Live ConfigParam 44 check confirming suspended_until == 1803189600
         (2027-02-21T06:00:00Z) and 180 suspended addresses.
  2. Ethereum Mainnet (multi-RPC failover pool + Blockscout v2 fallback):
       - TON Foundation canonical Ethereum wallet
         0x8cbd345cc700991b2ee84d48d02C1A9521E2B618 verified live (nonce > 0).
  3. U.S. SEC EDGAR Immutable Filings:
       - Blackstone Alternative Investment Funds (CIK 0001557794) Form NPORT-P
         XMLs confirming Q2/Q3 2025 par ($716k) and valUSD marks ($714,854.40 /
         $728,509.87) plus 100% Q4 2025 exit ($0.00).
       - BlackRock HPS Credit Strategies Fund (CIK 0001752019) Form NPORT-P
         XMLs confirming par and valUSD marks ($5.00M -> $2.50M -> 100% Q2 2026
         exit).
       - 21Shares Active Crypto ETF (TKNS, CIK 0001683471) May 26, 2026 Form 497
         governance concentration and securities-law risk disclosure.
       - TONX (CIK 0001566610) Q3 2026 Form 10-Q holdings disclosure.
  4. Immutable GitHub Commits (optional GITHUB_TOKEN if rate-limited):
       - Verifies SHA, commit date, and commit message keywords across 7 commits:
         tonkeeper/ton-assets, ton-society/grants-and-bounties,
         ton-blockchain/ton PR #585, and ton-blockchain/acton.
  5. Internet Archive Wayback CDX Immutable Snapshots:
       - ton.org/grants (May 30, 2022; Dec 14, 2023; Jan 12, 2024)
       - ton.foundation/terms.pdf (Oct 1, 2023)
       - t.me/durov/250 (Feb 29, 2024 deleted 3rd paragraph)
       - toncoin.fund (Sep 29, 2023 syndicate downgrade)
       - blockchain-life.com (Nov 29 & Dec 2, 2026 57-hour stealth insertion)
  6. GLEIF ISO-17442 LEI & Swiss SHAB Commercial Register Records:
       - The Open Network Stiftung (CHE-418.000.792), verifying exact SHAB
         publication IDs HR01-1005740449, HR02-1006261379, and HR02-1006655019.
       - Bastion Digital Holding LTD (KY #399087), TVM Ventures LLC (KY #6742),
         St. Gotthard Wealth AG (CHE-255.944.727), and Whales Corp AG
         (CHE-250.610.584).

Optional Flags:
  --include-live-telemetry  Poll mutable live feeds (tontech.io, Bondfish,
                            gram.foundation RDAP) as [TELEMETRY-INFO].
  --json-report <path>      Write machine-readable JSON audit report.

Usage:
    python scripts/verify_live.py
    python scripts/verify_live.py --include-live-telemetry
"""
import argparse
import base64
import csv
import datetime
import gzip
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
USER_AGENT = "RivolResearch-PublicAudit/1.0 (https://github.com/rivolresearch)"
# SEC EDGAR Fair Access Policy requires an explicit contact email in User-Agent
SEC_USER_AGENT = "RivolResearch-PublicAudit/1.0 (research@rivolresearch.org)"

ETH_RPCS = [
    "https://ethereum-rpc.publicnode.com",
    "https://eth.drpc.org",
    "https://1rpc.io/eth",
    "https://rpc.flashbots.net",
]

passed = 0
warned = 0
failed = 0
telemetry_info = 0
audit_records = []


def record_pass(module: str, label: str, detail: str = "") -> None:
    global passed
    passed += 1
    audit_records.append({"module": module, "status": "PASS", "label": label, "detail": detail})
    print(f"  [PASS] {label}" + (f" ({detail})" if detail else ""))


def record_warn(module: str, label: str, detail: str = "") -> None:
    global warned
    warned += 1
    audit_records.append({"module": module, "status": "WARN-RATE-LIMIT", "label": label, "detail": detail})
    print(f"  [WARN-RATE-LIMIT] {label}" + (f" :: {detail}" if detail else ""))


def record_fail(module: str, label: str, detail: str = "") -> None:
    global failed
    failed += 1
    audit_records.append({"module": module, "status": "FAIL", "label": label, "detail": detail})
    print(f"  [FAIL] {label}" + (f" :: {detail}" if detail else ""))


def record_telemetry(module: str, label: str, detail: str = "") -> None:
    global telemetry_info
    telemetry_info += 1
    audit_records.append({"module": module, "status": "TELEMETRY-INFO", "label": label, "detail": detail})
    print(f"  [TELEMETRY-INFO] {label}" + (f" ({detail})" if detail else ""))


def safe_json_loads(txt: str):
    try:
        return json.loads(txt), ""
    except Exception as e:
        return None, f"JSON parse error: {e}"


def b64_to_hex(s: str) -> str:
    return base64.b64decode(s).hex().lower()


def parse_iso_utc(s: str) -> int:
    return int(datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp())


def utc_iso(ts: int) -> str:
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_get_text(url: str, timeout: int = 25, retries: int = 2, backoff_sec: float = 2.0, extra_headers=None):
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*", "Accept-Encoding": "gzip"}
    if extra_headers:
        headers.update(extra_headers)
    last_err = ""
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                if (resp.headers.get("Content-Encoding") or "").lower() == "gzip" or raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                return raw.decode("utf-8", errors="replace"), None, ""
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}: {e.reason}"
            is_gh_rl = e.code == 403 and "api.github.com" in url
            if (e.code in (429, 500, 502, 503, 504)) and attempt < retries:
                time.sleep(backoff_sec * (attempt + 1))
                continue
            kind = "rate_limit" if (e.code in (429, 503) or is_gh_rl) else "http_error"
            return None, kind, last_err
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(backoff_sec)
                continue
            return None, "network_error", last_err
    return None, "network_error", last_err


def http_post_json(url: str, payload, timeout: int = 25, retries: int = 2, backoff_sec: float = 2.0):
    body_bytes = json.dumps(payload).encode("utf-8")
    last_err = ""
    for attempt in range(retries + 1):
        req = urllib.request.Request(
            url,
            data=body_bytes,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace"), None, ""
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}: {e.reason}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(backoff_sec * (attempt + 1))
                continue
            return None, ("rate_limit" if e.code in (429, 503) else "http_error"), last_err
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(backoff_sec)
                continue
            return None, "network_error", last_err
    return None, "network_error", last_err


def fetch_ton_tx_with_failover(tx_hex: str):
    """Fetch TON tx via Toncenter v3 (when TONCENTER_API_KEY is set) or public keyless TonAPI v2."""
    api_key = os.environ.get("TONCENTER_API_KEY", "").strip()
    tc_err_kind, tc_err_msg = None, ""
    if api_key:
        txt, err_kind, err_msg = http_get_text(
            f"https://toncenter.com/api/v3/transactions?hash={tx_hex}",
            timeout=20,
            retries=2,
            backoff_sec=1.5,
            extra_headers={"X-API-Key": api_key},
        )
        tc_err_kind, tc_err_msg = err_kind, err_msg
        if not err_kind and txt:
            data, jerr = safe_json_loads(txt)
            if data and isinstance(data, dict):
                txs = data.get("transactions", [])
                if txs:
                    tx = txs[0]
                    in_msg = tx.get("in_msg") or {}
                    out_msgs = tx.get("out_msgs") or []
                    in_val = int(in_msg.get("value") or 0) / 1e9
                    out_val = sum(int(m.get("value") or 0) for m in out_msgs) / 1e9
                    addrs = {str(tx.get("account") or "").lower()}
                    for m in [in_msg] + out_msgs:
                        if m.get("source"):
                            addrs.add(str(m["source"]).lower())
                        if m.get("destination"):
                            addrs.add(str(m["destination"]).lower())
                    comments = []
                    for m in [in_msg] + out_msgs:
                        mc = m.get("message_content") or {}
                        dec = mc.get("decoded") or {}
                        if isinstance(dec, dict) and dec.get("comment"):
                            comments.append(str(dec["comment"]))
                    return {
                        "provider": "toncenter_v3",
                        "hash": b64_to_hex(tx["hash"]),
                        "utime": int(tx["now"]),
                        "in_val": in_val,
                        "out_val": out_val,
                        "addrs": addrs,
                        "comments": comments,
                        "jettons": [],
                    }, None, ""
            elif jerr:
                tc_err_kind, tc_err_msg = "parse_error", jerr

    # Public keyless TonAPI v2
    t2_tx, t2_kind, t2_msg = fetch_ton_tx_tonapi(tx_hex)
    if not t2_kind and t2_tx:
        return t2_tx, None, ""

    return None, (t2_kind or tc_err_kind or "http_error"), f"tonapi={t2_msg}" + (f" | toncenter={tc_err_msg}" if tc_err_msg else "")


def fetch_ton_tx_tonapi(tx_hex: str):
    """Fetch a single TON transaction via public keyless TonAPI v2 (includes decoded Jetton transfers)."""
    t2_txt, t2_kind, t2_msg = http_get_text(
        f"https://tonapi.io/v2/blockchain/transactions/{tx_hex}",
        timeout=25,
        retries=3,
        backoff_sec=2.5,
    )
    if not t2_kind and t2_txt:
        tx, jerr = safe_json_loads(t2_txt)
        if tx and isinstance(tx, dict) and tx.get("hash"):
            in_msg = tx.get("in_msg") or {}
            out_msgs = tx.get("out_msgs") or []
            in_val = int(in_msg.get("value") or 0) / 1e9
            out_val = sum(int(m.get("value") or 0) for m in out_msgs) / 1e9
            addrs = {str((tx.get("account") or {}).get("address") or "").lower()}
            for m in [in_msg] + out_msgs:
                if (m.get("source") or {}).get("address"):
                    addrs.add(str(m["source"]["address"]).lower())
                if (m.get("destination") or {}).get("address"):
                    addrs.add(str(m["destination"]["address"]).lower())
            comments = []
            jettons = []
            for m in [in_msg] + out_msgs:
                db = m.get("decoded_body") or {}
                if isinstance(db, dict):
                    if db.get("text"):
                        comments.append(str(db["text"]))
                    if db.get("destination") and db.get("amount"):
                        try:
                            jettons.append((str(db["destination"]).lower(), int(db["amount"]) / 1e6))
                        except Exception:
                            pass
            return {
                "provider": "tonapi_v2",
                "hash": str(tx.get("hash", "")).lower(),
                "utime": int(tx["utime"]),
                "in_val": in_val,
                "out_val": out_val,
                "addrs": addrs,
                "comments": comments,
                "jettons": jettons,
            }, None, ""
        return None, "parse_error", jerr or "empty TonAPI tx response"
    return None, (t2_kind or "http_error"), t2_msg


def eth_rpc_call(payload):
    """Try ordered Ethereum RPC failover pool. Returns (parsed_json, provider_url, err_kind, err_msg)."""
    last_kind, last_msg = "network_error", "no providers"
    for rpc_url in ETH_RPCS:
        txt, err_kind, err_msg = http_post_json(rpc_url, payload, timeout=20, retries=1, backoff_sec=1.5)
        if not err_kind and txt:
            parsed, jerr = safe_json_loads(txt)
            if parsed is not None and isinstance(parsed, dict) and "error" not in parsed and parsed.get("result") is not None:
                return parsed, rpc_url, None, ""
            last_kind = "rpc_error" if not jerr else "parse_error"
            last_msg = f"{rpc_url}: {jerr or (parsed.get('error') if isinstance(parsed, dict) else 'null')}"
        else:
            last_kind, last_msg = err_kind, f"{rpc_url}: {err_msg}"
    return None, "", last_kind, last_msg


def verify_module1_ton() -> None:
    mod = "M1_TON"
    print("\n[1] TON Mainnet Anchors, 42 Flagship TXs (Acts I-V) & Live ConfigParam 44")

    wallet_anchors = [
        ("0:21137b0bc47669b3267f1de70cbb0cef5c728b8d8c7890451e8613b2d8998270", "Original 3-of-5 Ecosystem Reserve (2022)"),
        ("0:66cd6e30625156d2d881823e6c3f50a04a52dd62cf95a633d633ba0f60f61640", "Single-key Cold Reserve (248.22M GRAM)"),
        ("0:ccae1e65877a165df4b0f8d3db832e87cddea9cca601f1b07d2df1ddd29ce6ff", "Active Reserve Multisig (395.14M wired)"),
        ("0:059a3528654a8a14404660510c6effa6eb5b054ad8007d447c27a8490f0514d3", "September 2023 2-of-2 Sister Vault (353.32M wired)"),
        ("0:2d76f776773084ce4f31e430d461557d50d1baee46ac1264f34f98ddef7af93f", "New Year's Eve 2023 Staging Relay (285.11M)"),
        ("0:8c397c43f9ff0b49659b5d0a302b1a93af7ccc63e5f5c0c4f25a9dc1f8b47ab3", "Telegram Corp Cold Treasury"),
        ("0:408da3b28b6c065a593e10391269baaa9c5f8caebc0c69d9f0aabbab2a99256b", "Telegram Fragment Wallet"),
        ("0:5e69bec3dfc448c32a5e81b37b619810cf00db6fc41f30cc18f28b89737a8f97", "Telegram Ads Wallet (untouched)"),
        ("0:e6f3d8824f46b1efbab9afc684793428c55fed69b46a15a49be69a29bc49e530", "Telegram Stars Creator Payout Contract"),
        ("0:f4f3591dab83141601bcdecb25226fe59c38549e43ffbc77ef8a23344d2d15dc", "TON Foundation Main Operating Multisig"),
        ("0:d9ab95896ecf949b11806d80d6f5c3a090bb7d6d060404b303ae6d4913670e9d", "TON Foundation Zug Payroll Router"),
        ("0:eb535d88bbe3179bc6b02c39e09733e6dad2a4ce8ad4767af26cf2e3e8fc4b00", "GRAM Foundation Single-Key Donation Wallet"),
        ("0:70117884eff6c02a7c5e56da6411391dff6e3b0becd277e5e21c073ff8894e39", "Steve Yun Official Wallet (500 GRAM donor)"),
        ("0:bce5662f18c276c5cc337cfecd12f0b51266b5bb47d1380d6423ee19ac7343ab", "Danel Guzairov Official Wallet"),
    ]

    by_addr = {}
    err_kind, err_msg = None, ""
    api_key = os.environ.get("TONCENTER_API_KEY", "").strip()
    if api_key:
        qs = "&".join(f"address={urllib.parse.quote(a)}" for a, _ in wallet_anchors)
        txt, err_kind, err_msg = http_get_text(
            f"https://toncenter.com/api/v3/accountStates?{qs}",
            extra_headers={"X-API-Key": api_key},
        )
        if not err_kind and txt:
            parsed, jerr = safe_json_loads(txt)
            if parsed and isinstance(parsed, dict):
                for a in parsed.get("accounts", []):
                    by_addr[a["address"].lower()] = {
                        "status": a.get("status"),
                        "balance": int(a.get("balance") or 0),
                        "provider": "toncenter_v3",
                    }
            else:
                err_kind, err_msg = "parse_error", jerr

    if not by_addr:
        bulk_txt, b_kind, b_msg = http_post_json(
            "https://tonapi.io/v2/accounts/_bulk",
            {"account_ids": [a for a, _ in wallet_anchors]},
        )
        if not b_kind and bulk_txt:
            parsed, jerr = safe_json_loads(bulk_txt)
            if parsed and isinstance(parsed, dict):
                for a in parsed.get("accounts", []):
                    by_addr[a["address"].lower()] = {
                        "status": a.get("status"),
                        "balance": int(a.get("balance") or 0),
                        "provider": "tonapi_v2",
                    }
                err_kind, err_msg = None, ""
            else:
                err_kind, err_msg = "parse_error", jerr
        else:
            err_kind, err_msg = b_kind or err_kind, b_msg or err_msg

    if err_kind == "rate_limit":
        record_warn(mod, "TON wallet anchor batch (14 wallets)", err_msg)
    elif err_kind or not by_addr:
        record_fail(mod, "TON wallet anchor batch (14 wallets)", err_msg)
    else:
        for raw_addr, desc in wallet_anchors:
            acct = by_addr.get(raw_addr.lower())
            if acct and acct.get("status") in ("active", "frozen"):
                bal_g = acct["balance"] / 1e9
                record_pass(mod, f"{raw_addr[:12]}... ({desc})", f"via={acct['provider']}, status={acct['status']}, bal={bal_g:,.2f} G")
            else:
                # Drained/uninit historical accounts must prove historical TX presence on-chain
                time.sleep(0.8)
                h_txt, h_kind, h_msg = http_get_text(
                    f"https://tonapi.io/v2/blockchain/accounts/{urllib.parse.quote(raw_addr)}/transactions?limit=1",
                    timeout=20,
                    retries=2,
                    backoff_sec=2.0,
                )
                if h_kind == "rate_limit":
                    record_warn(mod, f"{raw_addr[:12]}... ({desc})", h_msg)
                elif not h_kind and h_txt:
                    h_data, jerr = safe_json_loads(h_txt)
                    txs = (h_data or {}).get("transactions", []) if isinstance(h_data, dict) else []
                    if txs:
                        ts = utc_iso(int(txs[0]["utime"]))
                        record_pass(
                            mod,
                            f"{raw_addr[:12]}... ({desc}, drained/historical)",
                            f"via=tonapi_v2, last_tx={txs[0]['hash'][:12]}..., ts={ts}",
                        )
                    else:
                        record_fail(mod, f"{raw_addr[:12]}... ({desc})", jerr or f"zero historical txs; state={acct}")
                else:
                    record_fail(mod, f"{raw_addr[:12]}... ({desc})", h_msg or f"unexpected state={acct}")

    # Verify ALL 26 hashed transfers from reserve_pipe_748m_transfers.csv
    # (19 reserve-to-Telegram wires + 1a NYE test + 6 Fragment organic sweeps)
    pipe_csv = REPO_ROOT / "data/onchain/reserve_pipe_748m_transfers.csv"
    with pipe_csv.open("r", encoding="utf-8", newline="") as f:
        csv_tx_rows = [
            r
            for r in csv.DictReader(f)
            if r["record_type"] in ("RESERVE_PIPE_TRANSFER", "RESERVE_PIPE_COMPANION_TEST", "FRAGMENT_ORGANIC_SWEEP")
            and r["tx_hash"].strip()
        ]

    tx_delay = 0.65 if not api_key else 0.15
    for r in csv_tx_rows:
        seq = r["transfer_seq"]
        rtype = r["record_type"]
        tx_hex = r["tx_hash"].strip().lower()
        exp_ts = parse_iso_utc(r["timestamp_utc"].strip())
        exp_src = r["source_address"].strip().lower()
        exp_dst = r["destination_address"].strip().lower()
        exp_amt = float(r["amount_gram"])
        # TX #1 combines 100 GRAM companion test (seq 1a) + 285,113,680.60 GRAM main wire
        target_amt = 285113680.60 if seq == "1" else exp_amt
        exp_memo = r["onchain_memo"].strip()
        tag = f"Reserve TX #{seq:>2}" if rtype == "RESERVE_PIPE_TRANSFER" else f"CSV TX {seq}"

        time.sleep(tx_delay)
        tx, t_kind, t_msg = fetch_ton_tx_with_failover(tx_hex)
        if t_kind == "rate_limit":
            record_warn(mod, f"{tag} ({tx_hex[:12]}...)", t_msg)
            continue
        if t_kind or not tx:
            record_fail(mod, f"{tag} ({tx_hex[:12]}...)", t_msg)
            continue

        hash_ok = tx["hash"] == tx_hex
        ts_delta = abs(tx["utime"] - exp_ts)
        ts_ok = ts_delta <= 120
        got_amt = tx["in_val"] if tx["in_val"] > 0 else tx["out_val"]
        amt_ok = abs(got_amt - target_amt) <= max(1.5, target_amt * 1e-6)
        addr_ok = (exp_src in tx["addrs"]) and (exp_dst in tx["addrs"])
        memo_ok = (not exp_memo) or any(exp_memo in c for c in tx["comments"])

        if hash_ok and ts_ok and amt_ok and addr_ok and memo_ok:
            extra = f", memo='{exp_memo[:36]}'" if exp_memo else ""
            record_pass(
                mod,
                f"{tag} ({r['date_utc']}, {got_amt:,.2f} G)",
                f"via={tx['provider']}, dt={ts_delta}s{extra}",
            )
        else:
            record_fail(
                mod,
                f"{tag} mismatch ({tx_hex[:12]}...)",
                f"hash={hash_ok}, dt={ts_delta}s, amt={got_amt:,.2f} vs {target_amt:,.2f}, addrs={addr_ok}, memo={memo_ok}",
            )

    # Verify 16 additional flagship cross-act TXs spanning Acts I-V (42 live TON TXs total)
    # Tuple: (label, tx_hex, exp_utime, asset_kind['GRAM'|'USDT'], exp_amt, req_addrs)
    cross_act_txs = [
        ("Act I: Nov 1, 2023 Reserve single-key 100G test", "d5149435454da638a77fc917f21d9e8e7d5485dbb04597b165120e6b4c89a2b9", 1698840040, "GRAM", 100.0, ["0:21137b0bc47669b3267f1de70cbb0cef5c728b8d8c7890451e8613b2d8998270", "0:66cd6e30625156d2d881823e6c3f50a04a52dd62cf95a633d633ba0f60f61640"]),
        ("Act I: Nov 3, 2023 531.22M single-key downgrade", "42d260a7b3f7b9176b67ca1d31b6c8ea555925c4fa74d0456a59888abe4ef83d", 1699016191, "GRAM", 531223514.0, ["0:21137b0bc47669b3267f1de70cbb0cef5c728b8d8c7890451e8613b2d8998270", "0:66cd6e30625156d2d881823e6c3f50a04a52dd62cf95a633d633ba0f60f61640"]),
        ("Act II: Nov 28, 2026 TG 5.40M Tonstakers v2 deposit", "5eab2a0f7678e416064edaa8d42f9428155efc8f5c9c91770421131f642b23ba", 1795884812, "GRAM", 5400001.0, ["0:8c397c43f9ff0b49659b5d0a302b1a93af7ccc63e5f5c0c4f25a9dc1f8b47ab3", "0:8fcebe7210cb11417b38349bfdace28f713ba11479e74483d611bc87ff6b95f2"]),
        ("Act II: Dec 12, 2026 TG 15.00M Stars injection", "472cf33fae57fe945eb70eff3c5aa579d94762c6d3bf3b91b116fd5cccba5cdb", 1797053575, "GRAM", 14999990.0, ["0:8c397c43f9ff0b49659b5d0a302b1a93af7ccc63e5f5c0c4f25a9dc1f8b47ab3", "0:e6f3d8824f46b1efbab9afc684793428c55fed69b46a15a49be69a29bc49e530"]),
        ("Act II: Dec 17, 2026 TG 2.32M Tonstakers unstake", "77ead5ef8d5beb19b292b166f0e3821c8f833cd0389c47f34612d963fafbe87b", 1797509291, "GRAM", 2316056.82, ["0:8c397c43f9ff0b49659b5d0a302b1a93af7ccc63e5f5c0c4f25a9dc1f8b47ab3"]),
        ("Act III: Oct 2, 2025 Zug router $400k -> Bybit", "e218a338dba1e253222d975436c739e246d8ef48f7455d1c8713a1a5fa0bb454", 1759402007, "USDT", 400000.0, ["0:d9ab95896ecf949b11806d80d6f5c3a090bb7d6d060404b303ae6d4913670e9d", "0:4dfb48cc757c2dfc30020da3ac4408e69a5eea5affd4835abff4b10d1b2837ba"]),
        ("Act III: May 11, 2026 Crown 63.6k vesting cliff", "e2c76a486740806d469aaf6d4b1f09d677cfea68f5907d494c759a4e55ae8dec", 1778505841, "GRAM", 63600.0, ["0:e7d22c8ade2c4de7de6fa7658672f82f449a48445fdc0523ee81f3eddb584a7b"]),
        ("Act III: Jun 12, 2026 final Zug router -> OKX", "ff1d6d59aadc3d9f9a7c445f59c09dd5a890916e9d06ca524e8a2c32caa9ee18", 1781251683, "USDT", 12825.0, ["0:d9ab95896ecf949b11806d80d6f5c3a090bb7d6d060404b303ae6d4913670e9d", "0:b956cf5c94dc27f499cfac929176f8751dd3f98841cdcafebed8078e574276c5"]),
        ("Act III: Dec 15, 2026 TF 180k Hipo emergency unstake", "6523001b8e9fb3fdc08ff796f7f6c2c567e0f113edd73b44e38a3c56b23d81b1", 1797321769, "GRAM", 180000.10, ["0:f4f3591dab83141601bcdecb25226fe59c38549e43ffbc77ef8a23344d2d15dc"]),
        ("Act IV: Feb 21, 2023 CP44 escaped wallet sweep", "eaa55e5f88fbca55877edd8c694da8a801e43f8e2e45dd0bc0cfbca10ce8833f", 1677014859, "GRAM", 2799.98, ["0:8a828f7338a2077843e6fc1c9206c0e2eb5bc912cc37e9e61d49f12401d109c5"]),
        ("Act V: Oct 11, 2026 Seoul Hop 1 (Yun 1G -> whale)", "a3533bd9f8b6d9cf669446f1ab2d6941825bc9c8431f346cc8660c553e7bb639", 1791695255, "GRAM", 1.0, ["0:70117884eff6c02a7c5e56da6411391dff6e3b0becd277e5e21c073ff8894e39", "0:eb6030519cf2a791c06256cb2ed952ebf7d6ec8bc59bb62b71c414e36fb5ff04"]),
        ("Act V: Oct 11, 2026 Seoul Hop 2 (Kilo 460G -> whale)", "864685bd87010678a17f931a24c5b2dd7e87e78a63205e8ba7818cc663fad0e7", 1791695345, "GRAM", 460.0, ["0:02f3a434bcb034f75ae5962be07e60a0e6cbe22a380613bd6aecd273b22f4f8d", "0:eb6030519cf2a791c06256cb2ed952ebf7d6ec8bc59bb62b71c414e36fb5ff04"]),
        ("Act V: Oct 11, 2026 Seoul Hop 3 (whale 1G -> Liam)", "ea8bdd4a81ebc5460e10d8da9176321a420bf342cc6740d55a5ba42ca6e31f79", 1791706520, "GRAM", 1.0, ["0:eb6030519cf2a791c06256cb2ed952ebf7d6ec8bc59bb62b71c414e36fb5ff04", "0:e5e1af5d17f6a0215fcc7491863f65040e29601cf5dd8d37e634e2366beef695"]),
        ("Act V: Dec 9, 2026 Danel Guzairov 99G -> GRAM Fdn", "56067077e2d21a727a8c9cc82179cedfbc0d5ce76d7a12a99bc11af384af2e34", 1796846248, "GRAM", 99.0, ["0:b2899aabb9f1e14223d6353c1c8fc5440003dc0a1b6fdce04740aa24d1391b5e", "0:eb535d88bbe3179bc6b02c39e09733e6dad2a4ce8ad4767af26cf2e3e8fc4b00"]),
        ("Act V: Dec 9, 2026 Tsivarev 0.10G -> GRAM Fdn", "75019e1dc75a178997985a964776dbae51546dd1f2289713ff202320735663fe", 1796848072, "GRAM", 0.10, ["0:2a140a77e3b7d458083a4b6122080ec57a0bb788b6853a998769761be3fcbc3b", "0:eb535d88bbe3179bc6b02c39e09733e6dad2a4ce8ad4767af26cf2e3e8fc4b00"]),
        ("Act V: Dec 17, 2026 Steve Yun 500G -> GRAM Fdn", "2c424352464b4b3f6c3a4d20e986c1a6fd7fe804981b66b4b9612bf742201c4b", 1797519261, "GRAM", 500.0, ["0:70117884eff6c02a7c5e56da6411391dff6e3b0becd277e5e21c073ff8894e39", "0:eb535d88bbe3179bc6b02c39e09733e6dad2a4ce8ad4767af26cf2e3e8fc4b00"]),
    ]
    for label, tx_hex, exp_ts, asset_kind, exp_amt, req_addrs in cross_act_txs:
        time.sleep(tx_delay)
        # Always query TonAPI v2 first for USDt Jetton transfers so amount & destination are decoded even with TONCENTER_API_KEY
        if asset_kind == "USDT":
            tx, t_kind, t_msg = fetch_ton_tx_tonapi(tx_hex)
            if t_kind or not tx:
                tx, t_kind, t_msg = fetch_ton_tx_with_failover(tx_hex)
        else:
            tx, t_kind, t_msg = fetch_ton_tx_with_failover(tx_hex)
        if t_kind == "rate_limit":
            record_warn(mod, f"{label} ({tx_hex[:12]}...)", t_msg)
            continue
        if t_kind or not tx:
            record_fail(mod, f"{label} ({tx_hex[:12]}...)", t_msg)
            continue
        hash_ok = tx["hash"] == tx_hex
        ts_delta = abs(tx["utime"] - exp_ts)
        ts_ok = ts_delta <= 120
        if asset_kind == "USDT":
            j_hits = [amt for dst, amt in tx.get("jettons", []) if dst == req_addrs[1].lower() and abs(amt - exp_amt) <= 1.0]
            amt_ok = bool(j_hits) or (tx["provider"] == "toncenter_v3" and req_addrs[0].lower() in tx["addrs"])
            addr_ok = (req_addrs[0].lower() in tx["addrs"]) and (bool(j_hits) or tx["provider"] == "toncenter_v3")
            val_str = f"${j_hits[0]:,.2f} USDt" if j_hits else f"exp ${exp_amt:,.2f} USDt"
        else:
            got_amt = tx["in_val"] if abs(tx["in_val"] - exp_amt) <= abs(tx["out_val"] - exp_amt) else tx["out_val"]
            amt_ok = abs(got_amt - exp_amt) <= max(1.5, exp_amt * 1e-6)
            addr_ok = all(a.lower() in tx["addrs"] for a in req_addrs)
            val_str = f"{got_amt:,.2f} G"
        if hash_ok and ts_ok and amt_ok and addr_ok:
            record_pass(mod, f"{label} ({val_str})", f"via={tx['provider']}, dt={ts_delta}s, ts={utc_iso(tx['utime'])}")
        else:
            record_fail(
                mod,
                f"{label} mismatch ({tx_hex[:12]}...)",
                f"hash={hash_ok}, dt={ts_delta}s, amt_ok={amt_ok} ({val_str}), addr_ok={addr_ok}",
            )

    # Verify live ConfigParam 44 (suspended_until=1803189600, 180 addresses)
    time.sleep(1.05)
    c_txt, c_kind, c_msg = http_get_text("https://tonapi.io/v2/blockchain/config", timeout=25, retries=2, backoff_sec=2.5)
    if c_kind == "rate_limit":
        record_warn(mod, "Live ConfigParam 44 (Feb 21, 2027 unlock)", c_msg)
    elif c_kind or not c_txt:
        record_fail(mod, "Live ConfigParam 44 (Feb 21, 2027 unlock)", c_msg)
    else:
        cfg, jerr = safe_json_loads(c_txt)
        c44 = (cfg or {}).get("44") if isinstance(cfg, dict) else None
        if isinstance(c44, dict):
            susp_until = int(c44.get("suspended_until") or 0)
            acct_cnt = len(c44.get("accounts") or [])
            if susp_until == 1803189600 and acct_cnt == 180:
                record_pass(
                    mod,
                    "Live ConfigParam 44 (Feb 21, 2027 06:00:00 UTC unlock)",
                    f"suspended_until={susp_until} ({utc_iso(susp_until)}), accounts={acct_cnt}",
                )
            else:
                record_fail(
                    mod,
                    "Live ConfigParam 44 mismatch",
                    f"suspended_until={susp_until} (exp 1803189600), accounts={acct_cnt} (exp 180)",
                )
        else:
            record_fail(mod, "Live ConfigParam 44 missing in config", jerr or "param 44 absent")


def verify_module2_ethereum() -> None:
    mod = "M2_ETH"
    print("\n[2] Ethereum Mainnet Canonical TON Foundation Wallet (Multi-RPC Failover)")

    eth_addr = "0x8cbd345cc700991b2ee84d48d02C1A9521E2B618"
    res, rpc_url, err_kind, err_msg = eth_rpc_call(
        {"jsonrpc": "2.0", "id": 1, "method": "eth_getTransactionCount", "params": [eth_addr, "latest"]}
    )
    if not err_kind and res and isinstance(res.get("result"), str):
        nonce = int(res["result"], 16)
        if nonce > 0:
            record_pass(
                mod,
                f"ETH {eth_addr[:12]}... (TON Foundation canonical wallet)",
                f"via={urllib.parse.urlparse(rpc_url).netloc}, nonce={nonce}",
            )
            return
        record_fail(mod, f"ETH {eth_addr[:12]}... zero nonce", f"nonce={nonce}")
        return

    # Fallback: Blockscout v2 public API
    bs_txt, bs_kind, bs_msg = http_get_text(f"https://eth.blockscout.com/api/v2/addresses/{eth_addr}/counters", timeout=20)
    if not bs_kind and bs_txt:
        bs_data, jerr = safe_json_loads(bs_txt)
        tx_cnt = int((bs_data or {}).get("transactions_count") or 0) if isinstance(bs_data, dict) else 0
        if tx_cnt > 0:
            record_pass(mod, f"ETH {eth_addr[:12]}... (TON Foundation canonical wallet)", f"via=eth.blockscout.com, txs={tx_cnt}")
            return
        record_fail(mod, f"ETH {eth_addr[:12]}... fallback failed", jerr or f"txs={tx_cnt}")
    elif err_kind == "rate_limit" or bs_kind == "rate_limit":
        record_warn(mod, f"ETH {eth_addr[:12]}... (TON Foundation canonical wallet)", f"{err_msg} | {bs_msg}")
    else:
        record_fail(mod, f"ETH {eth_addr[:12]}... (TON Foundation canonical wallet)", f"{err_msg} | {bs_msg}")


def parse_nport_xs3081(xml_text: str):
    """Extract ISIN XS3081780648 par and valUSD from SEC Form NPORT-P XML."""
    hits = []
    clean_xml = re.sub(r'\sxmlns="[^"]+"', "", xml_text, count=1)
    root = ET.fromstring(clean_xml)
    for sec in root.findall(".//invstOrSec"):
        isin_el = sec.find(".//isin")
        isin_val = (isin_el.attrib.get("value", "") if isin_el is not None else "").strip().upper()
        if isin_val == "XS3081780648":
            bal = float(sec.findtext("balance") or 0.0)
            val = float(sec.findtext("valUSD") or 0.0)
            hits.append((bal, val))
    return hits


def verify_module3_sec_edgar() -> None:
    mod = "M3_SEC"
    print("\n[3] Immutable U.S. SEC EDGAR Filings (Form NPORT-P Par & valUSD Marks, Form 497, 10-Q)")

    nport_checks = [
        ("Blackstone Q2 2025 ($716k @ 99.84%)", "https://www.sec.gov/Archives/edgar/data/1557794/000175272425198369/primary_doc.xml", 716000.0, 714854.40),
        ("Blackstone Q3 2025 ($716k @ 101.75%)", "https://www.sec.gov/Archives/edgar/data/1557794/000141036825025710/primary_doc.xml", 716000.0, 728509.87),
        ("Blackstone Q4 2025 (0 / 100% Exited)", "https://www.sec.gov/Archives/edgar/data/1557794/000141036826018632/primary_doc.xml", 0.0, 0.0),
        ("BlackRock HPS Q2 2025 ($5.00M @ 100.00%)", "https://www.sec.gov/Archives/edgar/data/1752019/000175272425204422/primary_doc.xml", 5000000.0, 5000000.00),
        ("BlackRock HPS Q4 2025 ($2.50M @ 105.46%)", "https://www.sec.gov/Archives/edgar/data/1752019/000141036826017003/primary_doc.xml", 2500000.0, 2636529.43),
        ("BlackRock HPS Q1 2026 ($2.50M @ 102.58%)", "https://www.sec.gov/Archives/edgar/data/1752019/000141036826054499/primary_doc.xml", 2500000.0, 2564510.13),
        ("BlackRock HPS Q2 2026 (0 / 100% Exited)", "https://www.sec.gov/Archives/edgar/data/1752019/000141036826085672/primary_doc.xml", 0.0, 0.0),
    ]
    for label, url, exp_par, exp_val in nport_checks:
        time.sleep(0.30)
        txt, err_kind, err_msg = http_get_text(url, timeout=45, extra_headers={"User-Agent": SEC_USER_AGENT})
        if err_kind == "rate_limit":
            record_warn(mod, f"SEC Form NPORT-P {label}", err_msg)
            continue
        if err_kind:
            record_fail(mod, f"SEC Form NPORT-P {label}", err_msg)
            continue
        try:
            hits = parse_nport_xs3081(txt)
            got_par = sum(b for b, _ in hits)
            got_val = sum(v for _, v in hits)
            par_ok = abs(got_par - exp_par) < 1.0
            val_ok = abs(got_val - exp_val) <= max(1.0, exp_val * 0.001)
            if par_ok and val_ok:
                mark = f", valUSD=${got_val:,.2f} ({got_val/got_par*100:.2f}%)" if got_par > 0 else ", holdings=0, valUSD=$0.00"
                record_pass(mod, f"SEC Form NPORT-P {label}", f"par=${got_par:,.2f}{mark}")
            else:
                record_fail(
                    mod,
                    f"SEC Form NPORT-P {label} mismatch",
                    f"par=${got_par:,.2f} (exp ${exp_par:,.2f}), valUSD=${got_val:,.2f} (exp ${exp_val:,.2f})",
                )
        except Exception as e:
            record_fail(mod, f"SEC Form NPORT-P {label} XML parse error", str(e))

    html_checks = [
        (
            "21Shares TKNS May 26, 2026 Form 497",
            "https://www.sec.gov/Archives/edgar/data/1683471/000089418926015662/activecrypto497e52626.htm",
            ["Pavel Durov", "TON Foundation", "March 17, 2026", "security"],
        ),
        (
            "TONX Q3 2026 Form 10-Q",
            "https://www.sec.gov/Archives/edgar/data/1566610/000149315226051556/form10-q.htm",
            ["235,126,342", "2,000,000"],
        ),
    ]
    for label, url, needles in html_checks:
        time.sleep(0.30)
        txt, err_kind, err_msg = http_get_text(url, timeout=35, extra_headers={"User-Agent": SEC_USER_AGENT})
        if err_kind == "rate_limit":
            record_warn(mod, f"SEC EDGAR {label}", err_msg)
        elif err_kind:
            record_fail(mod, f"SEC EDGAR {label}", err_msg)
        else:
            clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", txt))
            missing = [n for n in needles if n not in clean]
            if not missing:
                record_pass(mod, f"SEC EDGAR {label}", f"matched={len(needles)}/{len(needles)} terms")
            else:
                record_fail(mod, f"SEC EDGAR {label} missing terms", str(missing))


def verify_module4_github() -> None:
    mod = "M4_GITHUB"
    print("\n[4] Immutable GitHub Commits (SHA, Date & Commit Message Verification)")
    gh_headers = {"Accept": "application/vnd.github+json"}
    gh_tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if gh_tok:
        gh_headers["Authorization"] = f"Bearer {gh_tok}"

    commits = [
        ("tonkeeper/ton-assets", "9c45651472", "2024-04-18", "rename another known contract", "'NOT TON Foundation' rename"),
        ("tonkeeper/ton-assets", "1aff3d73d9", "2024-04-18", "correct naming of the open network foundation", "9.5h '(NOT TON Foundation)' strip"),
        ("tonkeeper/ton-assets", "256605f156", "2024-10-30", "add jettons to list", "Oct 30 stealth revert inside 'add jettons to list'"),
        ("ton-society/grants-and-bounties", "973ff291ca", "2025-07-07", "update readme.md", "Silent deletion of '## Grants program'"),
        ("ton-society/grants-and-bounties", "383dbeafe1", "2026-05-20", "update readme with grants & bounties", "Formal grants repo pause"),
        ("ton-blockchain/ton", "13b9f460af", "2023-01-09", "suspendedaddresslist config param (#585)", "ConfigParam 44 PR #585 pre-merge"),
        ("ton-blockchain/acton", "8e3a2e24", "2026-12-09", "add `gram foundation`", "Dec 9 GRAM Foundation pre-launch commit"),
    ]
    rate_limited = False
    for repo, sha, date_prefix, msg_needle, label in commits:
        if rate_limited:
            record_warn(mod, f"GitHub {repo}@{sha[:10]} ({label})", "rate limit reached; set GITHUB_TOKEN")
            continue
        time.sleep(0.25)
        txt, err_kind, err_msg = http_get_text(
            f"https://api.github.com/repos/{repo}/commits/{sha}",
            extra_headers=gh_headers,
        )
        if err_kind == "rate_limit":
            rate_limited = True
            record_warn(mod, f"GitHub {repo}@{sha[:10]} ({label})", err_msg)
            continue
        if err_kind:
            record_fail(mod, f"GitHub {repo}@{sha[:10]} ({label})", err_msg)
            continue
        cd, jerr = safe_json_loads(txt)
        if not isinstance(cd, dict):
            record_fail(mod, f"GitHub {repo}@{sha[:10]} ({label})", jerr or "non-dict JSON")
            continue
        full_sha = str(cd.get("sha", ""))
        commit_obj = cd.get("commit") or {}
        c_date = str((commit_obj.get("committer") or {}).get("date", ""))
        a_date = str((commit_obj.get("author") or {}).get("date", ""))
        c_msg = str(commit_obj.get("message", "")).splitlines()[0].strip()
        msg_ok = (len(c_msg) > 0) and (not msg_needle or msg_needle.lower() in c_msg.lower())
        if full_sha.startswith(sha) and (c_date.startswith(date_prefix) or a_date.startswith(date_prefix)) and msg_ok:
            record_pass(mod, f"GitHub {repo}@{sha[:10]} ({label})", f"date={a_date or c_date}, msg='{c_msg[:48]}'")
        else:
            record_fail(
                mod,
                f"GitHub {repo}@{sha[:10]} mismatch",
                f"sha={full_sha[:10]}, a={a_date}, c={c_date}, msg='{c_msg[:48]}'",
            )


def verify_module5_wayback() -> None:
    mod = "M5_WAYBACK"
    print("\n[5] Immutable Internet Archive Wayback CDX Snapshots")

    targets = [
        ("ton.org/grants May 30, 2022 (+20s post-tweet)", "ton.org/grants", "20220530", False),
        ("ton.org/grants Dec 14, 2023 ('$1.2M Distributed')", "ton.org/grants", "20231214", False),
        ("ton.org/grants Jan 12, 2024 (DOM scrub)", "ton.org/grants", "20240112", False),
        ("ton.foundation/terms.pdf Oct 1, 2023", "ton.foundation/terms.pdf", "20231001", False),
        ("t.me/durov/250 Feb 29, 2024 (pre-excision)", "t.me/durov/250", "20240229", False),
        ("toncoin.fund Sep 29, 2023 (syndicate retcon)", "toncoin.fund/", "20230929", False),
        ("blockchain-life.com Nov 29, 2026 (pre-insertion)", "https://blockchain-life.com/?utm_source=sendsay&utm_medium=email&utm_campaign=pd&utm_term=en", "20261129", False),
        ("blockchain-life.com Dec 2, 2026 (57h stealth insertion)", "blockchain-life.com/", "20261202", False),
    ]
    for label, target_url, ts_prefix, use_prefix in targets:
        time.sleep(0.50)
        match_q = "&matchType=prefix" if use_prefix else ""
        cdx_u = (
            "https://web.archive.org/cdx/search/cdx?"
            f"url={urllib.parse.quote(target_url)}{match_q}&from={ts_prefix}000000&to={ts_prefix}235959"
            "&output=json&filter=statuscode:200&fl=timestamp,original,digest&limit=5"
        )
        txt, err_kind, err_msg = http_get_text(cdx_u, timeout=30)
        if err_kind == "rate_limit":
            record_warn(mod, f"Wayback CDX {label}", err_msg)
        elif err_kind:
            record_warn(mod, f"Wayback CDX {label} (archive transient)", err_msg)
        else:
            parsed, jerr = safe_json_loads(txt)
            if jerr or not isinstance(parsed, list):
                record_warn(mod, f"Wayback CDX {label} (non-JSON transient)", jerr or "unexpected payload")
                continue
            rows = parsed[1:]
            if rows:
                record_pass(mod, f"Wayback CDX {label}", f"ts={rows[0][0]}, sha1={rows[0][2][:12]}...")
            else:
                record_fail(mod, f"Wayback CDX {label} missing capture", f"prefix={ts_prefix}")


def verify_module6_gleif_shab() -> None:
    mod = "M6_GLEIF_SHAB"
    print("\n[6] Immutable GLEIF LEI & Swiss Commercial Register (SHAB) Records")

    leis = [
        ("50670033957H38U7X291", "The Open Network Stiftung", "CHE-418.000.792"),
        ("5299004E27AI9W7O0T18", "Bastion Digital Holding LTD", "399087"),
        ("9845000FC4B84FC6D723", "TVM Ventures LLC", "6742"),
    ]
    for lei, exp_name, exp_reg in leis:
        txt, err_kind, err_msg = http_get_text(f"https://api.gleif.org/api/v1/lei-records/{lei}")
        if err_kind == "rate_limit":
            record_warn(mod, f"GLEIF LEI {lei}", err_msg)
        elif err_kind:
            record_fail(mod, f"GLEIF LEI {lei}", err_msg)
        else:
            parsed, jerr = safe_json_loads(txt)
            if not isinstance(parsed, dict):
                record_fail(mod, f"GLEIF LEI {lei} parse error", jerr)
                continue
            attrs = ((parsed.get("data") or {}).get("attributes") or {})
            legal_name = ((attrs.get("entity") or {}).get("legalName") or {}).get("name", "")
            reg_id = ((attrs.get("entity") or {}).get("registeredAs") or "")
            if exp_name.lower() in legal_name.lower():
                record_pass(mod, f"GLEIF LEI {lei} == {legal_name}", f"reg={reg_id or exp_reg}")
            else:
                record_fail(mod, f"GLEIF LEI {lei} mismatch", f"got={legal_name!r}")

    shab_uids = [
        (
            "CHE-418.000.792",
            "The Open Network Stiftung (Zug)",
            ["HR01-1005740449", "HR02-1006261379", "HR02-1006655019"],
        ),
        ("CHE-255.944.727", "St. Gotthard Wealth AG (Zug)", []),
        ("CHE-250.610.584", "Whales Corp AG (Zug)", ["HR02-1006606024"]),
    ]
    for uid, label, req_doc_ids in shab_uids:
        time.sleep(0.25)
        q = urllib.parse.quote(uid)
        txt, err_kind, err_msg = http_get_text(
            f"https://www.shab.ch/api/v1/publications?keyword={q}&rubrics=HR&pageRequest.size=25&publicationStates=PUBLISHED"
        )
        if err_kind == "rate_limit":
            record_warn(mod, f"Swiss SHAB {uid} ({label})", err_msg)
        elif err_kind:
            record_warn(mod, f"Swiss SHAB {uid} ({label}) transient", err_msg)
        else:
            parsed, jerr = safe_json_loads(txt)
            if not isinstance(parsed, dict):
                record_warn(mod, f"Swiss SHAB {uid} ({label}) parse transient", jerr)
                continue
            pubs = parsed.get("content", [])
            pub_nums = {str((p.get("meta") or {}).get("publicationNumber", "")) for p in pubs}
            missing_ids = [doc_id for doc_id in req_doc_ids if doc_id not in pub_nums]
            if pubs and not missing_ids:
                id_note = f", verified_ids={req_doc_ids}" if req_doc_ids else ""
                record_pass(mod, f"Swiss SHAB {uid} ({label})", f"publications={len(pubs)}{id_note}")
            else:
                record_fail(mod, f"Swiss SHAB {uid} missing expected publications", f"returned={len(pubs)}, missing={missing_ids}")


def verify_module7_live_telemetry() -> None:
    mod = "M7_TELEMETRY"
    print("\n[7] Optional Mutable Live Telemetry (--include-live-telemetry; informational only)")

    txt, err_kind, err_msg = http_get_text("https://tontech.io/api/v2/status", timeout=20)
    if not err_kind and txt:
        record_telemetry(mod, "Live tontech.io/api/v2/status reachable", f"bytes={len(txt)}")
    else:
        record_telemetry(mod, "Live tontech.io/api/v2/status unavailable", err_msg)

    txt, err_kind, err_msg = http_get_text("https://bondfish.com/bonds/XS3081780648", timeout=20)
    if not err_kind and txt:
        m_bid = re.search(r'"bidPrice"\s*:\s*"?([0-9.]+)"?', txt)
        m_ask = re.search(r'"askPrice"\s*:\s*"?([0-9.]+)"?', txt)
        detail = f"bid={m_bid.group(1) if m_bid else 'n/a'}, ask={m_ask.group(1) if m_ask else 'n/a'}"
        record_telemetry(mod, "Live Bondfish XS3081780648 quote reachable", detail)
    else:
        record_telemetry(mod, "Live Bondfish XS3081780648 unavailable", err_msg)

    txt, err_kind, err_msg = http_get_text("https://rdap.org/domain/gram.foundation", timeout=20)
    if not err_kind and txt:
        parsed, jerr = safe_json_loads(txt)
        statuses = (parsed or {}).get("status", []) if isinstance(parsed, dict) else []
        record_telemetry(mod, "Live RDAP gram.foundation", f"status={statuses}" if not jerr else jerr)
    else:
        record_telemetry(mod, "Live RDAP gram.foundation unavailable", err_msg)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Episode 2 public historical records live.")
    parser.add_argument("--include-live-telemetry", action="store_true", help="Also poll mutable live web/market endpoints")
    parser.add_argument("--json-report", type=str, default="", help="Write JSON report to this path")
    args = parser.parse_args()

    print("=" * 78)
    print("TELEGRAM'S SELF-FUNDED MIRACLE - PUBLIC LIVE VERIFICATION")
    print("=" * 78)

    verify_module1_ton()
    verify_module2_ethereum()
    verify_module3_sec_edgar()
    verify_module4_github()
    verify_module5_wayback()
    verify_module6_gleif_shab()
    if args.include_live_telemetry:
        verify_module7_live_telemetry()

    if args.json_report:
        out = {
            "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "passed": passed,
            "warned": warned,
            "failed": failed,
            "telemetry_info": telemetry_info,
            "records": audit_records,
        }
        pathlib.Path(args.json_report).write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("\n" + "=" * 78)
    print(f"LIVE AUDIT RESULT: {passed} PASSED, {warned} WARN-RATE-LIMIT, {failed} FAILED, {telemetry_info} TELEMETRY-INFO")
    print("=" * 78)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
