#!/usr/bin/env python3
import sys
from collections import defaultdict


def longest_cycle_bitmask(adj, nodes):
    # longest simple cycle for DAG via bitmask
    best = 0
    num_nodes = len(nodes)
    node_to_idx = {n: i for i, n in enumerate(nodes)}

    # precompute adj as index-based lists for speed
    adj_idx = [[] for _ in range(num_nodes)]
    for n in nodes:
        idx = node_to_idx[n]
        for nb in adj.get(n, ()):
            if nb in node_to_idx:
                adj_idx[idx].append(node_to_idx[nb])

    for si in range(num_nodes):
        if best >= num_nodes:
            break
        start_mask = 1 << si
        # stack: (node_idx, depth, visited_mask)
        stack = [(si, 1, start_mask)]
        while stack:
            nidx, depth, visited = stack.pop()
            for nb_idx in adj_idx[nidx]:
                if nb_idx == si:
                    if depth >= 2 and depth > best:
                        best = depth
                        if best >= num_nodes:
                            return best
                elif not (visited & (1 << nb_idx)):
                    stack.append((nb_idx, depth + 1, visited | (1 << nb_idx)))

    return best


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 solution.py <filepath>", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv[1]

    # stream file, and collect edges grouped by (claim_id, status_code)
    groups = defaultdict(lambda: defaultdict(set))

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("|")
            if len(parts) != 4:
                continue
            src, dst, claim_id, status_code = parts
            groups[(claim_id, status_code)][src].add(dst)

    # find the longest simple cycle across all groups
    best_length = 0
    best_claim = None
    best_status = None

    for (claim_id, status_code), adj in groups.items():
        # collect all nodes that participate in edges
        all_nodes = set(adj.keys())
        for neighbors in adj.values():
            all_nodes.update(neighbors)
        num_nodes = len(all_nodes)

        if num_nodes < 2:
            for node, neighbors in adj.items():
                if node in neighbors and best_length < 1:
                    best_length = 1
                    best_claim = claim_id
                    best_status = status_code
            continue

        if num_nodes <= best_length:
            continue

        nodes_list = list(all_nodes)
        cycle_len = longest_cycle_bitmask(adj, nodes_list)

        if cycle_len > best_length:
            best_length = cycle_len
            best_claim = claim_id
            best_status = status_code

    if best_claim is not None:
        print(f"{best_claim},{best_status},{best_length}")
    else:
        print("No cycles found", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()