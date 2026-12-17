"""Count internally marked gaps in streams of packed bit masks.

Bit zero occurs first. A mark inside the same consecutive pair of
boundaries as another mark does not count twice.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Checkpoint:
    """Sufficient state for a stream split at an arbitrary bit position."""
    closed: int = 0
    started: bool = False
    pending: bool = False

    def __post_init__(self):
        if type(self.closed) is not int or self.closed < 0:
            raise ValueError("expected a nonnegative integer count")
        if not all(type(x) is bool for x in (self.started, self.pending)):
            raise ValueError("state flags must be boolean")
        if not self.started and (self.pending or self.closed):
            raise ValueError("unstarted stream cannot have events to count")

    def advance(self, width, boundaries, marks):
        """Consume exactly width sites, returning a fresh checkpoint."""
        if type(width) is not int or width < 0:
            raise ValueError("expected nonnegative integer width")
        if not all(type(x) is int and x >= 0 and x.bit_length() <= width
                   for x in (boundaries, marks)):
            raise ValueError("masks must fit the declared width")
        if boundaries & marks:
            raise ValueError("marks and boundaries must be disjoint")
        if not (boundaries | marks) or not (self.started or boundaries):
            return self
        if not self.started:
            first = boundaries & -boundaries
            marks &= -first
        # A carry starts at any mark, passes neutral sites unchanged,
        # and stops at the first following boundary, which counts the gap.
        a = ~boundaries
        carry = ((a + marks + self.pending) ^ a ^ marks)
        n = self.closed + (carry & boundaries).bit_count()
        pending = marks.bit_length() > boundaries.bit_length()
        return Checkpoint(n, True, pending)


def count(width, boundaries, marks):
    """Return count of completed gaps containing one or more marks."""
    return Checkpoint().advance(width, boundaries, marks).closed
