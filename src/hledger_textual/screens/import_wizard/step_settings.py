"""Step 2 of the import wizard: basic rules settings."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Input, Label, Static

from hledger_textual.config import load_default_commodity
from hledger_textual.screens.import_wizard.state import WizardState
from hledger_textual.widgets.autocomplete_input import AutocompleteInput


class SettingsStep(Vertical):
    """Settings step: rules name, bank account, currency, date format."""

    def __init__(self, state: WizardState) -> None:
        """Initialize the step.

        Args:
            state: The shared wizard state.
        """
        super().__init__(id="wizard-step-2", classes="wizard-step")
        self._state = state

    def compose(self) -> ComposeResult:
        """Create the settings layout."""
        yield Static("설정", classes="wizard-step-title")
        with Horizontal(classes="form-field form-field--required"):
            yield Label("규칙 이름:*")
            yield Input(
                placeholder="예: 국민은행 입출금",
                id="wizard-rules-name",
            )
        with Horizontal(classes="form-field form-field--required"):
            yield Label("계좌 계정:*")
            yield AutocompleteInput(
                placeholder="예: 자산:예금:국민은행",
                id="wizard-account1",
            )
        with Horizontal(classes="form-field form-field--required"):
            yield Label("통화:*")
            yield Input(
                value=load_default_commodity(),
                id="wizard-currency",
            )
        with Horizontal(classes="form-field form-field--required"):
            yield Label("날짜 형식:*")
            yield Input(
                id="wizard-date-format",
            )
