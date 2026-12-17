"""Korean-edition support: won amounts, Korean accounts, CSV encodings, text width.

Everything the Korean edition needs beyond translated labels lives here, so
merging a newer upstream release stays manageable.
"""

from __future__ import annotations

import re
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

from rich.cells import cell_len

from hledger_textual.models import AmountStyle

DATA_DIR = Path(__file__).parent / "data"

# ---------------------------------------------------------------------------
# Won amounts
# ---------------------------------------------------------------------------

DEFAULT_COMMODITY = "₩"
"""Commodity used when neither config nor journal declares one."""

WON_COMMODITIES: frozenset[str] = frozenset({"₩", "￦", "원", "KRW"})
"""Commodities that have no minor unit, so they are shown without decimals."""

_SUFFIX_WON = frozenset({"원"})


def is_won(commodity: str) -> bool:
    """Return True for any spelling of the Korean won."""
    return commodity in WON_COMMODITIES


def min_decimals(commodity: str) -> int:
    """Return the number of decimals always shown for a commodity."""
    return 0 if is_won(commodity) else 2


def plain_number(quantity: Decimal, commodity: str) -> str:
    """Format a quantity for an input field: ``12000`` for won, ``12.50`` otherwise."""
    if is_won(commodity) and quantity != quantity.to_integral_value():
        return format(quantity.normalize(), "f")
    return f"{quantity:.{min_decimals(commodity)}f}"


def won_parse_style(commodity: str) -> AmountStyle | None:
    """Return the style assumed for a won amount typed without a declared style."""
    if not is_won(commodity):
        return None
    return AmountStyle(
        commodity_side="R" if commodity in _SUFFIX_WON else "L",
        commodity_spaced=len(commodity) > 1,
        decimal_mark=".",
        digit_group_separator=",",
        digit_group_sizes=[3],
        precision=0,
    )


def simple_style(commodity: str, quantity: Decimal) -> AmountStyle:
    """Build the style used when writing budget and recurring rule amounts.

    The amount must stay one whitespace-free token without digit groups,
    because those files are read back with a single-token amount pattern.
    """
    exponent = quantity.as_tuple().exponent
    places = abs(exponent) if isinstance(exponent, int) and exponent < 0 else 0
    if is_won(commodity) and quantity == quantity.to_integral_value():
        places = 0
    return AmountStyle(
        commodity_side="R" if commodity in _SUFFIX_WON else "L",
        commodity_spaced=False,
        precision=max(places, min_decimals(commodity)),
    )


# ---------------------------------------------------------------------------
# Korean accounts
# ---------------------------------------------------------------------------

KOREAN_ROOTS = ("자산", "부채", "자본", "수입", "수익", "비용", "지출")

EXPENSE_QUERIES = ("Expenses", "^(비용|지출)(:|$)")
"""Query terms (OR-ed by hledger) selecting budgeted expense accounts."""

INVESTMENT_ACCOUNTS = ("assets:investments", "자산:투자")
"""Account queries (OR-ed by hledger) selecting the investment accounts."""

UNKNOWN_ACCOUNTS = {
    "expenses:unknown": "비용:미분류",
    "income:unknown": "수입:미분류",
}
"""hledger's built-in CSV fallback accounts and their Korean names."""

_ACCOUNT_TYPES_FILE = DATA_DIR / "korean_account_types.journal"

_TYPED_COMMANDS = frozenset({
    "balance", "bal", "b", "balancesheet", "bs", "balancesheetequity", "bse",
    "cashflow", "cf", "incomestatement", "is", "register", "reg", "r",
    "aregister", "areg", "print", "activity", "roi",
})

_KOREAN_ACCOUNT_RE = re.compile(
    rf"^(?:[ \t]+[(\[]?|account[ \t]+)(?:{'|'.join(KOREAN_ROOTS)})(?::|[ \t]*$|[ \t]{{2,}})",
    re.MULTILINE,
)


def is_korean_account(account: str) -> bool:
    """Return True when the account sits under a Korean top-level account."""
    return account.split(":", 1)[0] in KOREAN_ROOTS


def account_type_args(command: str, file: str | Path | None) -> list[str]:
    """Return the ``-f`` arguments that teach hledger the Korean account types.

    hledger only infers account types (used by ``is``/``bs``/``cf`` and
    ``type:`` queries) from English names.  When a journal uses Korean
    top-level accounts, a bundled file of ``account`` declarations is read
    *before* it, so declarations in the journal itself still win.  The
    journal on disk is never changed.
    """
    if file is None or command not in _TYPED_COMMANDS:
        return []
    if not _scan_journal(file)[0]:
        return []
    return ["-f", str(_ACCOUNT_TYPES_FILE)]


# ---------------------------------------------------------------------------
# Ambiguous won amounts
# ---------------------------------------------------------------------------

