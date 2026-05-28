"""Typer CLI entry point for OpenIndexability."""

from __future__ import annotations

import asyncio
from pathlib import Path

import typer
from rich.panel import Panel
from rich.table import Table

from openindexability import __version__
from openindexability.config.settings import load_settings
from openindexability.models.issue import Severity
from openindexability.models.report import Report
from openindexability.pipeline import ProgressEvent, run_audit
from openindexability.reports import write_csv_reports, write_html_report, write_json_report
from openindexability.utils.logging import console, error

app = typer.Typer(
    help="Open-source technical SEO audits for sitemaps, indexability, canonicals, and "
    "AI-search readiness.",
    add_completion=False,
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"openindexability {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", callback=_version_callback, is_eager=True, help="Show version and exit."
    ),
) -> None:
    """OpenIndexability CLI."""


def _make_progress():
    def _cb(event: ProgressEvent) -> None:
        console.print(f"[cyan]{event.phase:>8}[/cyan]  {event.detail}")

    return _cb


def _print_summary(report: Report, output_dir: Path) -> None:
    table = Table(title="Audit summary", show_header=True, header_style="bold")
    table.add_column("Severity")
    table.add_column("Count", justify="right")
    colors = {
        Severity.CRITICAL: "red",
        Severity.HIGH: "orange3",
        Severity.MEDIUM: "yellow",
        Severity.LOW: "green",
        Severity.INFO: "blue",
    }
    for sev in Severity:
        table.add_row(
            f"[{colors[sev]}]{sev.value}[/{colors[sev]}]", str(report.severity_count(sev))
        )
    console.print(table)
    console.print(
        Panel.fit(
            f"Crawled [bold]{report.total_urls}[/bold] URLs · "
            f"[bold]{report.total_issues}[/bold] issues\n"
            f"Report saved to [bold]{output_dir / 'report.html'}[/bold]",
            title="Done",
            border_style="green",
        )
    )


@app.command()
def audit(
    target: str | None = typer.Argument(
        None, help="Sitemap URL or domain to audit (e.g. https://example.com/sitemap.xml)."
    ),
    output: Path | None = typer.Option(
        None, "--output", "-o", help="Output directory for reports."
    ),
    limit: int | None = typer.Option(
        None, "--limit", "-l", help="Maximum number of URLs to crawl."
    ),
    concurrency: int | None = typer.Option(
        None, "--concurrency", "-c", help="Number of concurrent requests."
    ),
    timeout: float | None = typer.Option(None, "--timeout", help="Per-request timeout (seconds)."),
    no_robots: bool = typer.Option(
        False, "--no-robots", help="Do not fetch or respect robots.txt."
    ),
    config: Path | None = typer.Option(
        None, "--config", help="Path to a YAML config file."
    ),
    debug: bool = typer.Option(False, "--debug", help="Verbose error output."),
) -> None:
    """Audit a sitemap or domain and write CSV/JSON/HTML reports."""
    try:
        settings = load_settings(
            config_path=config,
            target=target,
            output_dir=output,
            max_urls=limit,
            concurrency=concurrency,
            timeout=timeout,
            respect_robots=False if no_robots else None,
            debug=True if debug else None,
        )
    except (FileNotFoundError, ValueError) as exc:
        error(str(exc))
        raise typer.Exit(code=2) from exc

    if not settings.target:
        error("A target (sitemap URL or domain) is required.")
        raise typer.Exit(code=2)

    try:
        report = asyncio.run(run_audit(settings, progress=_make_progress()))
    except (RuntimeError, ValueError) as exc:
        error(str(exc))
        if settings.debug:
            raise
        raise typer.Exit(code=1) from exc

    out = settings.output_dir
    write_json_report(report, out)
    write_csv_reports(report, out)
    write_html_report(report, out)

    _print_summary(report, out)

    if report.severity_count(Severity.CRITICAL) > 0:
        raise typer.Exit(code=1)


@app.command()
def version() -> None:
    """Print the OpenIndexability version."""
    console.print(f"openindexability {__version__}")


if __name__ == "__main__":
    app()
