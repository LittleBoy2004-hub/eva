"""CLI entry point for EVA assistant."""

from __future__ import annotations

import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from eva import __version__
from eva.core.config import EvaConfig
from eva.core.engine import EvaEngine

console = Console()

BANNER = r"""
  ███████╗██╗   ██╗ █████╗
  ██╔════╝██║   ██║██╔══██╗
  █████╗  ██║   ██║███████║
  ██╔══╝  ╚██╗ ██╔╝██╔══██║
  ███████╗ ╚████╔╝ ██║  ██║
  ╚══════╝  ╚═══╝  ╚═╝  ╚═╝
"""


@click.group(invoke_without_command=True)
@click.option("--config", "-c", default=None, help="Path to config file")
@click.option("--debug", "-d", is_flag=True, help="Enable debug mode")
@click.option("--voice", "-v", is_flag=True, help="Enable voice mode")
@click.option("--provider", "-p", default=None, help="AI provider (gemini/openai/nvidia)")
@click.pass_context
def main(ctx, config, debug, voice, provider):
    """EVA — Your intelligent AI assistant."""
    ctx.ensure_object(dict)

    if ctx.invoked_subcommand is not None:
        return

    # Load configuration
    eva_config = EvaConfig.load(config)

    if debug:
        eva_config.debug = True
        eva_config.log_level = "DEBUG"

    if provider:
        eva_config.ai.provider = provider

    if not voice:
        eva_config.voice.enabled = False

    # Start interactive mode
    _interactive_mode(eva_config)


@main.command()
@click.argument("query", nargs=-1)
@click.option("--provider", "-p", default=None, help="AI provider")
def ask(query, provider):
    """Ask EVA a single question."""
    if not query:
        click.echo("Usage: eva ask <your question>")
        return

    question = " ".join(query)
    config = EvaConfig.load()
    if provider:
        config.ai.provider = provider
    config.voice.enabled = False

    engine = EvaEngine(config)
    engine.initialize()

    response = engine.process_input(question)
    console.print(f"\n[bold cyan]EVA:[/] {response}")

    engine.shutdown()


@main.command()
@click.argument("query", nargs=-1)
def search(query):
    """Search the web."""
    if not query:
        click.echo("Usage: eva search <query>")
        return

    from eva.web.search import format_search_results, web_search

    results = web_search(" ".join(query))
    console.print(format_search_results(results))


@main.command()
@click.argument("location", default="London")
def weather(location):
    """Get weather information."""
    from eva.web.weather import format_weather, get_weather

    data = get_weather(location)
    console.print(format_weather(data))


@main.command()
@click.argument("source", default="bbc")
@click.option("--count", "-n", default=10, help="Number of articles")
def news(source, count):
    """Get latest news."""
    from eva.web.news import format_news, get_news

    articles = get_news(source, count)
    console.print(format_news(articles, source))


@main.command()
def status():
    """Show EVA system status."""
    config = EvaConfig.load()
    config.voice.enabled = False

    engine = EvaEngine(config)
    engine.initialize()

    info = engine.get_plugin_info()
    console.print(Panel(f"[bold]EVA v{__version__}[/]", title="Status"))

    for plugin_info in info:
        status_icon = "[green]●[/]" if plugin_info["enabled"] else "[red]●[/]"
        console.print(
            f"  {status_icon} {plugin_info['name']} v{plugin_info['version']}"
            f" — {plugin_info['description']}"
        )

    engine.shutdown()


@main.command()
@click.option("--path", "-p", default=None, help="Config file path")
def config(path):
    """Show or create configuration."""
    cfg = EvaConfig.load(path)
    console.print(Panel("[bold]EVA Configuration[/]", title="Config"))

    console.print(f"  Name: {cfg.name}")
    console.print(f"  AI Provider: {cfg.ai.provider}")
    console.print(f"  AI Model: {cfg.ai.model}")
    console.print(f"  Voice Enabled: {cfg.voice.enabled}")
    console.print(f"  TTS Engine: {cfg.voice.tts_engine}")
    console.print(f"  Config Dir: {cfg.config_dir}")

    has_gemini = bool(cfg.ai.gemini_api_key)
    has_openai = bool(cfg.ai.openai_api_key)
    has_nvidia = bool(cfg.ai.nvidia_api_key)
    console.print("\n  API Keys:")
    console.print(f"    Gemini: {'[green]Set[/]' if has_gemini else '[red]Not set[/]'}")
    console.print(f"    OpenAI: {'[green]Set[/]' if has_openai else '[red]Not set[/]'}")
    console.print(f"    NVIDIA: {'[green]Set[/]' if has_nvidia else '[red]Not set[/]'}")


@main.command()
def init():
    """Initialize EVA configuration directory."""
    cfg = EvaConfig()
    cfg.save()
    console.print(f"[green]Configuration saved to:[/] {cfg.config_dir}/config.json")
    console.print("\nSet your API keys as environment variables:")
    console.print("  export EVA_AI_GEMINI_API_KEY='your-key'")
    console.print("  export EVA_AI_OPENAI_API_KEY='your-key'")
    console.print("  export EVA_AI_NVIDIA_API_KEY='your-key'")


def _interactive_mode(config: EvaConfig) -> None:
    """Run EVA in interactive mode with a REPL."""
    from pathlib import Path

    from prompt_toolkit import PromptSession
    from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
    from prompt_toolkit.history import FileHistory

    # Show banner
    console.print(Text(BANNER, style="bold cyan"))
    console.print(
        Panel(
            f"[bold]EVA v{__version__}[/] — Your AI Assistant\n"
            f"Type [cyan]help[/] for commands, [cyan]exit[/] to quit.",
            title="Welcome",
            border_style="cyan",
        )
    )

    # Initialize engine
    engine = EvaEngine(config)
    engine.initialize()
    engine.running = True

    # Set up prompt with history
    history_file = Path(config.config_dir) / "history.txt"
    history_file.parent.mkdir(parents=True, exist_ok=True)

    session = PromptSession(
        history=FileHistory(str(history_file)),
        auto_suggest=AutoSuggestFromHistory(),
    )

    # Voice mode setup
    voice_plugin = engine.plugin_manager.get_plugin("voice")
    voice_active = config.voice.enabled and voice_plugin is not None

    if voice_active:
        console.print("[bold green]Voice mode active.[/] Say 'Hey EVA' to activate.")

    try:
        while engine.running:
            try:
                # Get input (voice or text)
                if voice_active and voice_plugin:
                    console.print("[dim]Listening... (or type your command)[/]")
                    user_input = voice_plugin.listen()
                    if user_input:
                        console.print(f"[yellow]You said:[/] {user_input}")
                    else:
                        user_input = session.prompt("EVA> ")
                else:
                    user_input = session.prompt("EVA> ")

                if not user_input or not user_input.strip():
                    continue

                # Process input
                response = engine.process_input(user_input)

                if response:
                    console.print(f"\n[bold cyan]EVA:[/] {response}\n")

                    # Speak response if voice is active
                    if voice_active and voice_plugin:
                        voice_plugin.speak(response)

            except KeyboardInterrupt:
                console.print("\n[dim]Press Ctrl+C again or type 'exit' to quit.[/]")
                continue
            except EOFError:
                break

    finally:
        engine.shutdown()


if __name__ == "__main__":
    main()
