"""Tests for the Korean edition: won amounts, Korean accounts and bank CSVs."""

from __future__ import annotations

import shutil
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from hledger_textual.amount_parser import load_journal_commodity_styles, parse_amount_str
from hledger_textual.budget import parse_budget_rules
from hledger_textual.csv_import import (
    auto_detect_field_mapping,
    detect_date_format,
    detect_header_row,
    execute_import,
    generate_rules_content,
    preview_import,
)
from hledger_textual.export import ExportData, export_pdf
from hledger_textual.formatter import format_transaction
from hledger_textual.hledger import (
    load_budget_report,
    load_multi_period_budget_report,
    load_period_summary,
    load_report,
    load_transactions,
)
from hledger_textual.journal import append_transaction
from hledger_textual.korean import undeclared_won
from hledger_textual.models import Amount, AmountStyle, Posting, Transaction
from hledger_textual.period import parse_period
from hledger_textual.recurring import parse_recurring_rules
from hledger_textual.updates import is_newer
from hledger_textual.widgets.formatting import fmt_amount, fmt_amount_str

pytestmark = pytest.mark.skipif(shutil.which("hledger") is None, reason="hledger not installed")

EXAMPLES = Path(__file__).parent.parent / "examples" / "ko"
TODAY = date(2026, 12, 16)


@pytest.fixture
def journal(tmp_path: Path) -> Path:
    """A journal with Korean accounts and no declarations at all."""
    path = tmp_path / "가계부.journal"
    path.write_text(
        "2026-12-01 점심\n    비용:식비  ₩12000\n    자산:현금\n\n"
        "2026-12-02 월급\n    자산:현금  ₩3000000\n    수입:급여\n",
        encoding="utf-8",
    )
    return path


class TestWon:
    @pytest.mark.parametrize("text", ["12,000", "12000", "₩12,000", "₩12000", "12000.00", "₩ 12,000"])
    def test_typed_amounts(self, text):
        amount = parse_amount_str(text, "₩")
        assert (amount.quantity, amount.commodity, amount.format()) == (12000, "₩", "₩12,000")

    @pytest.mark.parametrize("text", ["12,000원", "12000 원"])
    def test_suffix_won(self, text):
        amount = parse_amount_str(text, "₩")
        assert (amount.quantity, amount.commodity, amount.format()) == (12000, "원", "12,000원")

    def test_korean_stock_name_with_cost(self):
        amount = parse_amount_str("5 삼성전자 @ ₩70,000", "₩")
        assert (amount.commodity, amount.cost.quantity) == ("삼성전자", 350000)

    def test_other_currencies_keep_decimals(self):
        assert parse_amount_str("$50", "₩").format() == "$50.00"

    def test_display(self):
        assert fmt_amount(Decimal(1234567), "₩") == "₩1,234,567"
        assert fmt_amount(Decimal(1234567), "원") == "1,234,567원"
        assert fmt_amount_str("₩-12000") == "₩-12,000"
        assert fmt_amount_str("12000원, $5.00") == "12,000원\n$5.00"
        assert fmt_amount_str("₩-12000", accounting=True) == "[red](₩12,000)[/red]"

    def test_misread_amount_is_not_prettified(self):
        """hledger prints 12004.5 as "₩12004,500"; it must not become 12,004,500."""
        assert fmt_amount_str("₩12004,500") == "₩12004,500"

    @pytest.mark.parametrize(
        ("directive", "side"), [("₩1,000.", "L"), ("1,000.원", "R"), ("1,000. 원", "R")]
    )
    def test_commodity_directive(self, tmp_path, directive, side):
        path = tmp_path / "j.journal"
        path.write_text(f"commodity {directive}\n", encoding="utf-8")
        ((symbol, style),) = load_journal_commodity_styles(path).items()
        assert symbol in "₩원"
        assert (style.precision, style.digit_group_separator, style.commodity_side) == (0, ",", side)


class TestJournalRoundTrip:
    @pytest.mark.parametrize("text", ["12,000", "₩1,234,567", "12,000원"])
    def test_saved_amount_is_read_back_unchanged(self, journal, text):
        """Without a commodity directive a written comma would divide by 1000."""
        amount = parse_amount_str(text, "₩")
        append_transaction(
            journal,
            Transaction(0, "2026-12-03", "커피", [
                Posting("비용:카페", [amount]), Posting("자산:현금", []),
            ]),
        )
        saved = [t for t in load_transactions(journal) if t.description == "커피"][0]
        assert saved.postings[0].amounts[0].quantity == amount.quantity

    def test_commodity_with_digits_is_quoted(self):
        stock = Amount("KODEX 200", Decimal(5), AmountStyle("R", True, precision=0))
        text = format_transaction(Transaction(0, "2026-12-03", "매수", [Posting("자산:투자", [stock])]))
        assert '5 "KODEX 200"' in text

    def test_rule_files(self, tmp_path):
        budget = tmp_path / "budget.journal"
        budget.write_text("~ monthly\n    비용:식비    300000원\n    Assets:Budget\n", encoding="utf-8")
        assert parse_budget_rules(budget)[0].amount.format() == "300000원"
        recurring = tmp_path / "recurring.journal"
        recurring.write_text(
            "~ monthly from 2026-01-01  ; rule-id:월세-1 월세\n    비용:주거    ₩650000\n    자산:현금\n",
            encoding="utf-8",
        )
        assert parse_recurring_rules(recurring)[0].postings[0].amounts[0].format() == "₩650000"


