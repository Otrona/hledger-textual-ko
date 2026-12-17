"""Tests for humanize_error (issue #158)."""

from __future__ import annotations

from hledger_textual.csv_import import CsvImportError
from hledger_textual.error_messages import humanize_error
from hledger_textual.hledger import HledgerError
from hledger_textual.journal import JournalError


class TestHledgerErrors:
    """Mapping of hledger failures to actionable messages."""

    def test_missing_binary(self):
        """A missing hledger binary points at the install page."""
        title, body = humanize_error(
            HledgerError("hledger를 찾을 수 없습니다. 설치 안내: https://hledger.org")
        )
        assert title == "hledger를 찾을 수 없습니다"
        assert "hledger.org/install" in body

    def test_missing_journal(self):
        """A missing data file names the path."""
        title, body = humanize_error(
            HledgerError(
                'hledger 명령 실행 실패: hledger: Error: data file '
                '"/nonexistent/x.journal" was not found.'
            )
        )
        assert title == "분개장 파일을 찾을 수 없습니다"
        assert "/nonexistent/x.journal" in body

    def test_syntax_error_names_the_line(self):
        """A parse error extracts the line number and the explanation."""
        title, body = humanize_error(
            HledgerError(
                "hledger 명령 실행 실패: hledger: Error: /tmp/b.journal:2:23:\n"
                "  |\n"
                "2 |     expenses:food  abc\n"
                "  |                       ^\n"
                "unexpected newline"
            )
        )
        assert title == "분개장 문법 오류"
        assert "2번째 줄" in body
        assert "unexpected newline" in body

    def test_permission_denied(self):
        """Permission problems are surfaced as such."""
        title, body = humanize_error(
            HledgerError("hledger 명령 실행 실패: permission denied: /tmp/x.journal")
        )
        assert title == "접근 권한이 없습니다"
        assert "/tmp/x.journal" in body

    def test_unknown_hledger_error_keeps_the_message(self):
        """An unmapped hledger failure keeps its detail and invites a report."""
        title, body = humanize_error(
            HledgerError("hledger 명령 실행 실패: something odd happened")
        )
        assert title == "hledger 오류"
        assert "something odd happened" in body
        assert "오류 내용을 알려" in body


class TestOtherErrors:
    """Mapping of filesystem and application errors."""

    def test_file_not_found(self):
        """A Python FileNotFoundError names the path."""
        title, body = humanize_error(FileNotFoundError(2, "No such file", "/tmp/a.csv"))
        assert title == "파일을 찾을 수 없습니다"
        assert "/tmp/a.csv" in body

    def test_permission_error(self):
        """A Python PermissionError explains the fix."""
        title, body = humanize_error(PermissionError(13, "Denied", "/tmp/a.journal"))
        assert title == "접근 권한이 없습니다"
        assert "/tmp/a.journal" in body

    def test_journal_error(self):
        """Journal write failures are explained."""
        title, body = humanize_error(JournalError("Transaction was not found"))
        assert title == "분개장을 업데이트하지 못했습니다"
        assert "Transaction was not found" in body
        assert "쓰기 권한" in body

    def test_csv_import_error(self):
        """CSV import failures keep their specific message."""
        title, body = humanize_error(CsvImportError("Missing amount column"))
        assert title == "CSV 가져오기 실패"
        assert body == "Missing amount column"

    def test_unexpected_error(self):
        """Unknown errors fall back to the message plus a report hint."""
        title, body = humanize_error(RuntimeError("boom"))
        assert title == "예기치 않은 오류"
        assert "boom" in body
        assert "오류 내용을 알려" in body


class TestLastLineTruncation:
    """_last_line truncation and blank-input paths (85% push)."""

    def test_long_last_line_is_truncated(self):
        """A last line over the limit ends with an ellipsis."""
        from hledger_textual.error_messages import _last_line

        long_line = "x" * 400
        result = _last_line(f"header\n{long_line}")
        assert result.endswith("…")
        assert len(result) == 300

    def test_blank_lines_are_skipped(self):
        """Trailing blank lines do not become the message."""
        from hledger_textual.error_messages import _last_line

        assert _last_line("oops\n   \n\n") == "oops"

    def test_all_blank_returns_unknown_error(self):
        """Whitespace-only input falls back to 'Unknown error'."""
        from hledger_textual.error_messages import _last_line

        assert _last_line("   \n  ") == "알 수 없는 오류"
