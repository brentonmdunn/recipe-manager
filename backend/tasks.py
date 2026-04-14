from invoke import task


@task
def dev(c):
    """Start the FastAPI dev server with hot reload."""
    c.run("uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000")


@task
def lint(c, fix=False):
    """Run Ruff linter. Use --fix to auto-fix errors."""
    cmd = "uv run ruff check ."
    if fix:
        cmd += " --fix"
    c.run(cmd)


@task
def format(c):
    """Run Ruff formatter."""
    c.run("uv run ruff format .")


@task
def quality(c, check=False):
    """Format and fix by default. Use --check to only report errors."""
    c.run("uv run ruff format .")
    if check:
        print("Checking only...")
        c.run("uv run ruff check .")
    else:
        print("Running with auto-fix...")
        c.run("uv run ruff check . --fix")
    print("Backend is polished!")
