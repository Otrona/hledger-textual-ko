"""Human-friendly messages for hledger and filesystem failures (issue #158)."""

from __future__ import annotations

import re

from hledger_textual.csv_import import CsvImportError
from hledger_textual.hledger import HledgerError
from hledger_textual.journal import JournalError

_LINE_RE = re.compile(r"(?:line\s+(\d+)|:(\d+)(?:-\d+)?:\d*:?)", re.IGNORECASE)
_PATH_RE = re.compile(r"[\w./~-]+\.journal\b")


def humanize_error(exc: Exception) -> tuple[str, str]:
    """Map an exception to a short title and an actionable message.

    The pairs are meant for a toast: the title says what failed, the body says
    what the user can do about it.  Unknown errors keep the original message
    and add an invitation to report the problem.

    Args:
        exc: The exception raised by a loader, a writer or hledger itself.

    Returns:
        A ``(title, body)`` tuple.
    """
    message = str(exc).strip()

    if isinstance(exc, HledgerError):
        return _humanize_hledger_error(message)

    if isinstance(exc, JournalError):
        return (
            "분개장을 업데이트하지 못했습니다",
            f"{message}. 파일에 쓰기 권한이 있는지, 다른 프로그램에서 열려 있지 않은지 확인해 주세요.",
        )

    if isinstance(exc, CsvImportError):
        return ("CSV 가져오기 실패", message)

    if isinstance(exc, FileNotFoundError):
        path = getattr(exc, "filename", None)
        return (
            "파일을 찾을 수 없습니다",
            f"{path} 파일이 없습니다. 경로를 확인한 뒤 다시 시도해 주세요."
            if path
            else "파일이 없습니다. 경로를 확인한 뒤 다시 시도해 주세요.",
        )

    if isinstance(exc, PermissionError):
        path = getattr(exc, "filename", None)
        return (
            "접근 권한이 없습니다",
            f"{path}에 접근할 수 없습니다. 파일 권한을 확인해 주세요."
            if path
            else "파일에 접근할 수 없습니다. 파일 권한을 확인해 주세요.",
        )

    return (
        "예기치 않은 오류",
        f"{message or exc.__class__.__name__}. "
        "문제가 계속되면 오류 내용을 알려 주세요.",
    )


def _humanize_hledger_error(message: str) -> tuple[str, str]:
    """Split an hledger failure into a title and an actionable body."""
    lowered = message.lower()

    if "hledger를 찾을 수 없습니다" in lowered:
        return (
            "hledger를 찾을 수 없습니다",
            "https://hledger.org/install.html 을 참고해 hledger를 설치하고 "
            "PATH에 등록되어 있는지 확인해 주세요.",
        )

    detail = message
    prefix = "hledger 명령 실행 실패:"
    if lowered.startswith(prefix):
        detail = message[len(prefix):].strip()

    if "permission denied" in detail.lower():
        return (
            "접근 권한이 없습니다",
            f"hledger가 분개장을 읽거나 쓸 수 없습니다: {detail}",
        )

    lowered_detail = detail.lower()
    if (
        "no such file" in lowered_detail
        or "does not exist" in lowered_detail
        or "was not found" in lowered_detail
    ):
        match = _PATH_RE.search(detail)
        path = match.group(0) if match else "분개장"
        return (
            "분개장 파일을 찾을 수 없습니다",
            f"{path} 파일이 없습니다. 실행 명령이나 설정의 파일 경로를 확인해 주세요.",
        )

    line = _LINE_RE.search(detail)
    if line:
        line_number = line.group(1) or line.group(2)
        return (
            "분개장 문법 오류",
            f"hledger가 {line_number}번째 줄을 해석하지 못했습니다: {_last_line(detail)}",
        )

    return (
        "hledger 오류",
        f"{_last_line(detail)}. 문제가 계속되면 오류 내용을 알려 주세요.",
    )


def _last_line(text: str, limit: int = 300) -> str:
    """Return the last non-empty line of *text*, truncated for a toast.

    hledger prints the offending source lines first and the human-readable
    explanation last, so the last line is the useful one.
    """
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line:
            return line if len(line) <= limit else line[: limit - 1] + "\u2026"
    return text.strip() or "알 수 없는 오류"

