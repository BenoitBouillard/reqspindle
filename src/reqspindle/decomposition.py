"""Find cyclic decomposition groups and their canonical witnesses."""

from collections import deque


def check_cycles(graph, run):
    vertices = {entry["record"]["id"]: entry for entry in graph["artifacts"]
                if entry["record"]["type"] == "requirement"}

    def edges(identity):
        return vertices[identity]["record"].get("relationships", ())

    def children(identity):
        return (edge["target"] for edge in edges(identity) if edge["type"] == "derives_from")

    def parents(identity):
        for ref in graph["incoming"][identity]:
            source = ref["source"]
            if source in vertices and edges(source)[ref["edge_index"]]["type"] == "derives_from":
                yield source

    seen = set()
    finished = []
    for identity in vertices:
        if identity in seen:
            continue
        seen.add(identity)
        stack = [(identity, children(identity))]
        while stack:
            source, successors = stack[-1]
            target = next(successors, None)
            if target is None:
                finished.append(source)
                stack.pop()
            elif target not in seen:
                seen.add(target)
                stack.append((target, children(target)))

    seen.clear()
    for identity in reversed(finished):
        if identity in seen:
            continue
        group = {identity}
        seen.add(identity)
        pending = [identity]
        while pending:
            for source in parents(pending.pop()):
                if source not in seen:
                    seen.add(source)
                    group.add(source)
                    pending.append(source)
        if len(group) > 1:
            run.integrity = "invalid"
            members = sorted(group)
            primary = members[0]
            locs = [vertices[member]["location"] for member in members]
            details = cycle_details(group, members, locs, children, parents)
            run.add("DECOMPOSITION_CYCLE", locs[0], primary, locs[1:], details=details)

    return finished


def cycle_details(group, members, locs, children, parents):
    primary = members[0]
    distance = {primary: 0}
    queue = deque([primary])
    while queue:
        node = queue.popleft()
        for source in parents(node):
            if source in group and source not in distance:
                distance[source] = distance[node] + 1
                queue.append(source)

    node = min((child for child in children(primary) if child in group),
               key=lambda child: (distance[child], child))
    witness = [primary, node]
    while node != primary:
        remaining = distance[node] - 1
        node = min(child for child in children(node) if distance.get(child) == remaining)
        witness.append(node)

    relationships = [
        {"source": member, "type": "derives_from", "target": child}
        for member in members for child in children(member) if child in group
    ]
    return {
        "member_count": len(members), "relationship_count": len(relationships),
        "members": members, "relationships": relationships,
        "member_locations": [{"artifact": member, "location": loc}
                             for member, loc in zip(members, locs)],
        "cycle_example": witness,
    }