_GROUPED_WON_RE = re.compile(
    r"^[ \t]+[^;\n]*?(?:"
    r"(?P<left>[₩￦]|KRW)[ ]?-?\d{1,3},\d{3}(?![\d,.])"
    r"|(?<![\d,.])\d{1,3},\d{3}[ ]?(?P<right>원|KRW)"
    r")",
    re.MULTILINE,
)


def undeclared_won(file: str | Path) -> str | None:
    """Return the won symbol whose grouped amounts hledger would misread.

    Without a ``commodity`` directive hledger reads ``₩4,500`` as 4.5 won,
    because a single comma is taken as a decimal mark.

    Returns:
        The affected symbol, or None when the journal is fine.
    """
    return _scan_journal(file)[1]


def _scan_journal(file: str | Path) -> tuple[bool, str | None]:
    """Scan a journal and its includes, cached until one of them changes."""
    from hledger_textual.cache import journal_signature

    return _scan_signature(journal_signature(file))


@lru_cache(maxsize=32)
def _scan_signature(signature: tuple[tuple[str, int, int], ...]) -> tuple[bool, str | None]:
    """Return ``(uses Korean accounts, undeclared won symbol)`` for some files."""
    from hledger_textual.config import _parse_commodity_directive

    korean = False
    grouped: list[str] = []
    declared: set[str] = set()
    for path, _mtime, _size in signature:
        try:
            text = Path(path).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            continue
        korean = korean or _KOREAN_ACCOUNT_RE.search(text) is not None
        for line in text.splitlines():
            if line.startswith("commodity"):
                symbol = _parse_commodity_directive(line)
                if symbol:
                    declared.add(symbol)
            elif line.startswith("decimal-mark"):
                declared.update(WON_COMMODITIES)
        for match in _GROUPED_WON_RE.finditer(text):
            grouped.append(match.group("left") or match.group("right"))
    return korean, next((symbol for symbol in grouped if symbol not in declared), None)


def won_directive_example(symbol: str) -> str:
    """Return the ``commodity`` directive to add for a won symbol."""
    if symbol in _SUFFIX_WON:
        return f"commodity 1,000.{symbol}"
    if symbol == "KRW":
        return "commodity KRW 1,000."
    return f"commodity {symbol}1,000."


# ---------------------------------------------------------------------------
# CSV encodings
# ---------------------------------------------------------------------------


def csv_encoding(csv_path: Path) -> str:
    """Detect whether a CSV is UTF-8 or the CP949/EUC-KR Korean banks export."""
    raw = Path(csv_path).read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return "utf-16"
    for encoding in ("utf-8-sig", "cp949"):
        try:
            raw.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue
    return "utf-8"


@contextmanager
def utf8_csv(csv_path: Path) -> Iterator[Path]:
    """Yield a path hledger can read, converting to UTF-8 in a temp file if needed."""
    csv_path = Path(csv_path)
    try:
        encoding = csv_encoding(csv_path)
        raw = csv_path.read_bytes()
    except OSError:
        yield csv_path
        return
    if encoding == "utf-8" or (encoding == "utf-8-sig" and not raw.startswith(b"\xef\xbb\xbf")):
        yield csv_path
        return
    with tempfile.TemporaryDirectory(prefix="hledger-textual-") as tmp:
        converted = Path(tmp) / csv_path.name
        converted.write_bytes(raw.decode(encoding).encode("utf-8"))
        yield converted


# ---------------------------------------------------------------------------
# Folders
# ---------------------------------------------------------------------------

_KOREAN_DIRS = {"Downloads": "다운로드", "Documents": "문서"}


def user_dir(name: str) -> Path:
    """Return a standard home folder, using its Korean name when only that exists."""
    english = Path.home() / name
    korean = Path.home() / _KOREAN_DIRS[name]
    return korean if korean.is_dir() and not english.is_dir() else english


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

_REPORT_LABELS = {
    "revenues": "수입",
    "expenses": "지출",
    "assets": "자산",
    "liabilities": "부채",
    "equity": "자본",
    "cash flows": "현금 흐름",
    "total:": "합계:",
    "net:": "순액:",
}

_MONTHS = {
    name: f"{number}월"
    for number, name in enumerate(
        ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
        start=1,
    )
}


def report_label(label: str) -> str:
    """Translate a section or total label that hledger prints in English."""
    return _REPORT_LABELS.get(label.lower(), label)


def period_header(header: str) -> str:
    """Translate a report column header (``Jan`` -> ``1월``, ``2026-03`` -> ``2026년 3월``)."""
    if header in _MONTHS:
        return _MONTHS[header]
    match = re.fullmatch(r"(\d{4})-(\d{2})", header)
    if match:
        return f"{match.group(1)}년 {int(match.group(2))}월"
    return header


def pad(text: str, width: int) -> str:
    """Left-align text in terminal cells (a Hangul syllable takes two)."""
    return text + " " * max(width - cell_len(text), 0)
