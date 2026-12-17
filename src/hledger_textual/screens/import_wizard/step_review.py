"""Step 4 of the import wizard: review and save the generated rules."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static, TextArea

from hledger_textual.screens.import_wizard.state import WizardState


class ReviewStep(Vertical):
    """Review step: the generated rules file in an editable text area."""

    def __init__(self, state: WizardState) -> None:
        """Initialize the step.

        Args:
            state: The shared wizard state.
        """
        super().__init__(id="wizard-step-4", classes="wizard-step")
        self._state = state

    def compose(self) -> ComposeResult:
        """Create the review layout."""
        yield Static("확인 및 저장", classes="wizard-step-title")
        yield Static(
            "만들어진 규칙을 아래에서 고칠 수 있습니다. "
            "이 칸을 벗어나면 규칙을 검사합니다.",
            id="wizard-raw-hint",
        )
        yield TextArea(id="wizard-raw-editor")
        yield Static("", id="wizard-raw-errors", classes="wizard-error")

    def set_errors(self, message: str) -> None:
        """Show inline validation errors below the editor.

        Args:
            message: The error text to display (empty hides the line).
        """
        self.query_one("#wizard-raw-errors", Static).update(message)

    def clear_errors(self) -> None:
        """Hide the inline validation errors."""
        try:
            self.query_one("#wizard-raw-errors", Static).update("")
        except Exception:
            pass
