"""Entry point for hledger-textual."""

import sys

from hledger_textual.app import HledgerTuiApp
from hledger_textual.config import (
    load_default_period,
    load_read_only,
    parse_args,
    resolve_journal_file,
)
from hledger_textual.textual_compat import (
    MIN_TEXTUAL_VERSION,
    is_supported_textual,
)


def _check_textual_version() -> None:
    """Abort with an actionable message when Textual is unsupported.

    An outdated Textual produces confusing crashes deep inside widget code
    (for example ``AttributeError: type object 'Select' has no attribute
    'NULL'``), so the version declared in ``pyproject.toml`` is enforced here.

    Raises:
        SystemExit: If the installed Textual version is outside the supported
            range.
    """
    import textual

    version = getattr(textual, "__version__", "")
    if is_supported_textual(version):
        return

    required = ".".join(str(part) for part in MIN_TEXTUAL_VERSION)
    print(
        f"hledger-textual을 실행하려면 Textual {required} 이상 9 미만이 필요합니다 "
        f"(현재: {version or '알 수 없음'}).\n"
        "한국어판 폴더에서 `uv tool install --force .` 또는 "
        "`pipx install --force .`로 다시 설치해 주세요. "
        "개발 환경이라면 `uv sync`를 실행하세요.",
        file=sys.stderr,
    )
    raise SystemExit(1)


def _resolve_initial_period(args, journal_file):
    """Resolve the startup period from CLI flags and config (issue #268).

    Precedence: CLI ``-p``/``-b``/``-e`` > ``default_period`` config key >
    journal-span heuristic (the landing logic in the app).

    The resolved period is validated with hledger itself (``hledger print
    -p``), so a mistyped expression aborts with a clear message and a
    non-zero status instead of opening an empty UI.

    Args:
        args: The parsed CLI arguments.
        journal_file: Path to the journal file.

    Returns:
        The initial :class:`PeriodSelection`, or ``None`` when no period was
        requested (the app then lands on the current month / latest data).

    Raises:
        ValueError: If a flag or config value is invalid, or hledger rejects
            the period expression.
        SystemExit: Propagated by resolve_journal_file on bad paths.
    """
    from hledger_textual.hledger import HledgerError, run_hledger
    from hledger_textual.period import parse_period, period_from_flags

    if args.period or args.begin or args.end:
        selection = period_from_flags(args.period, args.begin, args.end)
    else:
        default_period = load_default_period()
        if default_period is None:
            return None
        selection = parse_period(default_period)
        if selection is None:
            raise ValueError(
                f"설정의 default_period 값이 올바르지 않습니다: {default_period!r}"
            )

    expr = selection.period_expr
    if not expr:
        return selection
    try:
        run_hledger("print", "-p", expr, file=journal_file)
    except HledgerError as exc:
        raise ValueError(f"hledger가 기간 {expr!r}을(를) 인식하지 못했습니다: {exc}") from exc
    return selection


def main() -> None:
    """Run the hledger-textual application."""
    _check_textual_version()
    args = parse_args()
    journal_file = resolve_journal_file(cli_file=args.file)
    try:
        initial_period = _resolve_initial_period(args, journal_file)
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    app = HledgerTuiApp(
        journal_file=journal_file,
        initial_period=initial_period,
        read_only=args.read_only or load_read_only(),
    )
    app.run()


if __name__ == "__main__":
    main()
