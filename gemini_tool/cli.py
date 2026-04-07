"""CLI entry point for gemini-cli."""

import argparse
import sys

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.rule import Rule

from .client import generate_text
from .models import MODELS, THINKING_PRESETS, DEFAULT_MODEL, DEFAULT_TEMPERATURE

console = Console()
err_console = Console(stderr=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gemini",
        description="Generate text using Google Gemini models from your terminal.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
MODELS (short aliases):
  3.1-pro        gemini-3.1-pro-preview          [latest, best quality, thinking]
  3.1-flash-lite gemini-3.1-flash-lite-preview   [latest, fast + light]
  3-pro          gemini-3-pro-preview            [strong reasoning, thinking]
  3-flash        gemini-3-flash-preview          [balanced speed/quality]
  2.5-pro        gemini-2.5-pro                 [stable production, thinking]
  2.5-flash      gemini-2.5-flash               [fast + capable]
  2.5-flash-lite gemini-2.5-flash-lite          [lightest]

THINKING PRESETS (only for 2.5-pro and 2.5-flash):
  none    No internal reasoning (fastest)
  low     Light reasoning   (~1K tokens)
  medium  Balanced          (~4K tokens)
  high    Deep reasoning    (~8K tokens)
  max     Maximum reasoning (~16K tokens)

EXAMPLES:
  gemini "Write a haiku about the ocean"
  gemini --model 2.5-flash --thinking high "Explain how LSTMs work"
  gemini --system "You are a Tamil language expert who writes natural colloquial Tamil" \\
         "Write a friendly greeting for a voice assistant"
  echo "Summarize this:" | cat - file.txt | gemini --stdin
  gemini --models
  gemini --model 3.1-pro --thinking high --plain "Explain transformer attention"
""",
    )

    parser.add_argument(
        "prompt",
        nargs="?",
        help="Prompt to send to the model. Omit when using --stdin.",
    )
    parser.add_argument(
        "--model", "-m",
        default=DEFAULT_MODEL,
        metavar="MODEL",
        help=f"Model alias or full model ID (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--system", "-s",
        metavar="INSTRUCTION",
        help="System instruction (role/persona for the model)",
    )
    parser.add_argument(
        "--thinking", "-t",
        default="none",
        choices=list(THINKING_PRESETS.keys()),
        metavar="PRESET",
        help="Thinking budget preset: none|low|medium|high|max (default: none)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=DEFAULT_TEMPERATURE,
        metavar="FLOAT",
        help=f"Sampling temperature 0.0–2.0 (default: {DEFAULT_TEMPERATURE})",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read prompt from stdin (pipe-friendly)",
    )
    parser.add_argument(
        "--show-thinking",
        action="store_true",
        help="Print the model's internal reasoning when thinking is enabled",
    )
    parser.add_argument(
        "--plain",
        action="store_true",
        help="Plain text output only — no formatting, no metadata (best for piping)",
    )
    parser.add_argument(
        "--models",
        action="store_true",
        help="List all available model aliases and exit",
    )

    return parser


def list_models():
    console.print(Rule("[bold cyan]Available Gemini Models[/bold cyan]"))
    rows = [
        ("Alias", "Full Model ID", "Notes"),
        ("-----", "-------------", "-----"),
        ("3.1-pro", "gemini-3.1-pro-preview", "Latest · best quality · thinking ✓"),
        ("3.1-flash-lite", "gemini-3.1-flash-lite-preview", "Latest · fast + light · thinking ✓"),
        ("3-pro", "gemini-3-pro-preview", "Strong reasoning · thinking ✓"),
        ("3-flash", "gemini-3-flash-preview", "Balanced · thinking ✓"),
        ("2.5-pro", "gemini-2.5-pro", "Stable · production-ready · thinking ✓"),
        ("2.5-flash", "gemini-2.5-flash", "Fast · capable · thinking ✓"),
        ("2.5-flash-lite", "gemini-2.5-flash-lite", "Lightest · thinking ✓"),
    ]
    for alias, model_id, notes in rows:
        console.print(f"  [bold green]{alias:<18}[/bold green] {model_id:<42} {notes}")


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.models:
        list_models()
        sys.exit(0)

    # Resolve prompt
    if args.stdin:
        prompt = sys.stdin.read().strip()
    elif args.prompt:
        prompt = args.prompt
    else:
        parser.print_help()
        sys.exit(1)

    if not prompt:
        err_console.print("[red]Error:[/red] Empty prompt.")
        sys.exit(1)

    try:
        result = generate_text(
            prompt,
            model=args.model,
            system=args.system,
            thinking=args.thinking,
            temperature=args.temperature,
        )
    except ValueError as e:
        err_console.print(f"[red]Error:[/red] {e}")
        sys.exit(1)
    except Exception as e:
        err_console.print(f"[red]API error:[/red] {e}")
        sys.exit(1)

    if args.plain:
        print(result["text"])
        return

    # Rich formatted output
    if args.show_thinking and result["thinking"]:
        console.print(Panel(
            result["thinking"],
            title="[dim]Thinking[/dim]",
            border_style="dim",
            expand=False,
        ))

    console.print(result["text"])

    # Metadata footer
    usage = result["usage"]
    if usage:
        meta = (
            f"[dim]model:[/dim] [cyan]{result['model']}[/cyan]  "
            f"[dim]tokens:[/dim] {usage.get('prompt_tokens', '?')} in / "
            f"{usage.get('candidates_tokens', '?')} out"
        )
        console.print(Rule())
        console.print(Text.from_markup(meta))


if __name__ == "__main__":
    main()
