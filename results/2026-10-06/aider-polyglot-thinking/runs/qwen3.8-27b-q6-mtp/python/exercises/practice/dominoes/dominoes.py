def can_chain(dominoes):
    if not dominoes:
        return []

    from collections import defaultdict

    adj = defaultdict(list)
    nodes = set()

    for a, b in dominoes:
        adj[a].append(b)
        adj[b].append(a)
        nodes.add(a)
        nodes.add(b)

    # All nodes must have even degree for an Eulerian circuit
    for node in nodes:
        if len(adj[node]) % 2 != 0:
            return None

    # All nodes with edges must be in the same connected component
    start = next(iter(nodes))
    visited = set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        for neighbor in adj[node]:
            if neighbor not in visited:
                stack.append(neighbor)

    if visited != nodes:
        return None

    # Hierholzer's algorithm for undirected graph
    stack = [start]
    circuit = []

    while stack:
        node = stack[-1]
        if adj[node]:
            next_node = adj[node].pop()
            if next_node == node:
                # Self-loop: remove one more entry from the same list
                adj[node].remove(node)
            else:
                # Remove the reverse edge
                adj[next_node].remove(node)
            stack.append(next_node)
        else:
            circuit.append(stack.pop())

    circuit.reverse()

    # Convert the node circuit into a list of domino pairs
    chain = []
    for i in range(len(circuit) - 1):
        chain.append((circuit[i], circuit[i + 1]))

    return chain
