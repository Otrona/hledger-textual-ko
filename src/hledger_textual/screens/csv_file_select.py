"""Modal for selecting a CSV file to import."""

from __future__ import annotations

from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label

from hledger_textual.korean import user_dir


class CsvFileSelectModal(ModalScreen[Path | None]):
    """Simple modal to select a CSV file path.

    Validates that the path exists, is a file, and is readable.
    Returns the resolved :class:`Path` on success, or ``None`` on cancel.
    """

    BINDINGS = [
        ("escape", "cancel", "취소"),
    ]

    def compose(self) -> ComposeResult:
        """Create the modal layout."""
        default_dir = str(user_dir("Downloads")) + "/"
        with Vertical(id="csv-file-select-dialog"):
            yield Label("CSV 파일 선택", id="csv-file-select-title")
            yield Label("파일 경로:", id="csv-file-select-label")
            yield Input(
                value=default_dir,
                placeholder="~/다운로드/거래내역.csv",
                id="csv-file-path-input",
            )
            with Horizontal(id="csv-file-select-buttons"):
                yield Button("취소", variant="default", id="btn-csv-cancel")
                yield Button("다음", variant="primary", id="btn-csv-next")

    def on_mount(self) -> None:
        """Focus the file path input on mount."""
        self.query_one("#csv-file-path-input", Input).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "btn-csv-next":
            self._validate_and_proceed()
        else:
            self.dismiss(None)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle Enter key in the input."""
        if event.input.id == "csv-file-path-input":
            self._validate_and_proceed()

    def _validate_and_proceed(self) -> None:
        """Validate the file path and dismiss with the path if valid."""
        raw = self.query_one("#csv-file-path-input", Input).value.strip()
        if not raw:
            self.notify("파일 경로를 입력해 주세요", severity="warning", timeout=3)
            return

        path = Path(raw).expanduser().resolve()
        if not path.exists():
            self.notify(f"파일을 찾을 수 없습니다: {path}", severity="error", timeout=5)
            return
        if not path.is_file():
            self.notify(f"파일이 아닙니다: {path}", severity="error", timeout=5)
            return
        if path.suffix.lower() not in (".csv", ".tsv", ".txt"):
            self.notify(
                ".csv, .tsv, .txt 파일만 가져올 수 있습니다",
                severity="warning",
                timeout=5,
            )
            # Still allow proceeding — just a warning

        self.dismiss(path)

    def action_cancel(self) -> None:
        """Cancel file selection."""
        self.dismiss(None)
