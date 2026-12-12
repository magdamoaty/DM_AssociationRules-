import json
import os
import statistics
import time
import warnings

import matplotlib.pyplot as plt
import pandas as pd

from src.association_algorithms import apriori, fpgrowth, generate_rules

TRANSACTIONS_PATH = "results/transactions.json"
RESULTS_PATH = "results/"

FINAL_SETTINGS = [
    (0.15, 0.60),
    (0.10, 0.60),
    (0.07, 0.60),
    (0.05, 0.50),
    (0.03, 0.40),
    (0.02, 0.40),
    (0.01, 0.30),
]
MIN_RULES = 30
MAX_LEN = 3
MIN_LIFT = 1.5
POPULAR_SUPPORT = 0.40
HEAVY_USER_SHARE = 0.10

ALGORITHMS = {"Apriori": apriori, "FP-Growth": fpgrowth}
RULE_COLUMNS = ["antecedents", "consequents", "antecedent_support",
                "consequent_support", "support", "confidence", "lift"]

def load_transactions():
    with open(TRANSACTIONS_PATH, encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("transactions.json must contain a JSON list of users.")

    transactions = []
    empty_baskets = 0

    for index, row in enumerate(data):
        if not isinstance(row, dict) or "movies" not in row:
            raise ValueError(
                f"Invalid transaction at row {index}: expected an object with a 'movies' field."
            )

        movies = row["movies"]
        if not isinstance(movies, (list, tuple, set)):
            raise ValueError(
                f"Invalid 'movies' value at row {index}: expected a list of movie titles."
            )

        cleaned_movies = sorted({
            str(movie).strip()
            for movie in movies
            if movie is not None and str(movie).strip()
        })

        if cleaned_movies:
            transactions.append(cleaned_movies)
        else:
            empty_baskets += 1

    if not transactions:
        raise ValueError("No valid, non-empty transactions were found.")

    if empty_baskets:
        warnings.warn(
            f"Skipped {empty_baskets} empty transaction(s).",
            RuntimeWarning,
            stacklevel=2,
        )

    return transactions

def filter_rules(rule_list):
    return [r for r in rule_list
            if r["lift"] >= MIN_LIFT - 1e-9 and " | " not in r["consequents"]]

def choose_final(transactions):
    supports, rules, counts = {}, [], {}
    final_support, final_confidence = FINAL_SETTINGS[-1]
    for support, confidence in FINAL_SETTINGS:
        supports = fpgrowth(transactions, support, MAX_LEN)
        raw = generate_rules(supports, confidence)
        rules = filter_rules(raw)
        final_support, final_confidence = support, confidence
        counts = {"raw": len(raw),
                  "after_lift": sum(r["lift"] >= MIN_LIFT - 1e-9 for r in raw),
                  "final": len(rules)}
        if len(rules) >= MIN_RULES:
            break
    return supports, rules, final_support, final_confidence, counts

def concentration(rules):
    movies = set()
    for column in ("antecedents", "consequents"):
        for text in rules[column]:
            movies.update(text.split(" | "))
    top = rules["consequents"].value_counts().head(3)
    return {
        "movies_in_rules": len(movies),
        "popular_consequent_rules": int((rules["consequent_support"] >= POPULAR_SUPPORT).sum()),
        "top_consequents": [(m, int(c)) for m, c in top.items()],
    }

def heavy_user_check(transactions, rules):
    if not transactions or rules.empty:
        return 0

    keep = max(1, int(len(transactions) * (1 - HEAVY_USER_SHARE)))
    light = [set(t) for t in sorted(transactions, key=len)[:keep]]
    n = len(light)
    if n == 0:
        return 0

    still = 0
    for _, rule in rules.iterrows():
        left = set(rule["antecedents"].split(" | "))
        right = rule["consequents"]
        n_left = sum(left <= b for b in light)
        n_both = sum(left <= b and right in b for b in light)
        n_right = sum(right in b for b in light)
        if n_left and n_right and (n_both / n_left) / (n_right / n) >= MIN_LIFT:
            still += 1
    return still

def compare_algorithms(transactions, repeats=5):
    rows = []
    for support in [0.2, 0.15, 0.1, 0.07]:
        for name, algorithm in ALGORITHMS.items():
            times = []
            for _ in range(repeats):
                start = time.perf_counter()
                itemsets = algorithm(transactions, support, MAX_LEN)
                times.append(time.perf_counter() - start)
            rows.append({
                "algorithm": name,
                "min_support": support,
                "frequent_itemsets": len(itemsets),
                "time_sec": round(statistics.median(times), 3),
            })
    return pd.DataFrame(rows)

def threshold_experiment(transactions):
    rows = []
    for support in [0.2, 0.15, 0.12, 0.1, 0.07]:
        itemsets = fpgrowth(transactions, support, MAX_LEN)
        for confidence in [0.4, 0.5, 0.6, 0.7, 0.8]:
            rules = generate_rules(itemsets, confidence)
            kept = filter_rules(rules)
            raw_lifts = [r["lift"] for r in rules]
            kept_lifts = [r["lift"] for r in kept]
            rows.append({
                "min_support": support,
                "min_confidence": confidence,
                "frequent_itemsets": len(itemsets),
                "rules": len(rules),
                "rules_after_lift_and_single_movie_filter": len(kept),
                "avg_lift": round(sum(raw_lifts) / len(raw_lifts), 2)
                if raw_lifts else float("nan"),
                "avg_lift_after_filter": round(sum(kept_lifts) / len(kept_lifts), 2)
                if kept_lifts else float("nan"),
            })
    return pd.DataFrame(rows)

def plot_experiment(exp):
    pivot = exp.pivot(index="min_support", columns="min_confidence", values="rules")
    ax = pivot.plot(marker="o", figsize=(9, 5))
    ax.set_title("Number of Rules by Support and Confidence Threshold")
    ax.set_xlabel("Minimum Support")
    ax.set_ylabel("Number of Rules")
    ax.legend(title="Min Confidence")
    plt.tight_layout()
    os.makedirs(RESULTS_PATH + "visualizations", exist_ok=True)
    plt.savefig(RESULTS_PATH + "visualizations/threshold_experiment.png")
    plt.close()

def nice(itemset_text):
    return itemset_text.replace(" | ", " and ")

def pick_patterns(rules):
    rules = rules.copy()
    rules["group"] = (rules["antecedents"] + " | " + rules["consequents"]).apply(
        lambda text: frozenset(text.split(" | ")))
    rules["left_size"] = rules["antecedents"].str.count(r" \| ") + 1

    selectors = [
        ("Strongest association (highest lift)", rules, ["lift", "confidence"]),
        ("Most reliable rule (highest confidence)", rules, ["confidence", "lift"]),
        ("Most common pattern (highest support)", rules, ["support", "lift"]),
        ("Rule built on two movies (highest lift)",
         rules[rules["left_size"] == 2], ["lift", "confidence"]),
        ("Best rule that is not about a blockbuster (target liked by under 40% of users)",
         rules[rules["consequent_support"] < POPULAR_SUPPORT], ["lift", "confidence"]),
    ]
    picked, used = [], set()
    for title, pool, order in selectors:
        for _, row in pool.sort_values(order, ascending=False).iterrows():
            if row["group"] not in used:
                used.add(row["group"])
                picked.append((title, row))
                break
    return picked

def write_patterns_file(rules, n_transactions, support, confidence, notes=()):
    lines = [
        "# Meaningful patterns found by the association rules",
        "",
        f"Settings: min support = {support:.0%}, min confidence = {confidence:.0%}. "
        f"{len(rules)} rules from {n_transactions} users "
        "(a user's basket is the set of movies they liked).",
        "",
        "How to read a rule `A -> C`:",
        "- **Support**: share of all users who liked every movie in the rule.",
        "- **Confidence**: among users who liked A, the share who also liked C.",
        "- **Lift**: confidence divided by how popular C is on its own. "
        "Above 1 means A and C go together more than chance; the higher, "
        "the stronger the link.",
        "",
    ]
    for number, (title, row) in enumerate(pick_patterns(rules), start=1):
        users = round(row["support"] * n_transactions)
        left, right = nice(row["antecedents"]), nice(row["consequents"])
        lines += [
            f"## Pattern {number}: {title}",
            "",
            f"**{row['antecedents']}  ->  {row['consequents']}**",
            "",
            f"- Support {row['support']:.1%}: about {users} of "
            f"{n_transactions} users liked all of these movies.",
            f"- Confidence {row['confidence']:.0%}: of the users who liked "
            f"{left}, {row['confidence']:.0%} also liked {right}.",
            f"- Lift {row['lift']:.2f}: {right} is liked by "
            f"{row['consequent_support']:.0%} of all users, but by "
            f"{row['confidence']:.0%} of those who liked {left}, so they are "
            f"{row['lift']:.1f} times more likely to like it.",
            f"- Interpretation: users who like {left} are a good audience to "
            f"recommend {right} to.",
        ]
        if row["consequent_support"] >= 0.4:
            lines.append(
                f"- Caution: {right} is popular on its own, so part of the "
                f"high confidence comes from its popularity. The lift is the "
                f"fairer number here.")
        lines.append("")
    if notes:
        lines += ["## Limits of these rules", ""] + list(notes) + [""]
    with open(RESULTS_PATH + "patterns_interpretation.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    os.makedirs(RESULTS_PATH, exist_ok=True)

    transactions = load_transactions()
    n_movies = len({m for t in transactions for m in t})
    print(f"Transactions: {len(transactions)}, unique movies: {n_movies}")

    comparison = compare_algorithms(transactions)
    comparison.to_csv(RESULTS_PATH + "algorithm_comparison.csv", index=False)
    print("\nApriori vs FP-Growth:")
    print(comparison.to_string(index=False))

    experiment = threshold_experiment(transactions)
    experiment.to_csv(RESULTS_PATH + "threshold_experiment.csv", index=False)
    plot_experiment(experiment)
    print("\nThreshold experiment:")
    print(experiment.to_string(index=False))

    supports, rule_list, final_support, final_confidence, counts = choose_final(transactions)
    if len(rule_list) < MIN_RULES:
        print(f"\nWarning: only {len(rule_list)} rules even with the lowest "
              f"setting. Check the sample size in data_preparation.py.")

    itemsets = pd.DataFrame({
        "support": list(supports.values()),
        "itemsets": [" | ".join(k) for k in supports],
        "length": [len(k) for k in supports],
    }).sort_values("support", ascending=False)
    itemsets.to_csv(RESULTS_PATH + "frequent_itemsets.csv", index=False)

    rules = pd.DataFrame(rule_list, columns=RULE_COLUMNS)
    rules = rules.sort_values(["lift", "confidence"], ascending=False)
    rules = rules.reset_index(drop=True)
    rules.to_csv(RESULTS_PATH + "association_rules.csv", index=False)

    print(f"\nFinal run (support={final_support}, confidence={final_confidence})")
    print("Frequent itemsets by size:")
    print(itemsets["length"].value_counts().sort_index().to_string())
    print(f"Rules before filtering: {counts['raw']}")
    print(f"  after lift >= {MIN_LIFT}: {counts['after_lift']}")
    print(f"  after keeping rules with one target movie on the right: {len(rules)}")
    if rules.empty:
        return

    info = concentration(rules)
    survive = heavy_user_check(transactions, rules)
    print(f"Movies used in the rules: {info['movies_in_rules']} of {n_movies}")
    print(f"Rules whose target movie is a blockbuster (>= {POPULAR_SUPPORT:.0%} of users): "
          f"{info['popular_consequent_rules']}")
    print(f"Rules that survive without the {HEAVY_USER_SHARE:.0%} users with the biggest "
          f"baskets, lift still >= {MIN_LIFT}: {survive} of {len(rules)}")
    niche = rules[rules["consequent_support"] < POPULAR_SUPPORT].sort_values(
        ["lift", "confidence"], ascending=False)
    niche.to_csv(RESULTS_PATH + "rules_not_blockbusters.csv", index=False)
    print(f"Rules whose target is not a blockbuster: {len(niche)} (rules_not_blockbusters.csv)")
    notes = [
        f"- The rules use only {info['movies_in_rules']} of {n_movies} movies, and "
        f"{info['popular_consequent_rules']} of {len(rules)} rules recommend a movie that "
        f"{POPULAR_SUPPORT:.0%}+ of users like. Most common targets: "
        + ", ".join(f"{m} ({c})" for m, c in info["top_consequents"]) + ".",
        f"- Raw rules: {counts['raw']}. After removing weak ones (lift < {MIN_LIFT}) "
        f"{counts['after_lift']}, and after keeping only single-movie targets "
        f"{len(rules)}. Those {len(rules)} are the rules used everywhere else.",
        f"- Without the {HEAVY_USER_SHARE:.0%} users who like the most movies, "
        f"the lift stays at {MIN_LIFT} or more for {survive} of {len(rules)} rules "
        f"({survive / len(rules):.0%}), so the rules are not driven by heavy users.",
        f"- {len(niche)} rules recommend a movie that is not a blockbuster; they are in "
        f"rules_not_blockbusters.csv.",
    ]

    cols = ["antecedents", "consequents", "support", "confidence", "lift"]
    top_lift = rules.nlargest(10, "lift")[cols].round(4)
    top_confidence = rules.nlargest(10, "confidence")[cols].round(4)
    top_support = rules.nlargest(10, "support")[cols].round(4)
    pairs = itemsets[itemsets["length"] == 2].head(10)[["itemsets", "support"]].round(4)

    top_columns = ["category", "rank", "antecedents", "consequents",
                   "itemsets", "support", "confidence", "lift"]
    top_sections = []

    for category, frame in [
        ("Top rules by lift", top_lift),
        ("Top rules by confidence", top_confidence),
        ("Top rules by support", top_support),
    ]:
        section = frame.copy()
        section.insert(0, "rank", range(1, len(section) + 1))
        section.insert(0, "category", category)
        section["itemsets"] = ""
        top_sections.append(section.reindex(columns=top_columns))

    pair_section = pairs.copy()
    pair_section.insert(0, "rank", range(1, len(pair_section) + 1))
    pair_section.insert(0, "category", "Top frequent pairs")
    pair_section["antecedents"] = ""
    pair_section["consequents"] = ""
    pair_section["confidence"] = float("nan")
    pair_section["lift"] = float("nan")
    top_sections.append(pair_section.reindex(columns=top_columns))

    top_results = pd.concat(top_sections, ignore_index=True)
    top_results.to_csv(RESULTS_PATH + "top_results.csv", index=False)
    write_patterns_file(rules, len(transactions), final_support, final_confidence, notes)

    print("\nCombined top results:")
    print(top_results.to_string(index=False))
    print("Saved: top_results.csv")

if __name__ == "__main__":
    main()
