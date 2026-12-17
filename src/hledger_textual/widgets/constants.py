"""Shared constants used across widgets, panes, and screens."""

from __future__ import annotations

from hledger_textual.models import TransactionStatus
from hledger_textual.recurring import SUPPORTED_PERIODS

PASSTHROUGH_KEYS: frozenset[str] = frozenset(
    {
        "backspace",
        "delete",
        "left",
        "right",
        "home",
        "end",
        "tab",
        "shift+tab",
        "escape",
        "enter",
        "up",
        "down",
    }
)
"""Keys that should pass through to the default Input handler."""

TREE_INDENT = "  "
"""Visual indentation used per hierarchy level when rendering account trees."""

# ---------------------------------------------------------------------------
# Transaction form
# ---------------------------------------------------------------------------

TRANSACTION_STATUS_OPTIONS: list[tuple[str, TransactionStatus]] = [
    ("미표시", TransactionStatus.UNMARKED),
    ("보류 (!)", TransactionStatus.PENDING),
    ("확인 완료 (*)", TransactionStatus.CLEARED),
]
"""Selectable transaction statuses in the transaction form."""

STATUS_LABELS: dict[TransactionStatus, str] = {
    TransactionStatus.UNMARKED: "미표시",
    TransactionStatus.PENDING: "보류",
    TransactionStatus.CLEARED: "확인 완료",
}
"""Korean name of each transaction status."""

TYPE_LABELS: dict[str, str] = {"I": "수입", "E": "지출", "-": "-"}
"""Korean label for ``Transaction.type_indicator``."""

# ---------------------------------------------------------------------------
# Recurring form
# ---------------------------------------------------------------------------

PERIOD_LABELS: dict[str, str] = {
    "daily": "매일",
    "weekly": "매주",
    "biweekly": "격주",
    "monthly": "매월",
    "bimonthly": "격월",
    "quarterly": "분기마다",
    "yearly": "매년",
}
"""Korean label for each built-in hledger period expression."""

RECURRING_PERIOD_OPTIONS: list[tuple[str, str]] = [
    (PERIOD_LABELS.get(period, period), period) for period in SUPPORTED_PERIODS
] + [("직접 입력", "custom")]
"""Selectable period expressions in the recurring rule form."""

# ---------------------------------------------------------------------------
# Reports pane / budget overview
# ---------------------------------------------------------------------------

REPORT_TYPES: list[tuple[str, str]] = [
    ("손익계산서", "is"),
    ("재무상태표", "bs"),
    ("현금흐름표", "cf"),
]
"""Built-in report types offered by the reports pane."""

REPORT_LABELS: dict[str, str] = {value: label for label, value in REPORT_TYPES}
"""Human-readable label for each built-in report type code."""

REPORT_PERIOD_RANGES: list[tuple[str, int]] = [
    ("3개월", 3),
    ("6개월", 6),
    ("12개월", 12),
    ("올해 누적", 0),
]
"""Selectable period ranges (label, months) for reports and budget overview."""

REPORT_PERIOD_LABELS: dict[int, str] = {months: label for label, months in REPORT_PERIOD_RANGES}
"""Human-readable label for each report period length in months."""

BUDGET_OVERVIEW_PERIOD_OPTIONS: list[tuple[str, int]] = REPORT_PERIOD_RANGES[:3]
"""Selectable period ranges in the budget overview (no year-to-date option)."""

# ---------------------------------------------------------------------------
# CSV import wizard
# ---------------------------------------------------------------------------

SEPARATOR_OPTIONS: list[tuple[str, str]] = [
    ("쉼표 (,)", ","),
    ("세미콜론 (;)", ";"),
    ("탭", "\t"),
    ("세로줄 (|)", "|"),
]
"""Selectable CSV separator options in the import wizard."""

HEADER_OPTIONS: list[tuple[str, str]] = [
    ("예", "yes"),
    ("아니요", "no"),
]
"""Selectable header-row options in the import wizard."""

FIELD_OPTIONS: list[tuple[str, str]] = [
    ("(건너뛰기)", ""),
    ("날짜 (date)", "date"),
    ("보조 날짜 (date2)", "date2"),
    ("상태 (status)", "status"),
    ("코드 (code)", "code"),
    ("적요 (description)", "description"),
    ("메모 (comment)", "comment"),
    ("금액 (amount)", "amount"),
    ("입금액 (amount-in)", "amount-in"),
    ("출금액 (amount-out)", "amount-out"),
    ("통화 (currency)", "currency"),
    ("계정 1 (account1)", "account1"),
    ("계정 2 (account2)", "account2"),
]
"""Selectable CSV column field mappings in the import wizard."""

# ---------------------------------------------------------------------------
# Custom report form
# ---------------------------------------------------------------------------

CUSTOM_REPORT_EXAMPLES: list[tuple[str, str]] = [
    ("balance --tree", "전체 잔액 트리"),
    ("balance type:X --tree", "지출 트리"),
    ("balance type:X --tree -M", "월별 지출 트리"),
    ("balance type:R --tree", "수입 트리"),
    ("balance type:A --tree", "자산 트리"),
    ("register type:X -M", "월별 지출 원장"),
    ("register type:R -M", "월별 수입 원장"),
    ("incomestatement -M", "월별 손익계산서"),
    ("balancesheet", "재무상태표"),
]
"""Example hledger commands offered by the custom report form."""

# ---------------------------------------------------------------------------
# Help screen
# ---------------------------------------------------------------------------

KEY_LABELS: dict[str, str] = {
    "slash": "/",
    "question_mark": "?",
    "exclamation_mark": "!",
    "enter": "Enter",
    "escape": "Esc",
    "space": "Space",
    "shift+left": "Shift+←",
    "shift+right": "Shift+→",
    "ctrl+s": "Ctrl+S",
    "ctrl+c": "Ctrl+C",
    "ctrl+v": "Ctrl+V",
    "left": "←",
    "right": "→",
    "up": "↑",
    "down": "↓",
    "home": "Home",
    "end": "End",
    "tab": "Tab",
    "backspace": "Backspace",
}
"""Human-readable labels for Textual binding key names."""
