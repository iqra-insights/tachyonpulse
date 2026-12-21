from dataclasses import dataclass, field


@dataclass(frozen=True)
class StackSample:
    """One sampled stack. frames are ordered root -> leaf."""
    ts: float                      # unix time (seconds)
    frames: tuple[str, ...]
    thread_id: int | None = None
    thread_name: str | None = None
    task_name: str | None = None   # asyncio task, if known
    weight: int = 1


@dataclass
class FoldedProfile:
    """Aggregated profile: 'a;b;c' -> count (flamegraph 'folded' format)."""
    stacks: dict[str, int] = field(default_factory=dict)

    def total(self) -> int:
        return sum(self.stacks.values())
