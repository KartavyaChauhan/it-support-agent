"""
IT Support Agent — entrypoint.

  1) Start the panel:  python admin_panel/app.py
  2) Smoke (no LLM):   python main.py --smoke
  3) NL agent:         python main.py "reset password for john.doe@company.com"
     (set GEMINI_API_KEY from Google AI Studio, or OPENAI_API_KEY)
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from dotenv import load_dotenv


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="IT admin browser agent")
    p.add_argument(
        "task",
        nargs="?",
        default=None,
        help="Natural-language IT request for the browser agent",
    )
    p.add_argument(
        "--smoke",
        action="store_true",
        help="Run Playwright smoke: login + users list (panel must be running)",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    args = _parse_args(argv)

    if args.smoke:
        from agent.browser_smoke import run_smoke
        import os

        base = os.environ.get("IT_ADMIN_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
        try:
            asyncio.run(run_smoke(base))
        except Exception as e:
            print(f"Smoke failed: {e}", file=sys.stderr)
            print(
                "Tip: start the panel first:  python admin_panel/app.py",
                file=sys.stderr,
            )
            return 1
        return 0

    if not args.task:
        print(
            "Usage:\n"
            "  python main.py --smoke\n"
            '  python main.py "your natural language IT request here"',
            file=sys.stderr,
        )
        return 2

    from agent.agent import run_nl_task
    import os

    base = os.environ.get("IT_ADMIN_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
    try:
        summary = asyncio.run(run_nl_task(args.task, base_url=base))
    except Exception as e:
        print(f"Agent failed: {e}", file=sys.stderr)
        return 1

    print("--- Agent finished ---")
    print(summary or "(no final summary text returned)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
