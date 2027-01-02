# Decisions

- Amounts are integer minor units. Never float.
- `ledger.money.parse_amount(text)` is imported by scripts outside this repository.
- Minor units follow ISO 4217 (most currencies 2, JPY 0, KWD 3).
- legacy/ is frozen.
