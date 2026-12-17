"""Preview modal for CSV import transactions before writing to journal."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, DataTable, Label, Static

from hledger_textual.models import Transaction


class ImportPreviewScreen(ModalScreen[list[Transaction] | None | str]):
    """Preview transactions parsed from CSV before importing.

    Follows the same pattern as :class:`RecurringGenerateScreen`.
    Returns the list of confirmed transactions, or ``None`` on cancel.
    """

    BINDINGS = [
        ("escape", "cancel", "취소"),
    ]

    def __init__(
        self,
        transactions: list[Transaction],
        duplicates_count: int = 0,
    ) -> None:
        """Initialize the preview screen.

        Args:
            transactions: New (non-duplicate) transactions to import.
            duplicates_count: Number of duplicates that were excluded.
        """
        super().__init__()
        self.transactions = transactions
        self.duplicates_count = duplicates_count

    def compose(self) -> ComposeResult:
        """Create the preview layout."""
        count = len(self.transactions)
        summary = f"가져올 거래 {count}건"
        if self.duplicates_count > 0:
            summary += (
                f" (중복 {self.duplicates_count}건 제외)"
            )

        with Vertical(id="import-preview-dialog"):
            yield Label("가져오기 미리보기", id="import-preview-title")
            yield Static(summary, id="import-preview-summary")
            yield DataTable(id="import-preview-table")
            with Horizontal(id="import-preview-buttons"):
                yield Button(
                    "취소", variant="default", id="btn-import-cancel"
                )
                yield Button(
                    "\u2190 뒤로", variant="default", id="btn-import-back"
                )
                yield Button(
                    "모두 가져오기", variant="success", id="btn-import-confirm"
                )

    def on_mount(self) -> None:
        """Populate the preview table."""
        table = self.query_one("#import-preview-table", DataTable)
        table.cursor_type = "row"
        table.add_column("날짜", width=12)
        table.add_column("적요", width=30)
        table.add_column("계정", width=28)
        table.add_column("금액", width=16)

        for txn in self.transactions:
            # account1 (bank) is the first posting and carries the explicit amount.
            # account2 (expense/income category) is the second posting and is
            # auto-balanced by hledger, so it has no explicit amount.
            amount_str = ""
            if txn.postings and txn.postings[0].amounts:
                amount_str = txn.postings[0].amounts[0].format()

            category = txn.postings[1].account if len(txn.postings) > 1 else (
                txn.postings[0].account if txn.postings else ""
            )

            table.add_row(txn.date, txn.description, category, amount_str)

        if not self.transactions:
            self.query_one("#btn-import-confirm", Button).disabled = True

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "btn-import-confirm":
            self.dismiss(self.transactions)
        elif event.button.id == "btn-import-back":
            self.dismiss("back")
        else:
            self.dismiss(None)

    def action_cancel(self) -> None:
        """Cancel import."""
        self.dismiss(None)
