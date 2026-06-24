#!/usr/bin/env python3
"""
Ecommerce Image Analysis and Editing Agent CLI.

Usage:
  python main.py analyze <image>
  python main.py remove-branding <image>
  python main.py replace-bg <image> <target_background>
  python main.py edit <image> "<custom_request>"
  python main.py analyze <image> --json
"""

import argparse
import sys

from src.analyzer import ImageAnalyzer
from src.editor import EditingPlanner
from src.reporter import export_json, format_analysis_report, format_editing_plan


def cmd_analyze(args: argparse.Namespace) -> None:
    analyzer = ImageAnalyzer()
    print(f"Analyzing: {args.image}")
    ctx = analyzer.analyze(args.image)

    if args.json:
        print(export_json(ctx))
    else:
        print(format_analysis_report(ctx))


def cmd_remove_branding(args: argparse.Namespace) -> None:
    analyzer = ImageAnalyzer()
    planner = EditingPlanner()

    print(f"Analyzing: {args.image}")
    ctx = analyzer.analyze(args.image)

    print("Generating branding removal plan...")
    plan = planner.plan_branding_removal(ctx)

    if args.json:
        print(export_json(ctx, plan))
    else:
        print(format_analysis_report(ctx))
        print()
        print(format_editing_plan(plan))


def cmd_replace_bg(args: argparse.Namespace) -> None:
    analyzer = ImageAnalyzer()
    planner = EditingPlanner()

    print(f"Analyzing: {args.image}")
    ctx = analyzer.analyze(args.image)

    print(f"Generating background replacement plan → {args.background}")
    plan = planner.plan_background_replacement(ctx, args.background)

    if args.json:
        print(export_json(ctx, plan))
    else:
        print(format_analysis_report(ctx))
        print()
        print(format_editing_plan(plan))


def cmd_edit(args: argparse.Namespace) -> None:
    analyzer = ImageAnalyzer()
    planner = EditingPlanner()

    print(f"Analyzing: {args.image}")
    ctx = analyzer.analyze(args.image)

    print(f"Planning edit: {args.request}")
    plan = planner.plan_custom(ctx, args.request)

    if args.json:
        print(export_json(ctx, plan))
    else:
        print(format_analysis_report(ctx))
        print()
        print(format_editing_plan(plan))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ecommerce Image Analysis and Editing Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    sub = parser.add_subparsers(dest="command", required=True)

    p_analyze = sub.add_parser("analyze", help="Analyze a product image")
    p_analyze.add_argument("image", help="Path to the product image")
    p_analyze.set_defaults(func=cmd_analyze)

    p_brand = sub.add_parser("remove-branding", help="Plan branding removal")
    p_brand.add_argument("image", help="Path to the product image")
    p_brand.set_defaults(func=cmd_remove_branding)

    p_bg = sub.add_parser("replace-bg", help="Plan background replacement")
    p_bg.add_argument("image", help="Path to the product image")
    p_bg.add_argument("background", help="Target background description")
    p_bg.set_defaults(func=cmd_replace_bg)

    p_edit = sub.add_parser("edit", help="Plan a custom editing operation")
    p_edit.add_argument("image", help="Path to the product image")
    p_edit.add_argument("request", help="Editing request in natural language")
    p_edit.set_defaults(func=cmd_edit)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
