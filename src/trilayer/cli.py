import typer

app = typer.Typer(help="TriLayer research pipeline.")


@app.command()
def run(topic: str = typer.Argument(..., help="Research topic to investigate.")):
    """Run the research pipeline on a topic."""
    print("Not implemented")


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
