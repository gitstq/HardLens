"""
HardLens CLI - Main command-line interface.
"""

import argparse
import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from hardlens import __version__
from hardlens.diagnostic_engine import DiagnosticEngine
from hardlens.terminal_renderer import TerminalRenderer
from hardlens.report_exporter import ReportExporter


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="hardlens",
        description="🔍 HardLens - Lightweight Cross-Platform Hardware Device Intelligent Diagnostic Engine\n"
                    "轻量级跨平台硬件设备智能诊断引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  hardlens                    # Run full diagnostic (summary mode)
  hardlens -v                 # Run full diagnostic (verbose mode)
  hardlens --usb              # Only detect USB devices
  hardlens --storage          # Only detect storage devices
  hardlens --network          # Only detect network devices
  hardlens --export json      # Export report as JSON
  hardlens --export html      # Export report as HTML
  hardlens --export md        # Export report as Markdown
  hardlens -o report.json     # Save report to file
  hardlens --score            # Show only health score
  hardlens --list             # List all devices in compact format
        """
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        default=False,
        help="Show detailed device information"
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable colored output"
    )

    parser.add_argument(
        "--export", "-e",
        choices=["json", "html", "md", "markdown"],
        default=None,
        help="Export format (json, html, md)"
    )

    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path (default: stdout)"
    )

    parser.add_argument(
        "--score", "-s",
        action="store_true",
        default=False,
        help="Show only the overall health score"
    )

    parser.add_argument(
        "--list", "-l",
        action="store_true",
        default=False,
        help="List all devices in compact format"
    )

    parser.add_argument(
        "--usb",
        action="store_true",
        default=False,
        help="Only detect USB devices"
    )

    parser.add_argument(
        "--pci",
        action="store_true",
        default=False,
        help="Only detect PCI devices"
    )

    parser.add_argument(
        "--storage",
        action="store_true",
        default=False,
        help="Only detect storage devices"
    )

    parser.add_argument(
        "--network",
        action="store_true",
        default=False,
        help="Only detect network devices"
    )

    parser.add_argument(
        "--display",
        action="store_true",
        default=False,
        help="Only detect display devices"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"HardLens v{__version__}"
    )

    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Determine which categories to scan
    categories = []
    if args.usb or args.list:
        categories.append("usb")
    if args.pci:
        categories.append("pci")
    if args.storage:
        categories.append("storage")
    if args.network:
        categories.append("network")
    if args.display:
        categories.append("display")

    # If no specific category selected, scan all
    scan_all = len(categories) == 0

    # Run diagnostic
    engine = DiagnosticEngine()
    report = engine.run_diagnostic(
        usb=scan_all or "usb" in categories,
        pci=scan_all or "pci" in categories,
        storage=scan_all or "storage" in categories,
        network=scan_all or "network" in categories,
        display=scan_all or "display" in categories,
    )

    # Handle export
    if args.export:
        exporter = ReportExporter(report)
        if args.export == "json":
            content = exporter.to_json()
        elif args.export in ("md", "markdown"):
            content = exporter.to_markdown()
        elif args.export == "html":
            content = exporter.to_html()
        else:
            content = exporter.to_json()

        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Report saved to: {args.output}")
        else:
            print(content)
        return

    # Handle score-only mode
    if args.score:
        status_emoji = {
            "excellent": "✨",
            "good": "👍",
            "warning": "⚠️",
            "critical": "🔴",
        }
        emoji = status_emoji.get(report.overall_health_status, "")
        print(f"{emoji} Health Score: {report.overall_health_score}/100 "
              f"({report.overall_health_status})")
        return

    # Handle list mode
    if args.list:
        renderer = TerminalRenderer(use_color=not args.no_color)
        renderer._render_device_summary(report)
        return

    # Render full report to terminal
    renderer = TerminalRenderer(use_color=not args.no_color)
    renderer.render_report(report, verbose=args.verbose)


if __name__ == "__main__":
    main()
