"""Allocate indivisible bundles in a stable oldest-first queue."""
from datetime import date


def text(entry, key):
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonblank string")
    return value.strip()


def positive(entry, key):
    value = entry.get(key)
    if type(value) is not int or value < 1:
        raise ValueError(f"{key} must be a positive integer")
    return value


def entries(data, field):
    raw = data.get(field)
    if not isinstance(raw, list) or any(not isinstance(entry, dict) for entry in raw):
        raise ValueError(f"{field} must be an array of records")
    names = [text(entry, "id") for entry in raw]
    if len(set(names)) != len(names):
        raise ValueError(f"{field} ids must be unique")
    return list(zip(names, raw))


def analyze(data):
    available = {}
    for name, entry in entries(data, "bundles"):
        available[name] = (text(entry, "topic"), positive(entry, "books"))
    requests = []
    for name, entry in entries(data, "requests"):
        received = text(entry, "requested_on")
        parsed = date.fromisoformat(received)
        if parsed.isoformat() != received:
            raise ValueError("requested_on must use YYYY-MM-DD")
        lower, upper = positive(entry, "min_books"), positive(entry, "max_books")
        if lower > upper:
            raise ValueError("min_books cannot exceed max_books")
        requests.append((parsed, name, text(entry, "topic"), lower, upper))
    allocations = []
    for received, name, topic, lower, upper in sorted(requests, key=lambda item: item[0]):
        matches = [(count, key) for key, (subject, count) in available.items()
                   if subject == topic and lower <= count <= upper]
        bundle = None
        books = 0
        status = "waiting"
        if matches:
            books, bundle = min(matches, key=lambda match: (-match[0], match[1]))
            del available[bundle]
            status = "assigned"
        allocations.append(dict(group=name, requested_on=received.isoformat(), topic=topic,
                                status=status, bundle=bundle, books=books))
    return dict(waiting_groups=[a["group"] for a in allocations if a["status"] == "waiting"], allocations=allocations, unused=sorted(available))


def render(report):
    lines = [
        "Oldest requests first",
        "",
        "Date        Group          Topic         Bundle         Books",
    ]
    lines.extend(
        f'{row["requested_on"]}  {row["group"]:<13}  {row["topic"]:<12}  '
        f'{row["bundle"] or "waiting":<13}  {row["books"]:>3}'
        for row in report["allocations"]
    )
    lines += ["", "Unused bundles  " + (", ".join(report["unused"]) or "-")]
    lines.append(f'Waiting groups: {report["waiting_groups"]}')
    return "\n".join(lines)
