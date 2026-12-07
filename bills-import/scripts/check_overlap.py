#!/usr/bin/env python3
"""Dry-run a statement against the PIM Beancount ledger.

No files are written. Prints a JSON classification:
already / linked / duplicate_candidate / non_event / new.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# Make the installed Bills MCP runtime parsers and txid helper importable (macOS/Linux/Windows).
_data_home = (
    os.environ.get("XDG_DATA_HOME")
    or (os.environ.get("LOCALAPPDATA") if sys.platform == "win32" else None)
    or str(Path.home() / ".local" / "share")
)
MCP_BILLS = Path(
    os.environ.get("BILLS_MCP_DIR", Path(_data_home) / "opencode" / "mcps" / "bills")
).expanduser()
sys.path.insert(0, str(MCP_BILLS))
sys.path.insert(0, str(MCP_BILLS / "scripts"))

from beancount import loader  # noqa: E402
from beancount.core import data  # noqa: E402
from bills_mcp import parse_alipay_csv, parse_wechat_xlsx  # noqa: E402
from txid import TX_ID_RE, make_tx_id  # noqa: E402

SOURCE_TITLES = {"alipay": "Alipay", "wechat": "WeChat"}


def parse_date(value: str) -> date | None:
    try:
        return datetime.strptime(value[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def time_kind(value: str) -> str | None:
    """Return 'date' / 'full' for a valid statement timestamp, else None."""
    text = str(value or "").strip()
    try:
        if len(text) == 10:
            date.fromisoformat(text)
            return "date"
        if len(text) == 19:
            datetime.fromisoformat(text)
            return "full"
    except ValueError:
        return None
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Dry-run statement against ledger"
    )
    parser.add_argument("--source", required=True, choices=["alipay", "wechat"])
    parser.add_argument("--statement", required=True)
    parser.add_argument(
        "--ledger",
        default=str(Path.home() / "Nexus" / "Bills" / "main.bean"),
    )
    args = parser.parse_args()

    statement = Path(args.statement).expanduser().resolve()
    if args.source == "alipay":
        parsed = parse_alipay_csv(str(statement))
    else:
        parsed = parse_wechat_xlsx(str(statement))
    rows = parsed.get("transactions", [])

    entries, errors, _ = loader.load_file(args.ledger)
    if errors:
        print(json.dumps({"error": "ledger_load_failed", "count": len(errors)}))
        return 2

    ledger_keys: set[tuple[str, str]] = set()
    ledger_linked: set[str] = set()
    ledger_rows: list[dict] = []
    for txn in (e for e in entries if isinstance(e, data.Transaction)):
        meta = txn.meta or {}
        source = meta.get("source")
        tx_id = meta.get("tx_id")
        if source and tx_id:
            ledger_keys.add((source, tx_id))
        if meta.get("linked_id"):
            ledger_linked.add(meta["linked_id"])
        amounts = [
            abs(posting.units.number)
            for posting in txn.postings
            if posting.units and posting.units.number is not None
        ]
        ledger_rows.append(
            {
                "date": txn.date,
                "amounts": amounts,
                "source": source,
                "tx_id": tx_id,
                "payee": txn.payee or "",
                "narration": txn.narration or "",
            }
        )

    source_title = SOURCE_TITLES[args.source]
    report = {
        "source": source_title,
        "statement": str(statement),
        "rows": len(rows),
        "already": [],
        "linked": [],
        "duplicate_candidate": [],
        "non_event": [],
        "new": [],
        "time_invalid": [],
    }
    time_full = 0
    time_date_only = 0

    for row in rows:
        kind = time_kind(row.get("datetime", ""))
        if kind is None:
            report["time_invalid"].append(row)
            continue
        if kind == "full":
            time_full += 1
        else:
            time_date_only += 1

        raw_tx_id = row.get("raw_tx_id", "")
        existing_tx_id = row.get("tx_id")
        if (
            not raw_tx_id
            and existing_tx_id
            and not TX_ID_RE.fullmatch(str(existing_tx_id))
        ):
            # Backward compatibility: old MCP parser returned the raw platform
            # number in `tx_id` instead of a 20-digit numeric fingerprint.
            raw_tx_id = str(existing_tx_id)
        if raw_tx_id:
            tx_id = make_tx_id(source_title, raw_tx_id)
        else:
            tx_id = existing_tx_id or None
        row["tx_id"] = tx_id
        amount = abs(float(row.get("amount", 0) or 0))
        status = str(row.get("status", ""))
        direction = row.get("direction", "")

        if tx_id and (source_title, tx_id) in ledger_keys:
            report["already"].append(row)
            continue
        if tx_id and tx_id in ledger_linked:
            report["linked"].append(row)
            continue

        # 等待付款、失败、取消、零金额、全额退款都不产生新的净现金流。
        if (
            amount == 0
            or any(
                token in status
                for token in ("等待付款", "已关闭", "已取消", "失败")
            )
            or "已全额退款" in status
        ):
            report["non_event"].append(row)
            continue

        row_date = parse_date(row.get("datetime", ""))
        fuzzy = False
        if row_date:
            for existing in ledger_rows:
                if abs(existing["date"] - row_date) > timedelta(days=2):
                    continue
                if any(
                    abs(value - amount) <= 0.01 for value in existing["amounts"]
                ):
                    fuzzy = True
                    break
        if fuzzy:
            report["duplicate_candidate"].append(row)
            continue

        report["new"].append(row)

    summary = {
        "source": source_title,
        "rows": len(rows),
        "time": {
            "invalid": len(report["time_invalid"]),
            "full": time_full,
            "date_only": time_date_only,
        },
        **{
            key: len(report[key])
            for key in (
                "already",
                "linked",
                "duplicate_candidate",
                "non_event",
                "new",
            )
        },
        "items": report,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