class TestKoreanAccounts:
    def test_summary_without_declarations(self, journal):
        summary = load_period_summary(journal, "2026-12")
        assert (summary.income, summary.expenses) == (3000000, 12000)

    def test_income_statement_and_cash_flow(self, journal):
        accounts = [r.account for r in load_report(journal, "is").rows]
        assert "비용:식비" in accounts and "수입:급여" in accounts
        assert "자산:현금" in [r.account for r in load_report(journal, "cf").rows]

    def test_own_declaration_wins(self, journal):
        with journal.open("a", encoding="utf-8") as f:
            f.write("\naccount 비용  ; type: A\n")
        assert load_period_summary(journal, "2026-12").expenses == 0

    def test_budget(self):
        rows = {r.account: r for r in load_budget_report(EXAMPLES / "demo.journal", "2026-12")}
        assert (rows["비용:식비"].actual, rows["비용:식비"].budget) == (117800, 400000)

    def test_budget_overview_includes_last_month_and_no_budget_column(self):
        periods, rows = load_multi_period_budget_report(EXAMPLES / "demo.journal", "2026-11", "2026-12")
        assert periods == ["2026-11", "2026-12"]
        assert [(r.actual, r.budget) for r in rows["비용:식비"]] == [(87400, 400000), (117800, 400000)]

    def test_type_column(self):
        txns = {t.description: t.type_indicator for t in load_transactions(EXAMPLES / "demo.journal")}
        assert (txns["12월 급여"], txns["카페"], txns["신용카드 대금"]) == ("I", "E", "-")


class TestUndeclaredWon:
    def test_detects_misread_amount(self, journal):
        assert undeclared_won(journal) is None
        with journal.open("a", encoding="utf-8") as f:
            f.write("\n2026-12-05 빵\n    비용:식비  ₩4,500\n    자산:현금\n")
        assert undeclared_won(journal) == "₩"
        journal.write_text("commodity ₩1,000.\n" + journal.read_text(encoding="utf-8"), encoding="utf-8")
        assert undeclared_won(journal) is None


class TestBankCsv:
    CSV = (
        "거래일시,적요,출금액,입금액,잔액\n"
        '2026.12.01 12:30:00,이마트,"12,000",0,"988,000"\n'
        '2026.12.02 09:00:00,급여,0,"3,000,000","3,988,000"\n'
    )

    @pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "cp949"])
    def test_import(self, tmp_path, journal, encoding):
        bank = tmp_path / "거래내역.csv"
        bank.write_bytes(self.CSV.encode(encoding))
        has_header, names = detect_header_row(bank, ",")
        assert has_header
        mapping = auto_detect_field_mapping(names, [["2026.12.01 12:30:00", "이마트", "12,000", "0", "988,000"]])
        assert mapping == ["date", "description", "amount-out", "amount-in", ""]
        rules = tmp_path / "bank.rules"
        rules.write_text(
            generate_rules_content(
                "국민은행", ",", detect_date_format(["2026.12.01 12:30:00"]), 1, mapping,
                "₩", "자산:예금:국민은행", [("이마트", "비용:식비")],
            ),
            encoding="utf-8",
        )
        first, second = preview_import(bank, rules)
        assert (first.date, first.postings[0].amounts[0].quantity) == ("2026-12-01", -12000)
        assert first.postings[1].account == "비용:식비"
        assert second.postings[1].account == "수입:미분류"
        assert execute_import(bank, rules, journal) == 2
        assert execute_import(bank, rules, journal) == 0  # duplicates are skipped
        assert load_period_summary(journal, "2026-12").expenses == 24000


class TestPeriods:
    @pytest.mark.parametrize(
        ("text", "label"),
        [
            ("이번 달", "2026년 12월"), ("지난달", "2026년 11월"), ("3월", "2026년 3월"),
            ("올해", "2026년"), ("작년", "2025년"), ("전체", "전체 기간"),
            ("2026년", "2026년"), ("2026년 3월", "2026년 3월"),
            ("2026년 1월 ~ 2026년 6월", "2026년 1월 → 2026년 6월"),
            ("2026년 3월 5일", "2026-03-05"),
        ],
    )
    def test_korean_input(self, text, label):
        assert parse_period(text, TODAY).label == label

    @pytest.mark.parametrize("text", ["13월", "아무말", "2026년 13월"])
    def test_invalid(self, text):
        assert parse_period(text, TODAY) is None


def test_pdf_export_with_hangul(tmp_path):
    path = tmp_path / "보고서.pdf"
    export_pdf(ExportData("거래내역", ["계정", "금액"], [["비용:식비", "₩12,000"]], "t"), path)
    assert path.read_bytes().startswith(b"%PDF")


def test_korean_edition_version_compares_with_upstream():
    assert is_newer("1.2.0", "1.1.0+ko1")
    assert not is_newer("1.1.0", "1.1.0+ko1")


@pytest.mark.asyncio
async def test_add_transaction_through_the_form(tmp_path):
    """Type a Korean transaction into the real form and read it back with hledger."""
    from textual.widgets import Input

    from hledger_textual.app import HledgerTuiApp

    path = tmp_path / "가계부.journal"
    shutil.copy(EXAMPLES / "starter.journal", path)
    app = HledgerTuiApp(path)
    async with app.run_test(size=(120, 60)) as pilot:
        await pilot.pause(1)
        await pilot.press("3")
        await pilot.pause(0.5)
        await pilot.press("a")
        await pilot.pause(0.5)
        form = app.screen
        form.query_one("#input-description", Input).value = "편의점 도시락"
        form.query_one("#account-0", Input).value = "비용:식비"
        form.query_one("#amount-0", Input).value = "5,500"
        form.query_one("#account-1", Input).value = "자산:현금"
        form.query_one("#btn-save").press()
        for _ in range(60):
            await pilot.pause(0.1)
            if "편의점" in path.read_text(encoding="utf-8"):
                break
    (txn,) = load_transactions(path)
    assert (txn.description, txn.postings[0].amounts[0].quantity) == ("편의점 도시락", 5500)
