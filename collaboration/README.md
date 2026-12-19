# Ian and Eva collaboration

These two lanes make parallel handoffs easy to find without duplicating the
canonical design.

- [`ian/`](ian/) records Ian-side decisions, active asks, and concise handoffs.
- [`eva/`](eva/) records Eva-side proposals, experiment notes, and concise
  handoffs.

CAD sources remain in `work/`, renders and printable/exported artifacts remain
in `outputs/`, and shared requirements and validation remain in `context/`.
Link to those files from a handoff rather than copying them here.

The requested workflow uses frequent verified integrations to `main`, with no
draft-PR requirement. Fetch before editing, keep commits small, never
force-push shared history, and record unresolved conflicts rather than choosing
silently for the other lane.

## Shared live gallery

The [public visualization gallery](https://hyperion-code.github.io/canary-servo-bird/)
rebuilds after every push to `main` and auto-reloads an open browser when a new
deployment appears. It includes image files from canonical `outputs/` and both
named lanes. Local, uncommitted files are not published.
