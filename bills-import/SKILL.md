---
name: Bills Import
description: Import Gmail/Alipay/WeChat/bank statements into PIM bills with ledger-first dedupe, no duplicate writes, and no intermediate files.
---

# Bills Import

Use this skill whenever the user says 记账、导入账单、下载账单、处理账单、对账。

## Hard rules

1. Read `~/Nexus/PIM/.pim/AGENT.md`, `~/Nexus/PIM/bills/AGENT.md`,
   `~/Nexus/PIM/bills/README.md`, `bills/accounts/*.bean`, and the latest
   `bills/reconciliation/*.bean` before acting.
2. Run the baseline gate first:

   ```sh
   cd ~/Nexus/PIM
   ./.pim/scripts/pim bills check --balances
   ```

   Stop if it fails.
3. Never modify history locked by the latest `balance` assertion. Only write
   transactions strictly after the latest reconciliation date.
4. Never generate normalized JSON, reconciliation reports, temp JSON, or other
   intermediate files. Parse in memory and report in chat.
5. Never print, echo, or write ZIP passwords. Use macOS Keychain services:
   `pim-bills-alipay`, `pim-bills-wechat`, `pim-bills-citic`.
6. Only write new cash-flow events. Skip waiting/cancelled/failed orders,
   zero-amount orders, and fully refunded pairs whose net cash flow is zero.
7. Ambiguous account/amount/split goes to `bills/pending.jsonl`; do not guess.

## Dedupe order

For every parsed row:

1. Exact `(source, tx_id)` already in the ledger -> `already`.
2. `tx_id` found in another transaction's `linked_id` -> `linked`.
3. Fuzzy ledger match: same amount and date within ±2 days, or same account
   last4 + similar payee -> `duplicate_candidate`; do not write.
4. Cross-source wallet/bank duplicate: one expense leg only; the other is
   `settlement` / `internal_transfer`.
5. Non-event: waiting payment, zero amount, failed/cancelled, fully refunded
   pair with net zero -> `non_event`.
6. Otherwise -> `new`.

## Workflow

1. Determine the statement period and source.
2. If Gmail:
   - Attachments: `gmail_search` + `gmail_download_attachments`.
   - Download links (WeChat): `gmail_extract_links` + `gmail_download_link`.
   - Raw files stay in `~/Library/Application Support/PIM/inbox/`.
3. For encrypted ZIPs: `bills_inspect_zip` then `bills_unlock_zip` with the
   right `keychain_service`. Use `allow_bruteforce=true` only for the user's
   own statement and only when the user says the password is 6 digits.
4. Parse with `bills_parse_alipay_csv` / `bills_parse_wechat_xlsx` /
   `bills_parse_pdf_text`. Do not write files.
5. Run the overlap check before writing:

   ```sh
   uv run --project ~/Nexus/Toolkit/MCPs/bills --with beancount \
     python ~/Nexus/Toolkit/Skills/bills-import/scripts/check_overlap.py \
     --source alipay --statement /path/to/statement.csv
   ```

   It prints `already / linked / duplicate_candidate / non_event / new`.
6. If the latest reconciliation date is after all statement dates, report the
   classification and stop; do not write.
7. For truly `new` rows, follow `bills/AGENT.md`: insert into the correct
   `journal/YYYY/YYYY-MM.bean` in date order, preserve formatting, run
   `pim bills check --balances`, then commit with an `import:` prefix.
8. After the batch is fully processed and the gate passes, call
   `bills_cleanup` with the exact raw ZIP/PDF/CSV/XLSX files and extracted
   directories from this batch. Delete only files under
   `~/Library/Application Support/PIM/inbox/`.
   - If nothing new was written because the period is fully reconciled, the
     gate already passed; clean up the raw files for that batch too.
   - If the gate fails, the import is ambiguous, or a file remains pending,
     keep the raw files for diagnosis.
9. Never write `pending.jsonl` for non-events. Only use it for genuinely
   ambiguous cash-flow events.

## Report format

Keep the final report short:

- statement period and source
- total rows
- already / linked / duplicate_candidate / non_event / new counts
- files changed
- gate result
- commit hash, if any

Do not include account numbers, ZIP passwords, or full transaction dumps.
