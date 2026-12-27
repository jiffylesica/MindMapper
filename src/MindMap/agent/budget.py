"""Run budgets (section 08). STUB."""


class Budget:
    """Tracks steps, pages, dollars and wall-clock; says when a run must stop and why."""

    def __init__(self, max_steps: int, max_pages: int, max_usd: float, max_seconds: float) -> None:
        raise NotImplementedError

    def exceeded(self) -> str | None:
        """Return the name of the first exceeded limit, or None if the run may continue."""
        raise NotImplementedError
