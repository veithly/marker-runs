# marker-runs

Count the gaps between consecutive boundary events that contain at least one
marker. A boundary can end one gap and begin the next. Multiple markers in one
gap count once; anything outside the first and last boundaries is ignored.
Use this for run records, occupancy windows or packet framing on packed data.
Pure Python 3.10+, no dependencies, MIT.

The two nonnegative integer masks must be disjoint and fit the stated width.
The least significant bit arrives first. Here boundaries at 0, 3 and 6 enclose
markers at 1 and 2 in the first gap, then a marker at 5 in the next.

    >>> from marker_runs import Checkpoint, count
    >>> count(7, 0b1001001, 0b0100110)
    2
    >>> a = Checkpoint().advance(3, 0b001, 0b110)
    >>> a
    Checkpoint(closed=0, started=True, pending=True)
    >>> a.advance(4, 0b1001, 0b0100)
    Checkpoint(closed=2, started=True, pending=False)

A marker generates a carry. Neutral sites propagate it; a boundary absorbs it.
The ones entering boundaries, counted by a single population count, are exactly
the newly completed marked gaps. The state stores a running count and just two
flags. An update uses a constant number of big-integer operations on the occupied
bit widths and running count, not a loop per site. Empty blocks cost constant
time even when their declared width is huge.

Run `python -m unittest` and `python -m doctest README.md`. Tests compare against
explicit event lists, exhaustively for all three-symbol words of lengths 0–7
and all splits, and with a fixed-seed random generator for longer blocks.
