# Community Library Bundle Rotation

Allocate synthetic book bundles to waiting groups while honoring capacities and older requests.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Define each bundle with a unique `id`, a `topic` tag, and a positive integer `books` count. Requests use unique IDs, a `topic`, a `requested_on` calendar date in YYYY-MM-DD format, and inclusive positive `min_books` and `max_books`. Topic tags are case sensitive.

The schedule considers the oldest request first and breaks date ties by input order. It assigns the largest compatible bundle, breaking size ties by bundle ID. Each bundle is assigned whole and at most once. A group stays on the waiting list when nothing meets its request, and remaining bundles are still considered for younger requests. The report lists assignments, waiting groups, and unused bundles for the next rotation.

## Report field `waiting_groups`

Identify groups still waiting in request order. Input files support UTF-8 with or without a byte order mark.
