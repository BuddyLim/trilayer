import asyncio
import os

import logfire
import typer
from dotenv import load_dotenv
from rich.console import Console

load_dotenv()

app = typer.Typer(help="TriLayer research pipeline.")


@app.command()
def run(topic: str = typer.Argument(..., help="Research topic to investigate.")):
    """Run the research pipeline on a topic."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        typer.echo("Error: ANTHROPIC_API_KEY not set. Add it to .env or export it.", err=True)
        raise typer.Exit(code=1)

    logfire.configure()
    logfire.instrument_pydantic_ai()

    from trilayer.agents import SummarizeResult
    from trilayer.executor import Executor
    from trilayer.planner import Planner

    console = Console()
    console.print(f"[bold]Running pipeline for:[/bold] {topic}")

    with logfire.span("trilayer.run", topic=topic):
        spec = Planner().plan(topic)
        _, node_executions = asyncio.run(Executor().run(spec))

        result = SummarizeResult(**node_executions[-1].output)

        console.print("\n[bold green]Summary[/bold green]")
        console.print(result.summary)
        console.print(f"\n[bold]Key themes:[/bold] {', '.join(result.key_themes)}")
        console.print(f"[bold]Papers synthesized:[/bold] {result.paper_count}")


@app.command()
def resume(run_id: str = typer.Argument(..., help="ID of the run to resume.")):
    """Resume a suspended run after a HumanInput checkpoint."""
    print("Not implemented")


@app.command()
def inspect(run_id: str = typer.Argument(..., help="ID of the run to inspect.")):
    """Inspect a run's graph state and mutation log."""
    print("Not implemented")


@app.command()
def runs():
    """List all execution runs."""
    print("Not implemented")


if __name__ == "__main__":
    app()
