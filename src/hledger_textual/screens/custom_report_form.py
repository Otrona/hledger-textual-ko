"""Custom report form modal for creating and editing custom hledger reports."""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Input, Label, OptionList, Static
from textual.widgets.option_list import Option

from hledger_textual.models import CustomReport
from hledger_textual.screens._dirty_guard import DirtyGuardMixin
from hledger_textual.screens.form_base import FormScreenBase
from hledger_textual.widgets.form_field import FormField

from hledger_textual.widgets.constants import CUSTOM_REPORT_EXAMPLES


class CustomReportFormScreen(DirtyGuardMixin, FormScreenBase[CustomReport | None]):
    """Centered modal form for creating or editing a custom report."""

    SAVE_BUTTON_ID = "btn-custom-report-save"
    CANCEL_BUTTON_ID = "btn-custom-report-cancel"

    def __init__(self, report: CustomReport | None = None) -> None:
        """Initialize the form modal.

        Args:
            report: Existing custom report to edit, or None for new.
        """
        super().__init__()
        self.report = report

    @property
    def is_edit(self) -> bool:
        """Whether this form is editing an existing report."""
        return self.report is not None

    def compose(self) -> ComposeResult:
        """Create the modal form layout."""
        title = "사용자 보고서 수정" if self.is_edit else "새 사용자 보고서"

        with Vertical(id="custom-report-form-dialog"):
            yield Static(title, id="custom-report-form-title")

            yield FormField(
                "이름:",
                Input(
                    value=self.report.name if self.is_edit else "",
                    placeholder="예: 월별 지출 트리",
                    id="custom-report-input-name",
                ),
                required=True,
            )
            yield FormField(
                "명령:",
                Input(
                    value=self.report.command if self.is_edit else "",
                    placeholder="예: balance type:X --tree -M",
                    id="custom-report-input-command",
                ),
                required=True,
            )

            yield Label("예시 (클릭하면 명령이 입력됩니다):", id="custom-report-examples-label")
            yield OptionList(
                *[Option(f"{cmd}  [{desc}]", id=cmd) for cmd, desc in CUSTOM_REPORT_EXAMPLES],
                id="custom-report-examples",
            )

            yield Static("* 필수 항목", classes="form-required-footer")

            with Horizontal(id="custom-report-form-buttons"):
                yield Button("취소", variant="default", id="btn-custom-report-cancel")
                yield Button("저장", variant="primary", id="btn-custom-report-save")

    @on(OptionList.OptionSelected, "#custom-report-examples")
    def on_example_selected(self, event: OptionList.OptionSelected) -> None:
        """Fill the Command input when an example is selected."""
        if event.option.id:
            self.query_one("#custom-report-input-command", Input).value = event.option.id

    def on_mount(self) -> None:
        """Snapshot the initial field values for the unsaved-changes guard."""
        self.call_after_refresh(self.capture_initial_state)

    def _save(self) -> None:
        """Validate and save the custom report."""
        name = self.query_one("#custom-report-input-name", Input).value.strip()
        command = self.query_one("#custom-report-input-command", Input).value.strip()

        if not name:
            self.notify("이름을 입력해 주세요", severity="error", timeout=3)
            return

        if not command:
            self.notify("명령을 입력해 주세요", severity="error", timeout=3)
            return

        self.dismiss(CustomReport(name=name, command=command))
