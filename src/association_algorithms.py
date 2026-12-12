import math
from collections import defaultdict
from itertools import combinations


def _min_count(min_support, n_transactions):
    return max(math.ceil(min_support * n_transactions - 1e-9), 1)


def _generate_candidates(prev_frequent, k):
    prev_set = set(prev_frequent)
    candidates = []

    for i in range(len(prev_frequent)):
        for j in range(i + 1, len(prev_frequent)):
            a, b = prev_frequent[i], prev_frequent[j]

            if a[:k - 2] != b[:k - 2]:
                break

            candidate = a + (b[-1],)

            if all(sub in prev_set for sub in combinations(candidate, k - 1)):
                candidates.append(candidate)

    return candidates


def apriori(transactions, min_support, max_len=None):
    n = len(transactions)

    if n == 0:
        return {}

    min_count = _min_count(min_support, n)
    baskets = [set(t) for t in transactions]

    item_counts = defaultdict(int)

    for basket in baskets:
        for item in basket:
            item_counts[item] += 1

    counts = {
        (item,): count
        for item, count in item_counts.items()
        if count >= min_count
    }

    all_counts = dict(counts)
    current = sorted(counts)
    k = 2

    while current and (max_len is None or k <= max_len):
        candidates = _generate_candidates(current, k)

        if not candidates:
            break

        candidate_set = set(candidates)
        candidate_items = {
            item for candidate in candidates for item in candidate
        }

        counts = defaultdict(int)

        for basket in baskets:
            items = sorted(
                item for item in basket if item in candidate_items
            )

            if len(items) < k:
                continue

            for combo in combinations(items, k):
                if combo in candidate_set:
                    counts[combo] += 1

        current = sorted(
            candidate
            for candidate, count in counts.items()
            if count >= min_count
        )

        for candidate in current:
            all_counts[candidate] = counts[candidate]

        k += 1

    return {
        itemset: count / n
        for itemset, count in all_counts.items()
    }


class _Node:
    __slots__ = ("item", "count", "parent", "children")

    def __init__(self, item, parent):
        self.item = item
        self.count = 0
        self.parent = parent
        self.children = {}


def _build_tree(weighted_paths):
    root = _Node(None, None)
    header = defaultdict(list)

    for path, count in weighted_paths:
        node = root

        for item in path:
            child = node.children.get(item)

            if child is None:
                child = _Node(item, node)
                node.children[item] = child
                header[item].append(child)

            child.count += count
            node = child

    return header


def _mine(weighted_paths, suffix, min_count, max_len, found):
    header = _build_tree(weighted_paths)

    ordered_items = sorted(
        header,
        key=lambda item: (
            sum(node.count for node in header[item]),
            item
        )
    )

    for item in ordered_items:
        nodes = header[item]
        total = sum(node.count for node in nodes)

        if total < min_count:
            continue

        pattern = suffix + (item,)
        found[pattern] = total

        if max_len is not None and len(pattern) >= max_len:
            continue

        base = []

        for node in nodes:
            prefix = []
            parent = node.parent

            while parent.item is not None:
                prefix.append(parent.item)
                parent = parent.parent

            if prefix:
                prefix.reverse()
                base.append((prefix, node.count))

        if not base:
            continue

        local = defaultdict(int)

        for path, count in base:
            for path_item in path:
                local[path_item] += count

        base = [
            (
                [
                    path_item for path_item in path
                    if local[path_item] >= min_count
                ],
                count
            )
            for path, count in base
        ]

        base = [
            (path, count)
            for path, count in base
            if path
        ]

        if base:
            _mine(base, pattern, min_count, max_len, found)


def fpgrowth(transactions, min_support, max_len=None):
    n = len(transactions)

    if n == 0:
        return {}

    min_count = _min_count(min_support, n)
    item_counts = defaultdict(int)

    for transaction in transactions:
        for item in set(transaction):
            item_counts[item] += 1

    frequent = {
        item: count
        for item, count in item_counts.items()
        if count >= min_count
    }

    rank = {
        item: position
        for position, (item, _) in enumerate(
            sorted(frequent.items(), key=lambda x: (-x[1], x[0]))
        )
    }

    paths = []

    for transaction in transactions:
        path = sorted(
            (item for item in set(transaction) if item in frequent),
            key=rank.get
        )

        if path:
            paths.append((path, 1))

    found = {}

    _mine(paths, (), min_count, max_len, found)

    return {
        tuple(sorted(pattern)): count / n
        for pattern, count in found.items()
    }


def generate_rules(supports, min_confidence):
    rules = []

    for itemset, support in supports.items():
        if len(itemset) < 2:
            continue

        for size in range(1, len(itemset)):
            for antecedent in combinations(itemset, size):
                consequent = tuple(
                    item for item in itemset
                    if item not in antecedent
                )

                antecedent_support = supports[antecedent]
                consequent_support = supports[consequent]
                confidence = support / antecedent_support

                if confidence >= min_confidence - 1e-12:
                    rules.append({
                        "antecedents": " | ".join(antecedent),
                        "consequents": " | ".join(consequent),
                        "antecedent_support": antecedent_support,
                        "consequent_support": consequent_support,
                        "support": support,
                        "confidence": confidence,
                        "lift": confidence / consequent_support,
                    })

    return rules
