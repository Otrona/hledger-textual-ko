"""Budget rule form modal for creating and editing budget rules."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path

from textual import events
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Input, Static

from hledger_textual.amountutil import _normalize_number_string, describe_amount_error
from hledger_textual.config import load_default_commodity
from hledger_textual.korean import min_decimals, plain_number, simple_style
from hledger_textual.models import Amount, BudgetRule
from hledger_textual.screens._form_account_suggestions import FormAccountSuggestionsMixin
from hledger_textual.screens._dirty_guard import DirtyGuardMixin
from hledger_textual.screens.form_base import FormScreenBase
from hledger_textual.widgets.amount_input import NumericAmountInput
from hledger_textual.widgets.form_field import FormField
from hledger_textual.widgets.autocomplete_input import AutocompleteInput


class BudgetFormScreen(
    FormAccountSuggestionsMixin, DirtyGuardMixin, FormScreenBase[BudgetRule | None]
):
    """Centered modal form for creating or editing a budget rule."""

    SAVE_BUTTON_ID = "btn-budget-save"
    CANCEL_BUTTON_ID = "btn-budget-cancel"

    def __init__(
        self,
        journal_file: Path,
        rule: BudgetRule | None = None,
    ) -> None:
        """Initialize the form modal.

        Args:
            journal_file: Path to the journal file.
            rule: Existing budget rule to edit, or None for new.
        """
        super().__init__()
        self.journal_file = journal_file
        self.rule = rule
        # Cached list of known accounts from the journal. Populated in
        # on_mount so we can re-use it for both autocomplete and blur-time
        # validation without re-shelling out to hledger.
        self._known_accounts: list[str] = []

    @property
    def is_edit(self) -> bool:
        """Whether this form is editing an existing rule."""
        return self.rule is not None

    def compose(self) -> ComposeResult:
        """Create the modal form layout."""
        title = "예산 수정" if self.is_edit else "새 예산"

        with Vertical(id="budget-form-dialog"):
            yield Static(title, id="budget-form-title")

            default_commodity = load_default_commodity()
            with Vertical(classes="form-field-group"):
                yield FormField(
                    "계정:",
                    AutocompleteInput(
                        value=self.rule.account if self.is_edit else "",
                        placeholder="예: 비용:식비",
                        id="budget-input-account",
                    ),
                    required=True,
                )
                yield Static("", id="budget-account-warning", classes="field-warning hidden")

            yield FormField(
                "금액:",
                NumericAmountInput(
                    value=plain_number(self.rule.amount.quantity, self.rule.amount.commodity)
                    if self.is_edit
                    else "",
                    decimals=min_decimals(
                        self.rule.amount.commodity if self.is_edit else default_commodity
                    ),
                    id="budget-input-amount",
                ),
                required=True,
            )
            yield FormField(
                "통화:",
                Input(
                    value=self.rule.amount.commodity if self.is_edit else default_commodity,
                    placeholder=default_commodity,
                    id="budget-input-commodity",
                ),
                required=True,
            )
            yield FormField(
                "분류:",
                Input(
                    value=self.rule.category if self.is_edit else "",
                    placeholder="예: 고정비, 변동비 (선택)",
                    id="budget-input-category",
                ),
                optional=True,
            )

            yield Static("* 필수 항목", classes="form-required-footer")

            with Horizontal(id="budget-form-buttons"):
                yield Button("취소", variant="default", id="btn-budget-cancel")
                yield Button("저장", variant="primary", id="btn-budget-save")

    def on_mount(self) -> None:
        """Load accounts for autocomplete."""
        self._configure_account_suggestions("budget-input-account")
        self._known_accounts = self.accounts
        self.call_after_refresh(self.capture_initial_state)

    def on_descendant_blur(self, event: events.DescendantBlur) -> None:
        """Warn when the account field is left holding an unknown name.

        hledger creates accounts on first use, so this is intentionally a
        warning rather than an error - users typing into a fresh journal
        haven't done anything wrong. The inline indicator catches typos like
        ``Expenses:Groceres`` before the budget is filed.
        """
        widget = event.widget
        if widget.id != "budget-input-account":
            return
        warning = self.query_one("#budget-account-warning", Static)
        # Skip when the user has nothing typed (the empty-account error is
        # raised by _save) or when we never managed to load any accounts.
        value = widget.value.strip()
        if not value or not self._known_accounts:
            warning.update("")
            warning.add_class("hidden")
            return
        if value not in self._known_accounts:
            warning.update(f"'{value}'은(는) 아직 없는 계정입니다. 처음 쓸 때 만들어집니다.")
            warning.remove_class("hidden")
        else:
            warning.update("")
            warning.add_class("hidden")

    def _save(self) -> None:
        """Validate and save the budget rule."""
        account = self.query_one("#budget-input-account", Input).value.strip()
        amount_str = self.query_one("#budget-input-amount", Input).value.strip()
        commodity = self.query_one("#budget-input-commodity", Input).value.strip()

        if not account:
            self.notify("계정을 입력해 주세요", severity="error", timeout=3)
            return

        if not amount_str:
            self.notify("금액을 입력해 주세요", severity="error", timeout=3)
            return

        try:
            quantity = Decimal(_normalize_number_string(amount_str))
        except InvalidOperation:
            self.notify(
                f"금액 오류: {describe_amount_error(amount_str)}",
                severity="error",
                timeout=4,
            )
            return

        if quantity <= 0:
            self.notify("금액은 0보다 커야 합니다", severity="error", timeout=3)
            return

        if not commodity:
            commodity = load_default_commodity()

        category = self.query_one("#budget-input-category", Input).value.strip()

        style = simple_style(commodity, quantity)

        rule = BudgetRule(
            account=account,
            amount=Amount(commodity=commodity, quantity=quantity, style=style),
            category=category,
        )
        self.dismiss(rule)
