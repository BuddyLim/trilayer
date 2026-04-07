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

    from trilayer.agents import SummarizeResult, craft_node_prompts
    from trilayer.executor import Executor
    from trilayer.planner import Planner

    console = Console()
    console.print(f"[bold]Running pipeline for:[/bold] {topic}")

    async def _pipeline():
        spec = Planner().plan(topic)
        await craft_node_prompts(spec)
        if spec.persona:
            console.print(f"[dim]Persona: {spec.persona}[/dim]")
        return await Executor().run(spec)

    with logfire.span("trilayer.run", topic=topic):
        _, node_executions, mutations = asyncio.run(_pipeline())

        result = SummarizeResult(**node_executions[-1].output)

        console.print("\n[bold green]Summary[/bold green]")
        console.print(result.summary)
        console.print(f"\n[bold]Key themes:[/bold] {', '.join(result.key_themes)}")
        console.print(f"[bold]Papers synthesized:[/bold] {result.paper_count}")
        if mutations:
            console.print(f"\n[bold yellow]Graph mutations:[/bold yellow] {len(mutations)} (run with inspect to view details)")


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
