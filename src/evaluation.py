
import os
import re
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RULES_FILE = os.path.join(BASE, "results", "association_rules.csv")

OUT = os.path.join(BASE, "results")
VISUALIZATIONS_OUT = os.path.join(OUT, "visualizations")


# Filter settings
MIN_SUPPORT = 0.15
MIN_CONFIDENCE = 0.70
MIN_LIFT = 2.0


def short(text, n=32):
    return text if len(text) <= n else text[: n - 3] + "..."


def rule_name(row, n=32):
    left = " + ".join(
        short(m.strip(), n)
        for m in row["antecedents"].split(" | ")
    )
    return f"{left}  ->  {short(row['consequents'], n)}"


def evaluate(rules):

    summary = rules[["support", "confidence", "lift"]].describe().loc[
        ["min", "mean", "max"]
    ].round(3)

    summary.to_csv(os.path.join(OUT, "evaluation_summary.csv"))

    print("\n1) Evaluation of all rules (support / confidence / lift):")
    print(summary.to_string())

    return summary


def filter_and_rank(rules):

    useful = rules[
        (rules["support"] >= MIN_SUPPORT)
        & (rules["confidence"] >= MIN_CONFIDENCE)
        & (rules["lift"] >= MIN_LIFT)
    ].copy()

    useful = useful.sort_values(
        ["lift", "confidence"],
        ascending=False
    )

    useful["rule"] = useful.apply(rule_name, axis=1, n=60)

    useful[
        ["rule", "support", "confidence", "lift"]
    ].round(3).to_csv(
        os.path.join(OUT, "ranked_useful_rules.csv"),
        index=False
    )

    print(
        f"\n2) Filter: support>={MIN_SUPPORT}, "
        f"confidence>={MIN_CONFIDENCE}, lift>={MIN_LIFT}"
    )

    print(
        f"   {len(rules)} rules -> {len(useful)} useful rules "
        "(ranked by lift)"
    )

    return useful


def make_charts(rules, useful):

    # Chart 1: Support vs Confidence
    plt.figure(figsize=(8, 5.5))

    dots = plt.scatter(
        rules["support"],
        rules["confidence"],
        c=rules["lift"],
        cmap="viridis",
        s=35,
        alpha=0.8
    )

    plt.colorbar(dots, label="Lift")
    plt.xlabel("Support")
    plt.ylabel("Confidence")
    plt.title("All rules: Support vs Confidence (colour = Lift)")
    plt.tight_layout()

    plt.savefig(
        os.path.join(VISUALIZATIONS_OUT, "1_support_vs_confidence.png"),
        dpi=150
    )
    plt.close()

    # Chart 2: Lift Distribution
    plt.figure(figsize=(8, 5))

    plt.hist(
        rules["lift"],
        bins=20,
        color="#4C72B0",
        edgecolor="white"
    )

    plt.axvline(
        MIN_LIFT,
        color="red",
        linestyle="--",
        label=f"Useful rule limit (lift = {MIN_LIFT})"
    )

    plt.xlabel("Lift")
    plt.ylabel("Number of rules")
    plt.title("Distribution of Lift")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        os.path.join(VISUALIZATIONS_OUT, "2_lift_distribution.png"),
        dpi=150
    )
    plt.close()

    # Chart 3: Top 10 useful rules
    if not useful.empty:

        top = useful.head(10).iloc[::-1]

        labels = [
            re.sub(r" \(\d{4}\)", "", rule_name(r, 40))
            for _, r in top.iterrows()
        ]

        plt.figure(figsize=(11, 6))

        plt.barh(
            labels,
            top["lift"],
            color="#55A868"
        )

        plt.xlabel("Lift")
        plt.title("Top 10 useful rules (ranked by Lift)")
        plt.tight_layout()

        plt.savefig(
            os.path.join(VISUALIZATIONS_OUT, "3_top10_rules_by_lift.png"),
            dpi=150
        )
        plt.close()

        print("\n3) Charts saved: 3 PNG files in results/visualizations/")

    else:
        print("\nOnly 2 charts saved because there are no useful rules.")


def recommend(liked_movies, useful, how_many=3):
    """If a user liked these movies, which rules fire? Return best targets."""

    liked = set(liked_movies)
    hits = []

    for _, r in useful.iterrows():

        left = {
            m.strip()
            for m in r["antecedents"].split(" | ")
        }

        if left <= liked and r["consequents"] not in liked:
            hits.append(r)

    out = pd.DataFrame(hits)

    if out.empty:
        return out

    out = (
        out.sort_values("lift", ascending=False)
        .drop_duplicates("consequents")
    )

    return out.head(how_many)


def examples(useful):

    examples_input = [
        ["Terminator 2: Judgment Day (1991)"],
        [
            "Raiders of the Lost Ark (1981)",
            "Terminator 2: Judgment Day (1991)"
        ],
        ["Aliens (1986)"],
        [
            "Indiana Jones and the Last Crusade (1989)",
            "Star Wars (1977)"
        ],
    ]

    lines = [
        "# Recommendation examples\n",
        "Each example imagines a user who liked the movies listed, and uses "
        "the useful rules to suggest what to recommend next.\n"
    ]

    print("\n4) Recommendation examples:")

    for i, liked in enumerate(examples_input, 1):

        recs = recommend(liked, useful)

        lines.append(f"## Example {i}\n")
        lines.append(
            "User liked: " + ", ".join(f"**{m}**" for m in liked) + "\n"
        )

        print(f"   User liked: {', '.join(liked)}")

        if recs.empty:
            lines.append("No useful rule applies to this user.\n")
            print("      (no rule applies)")
            continue

        lines.append("| Recommend | Confidence | Lift |")
        lines.append("|---|---|---|")

        for _, r in recs.iterrows():

            lines.append(
                f"| {r['consequents']} | "
                f"{r['confidence']:.0%} | {r['lift']:.2f} |"
            )

            print(
                f"      -> {r['consequents']} "
                f"(confidence {r['confidence']:.0%}, "
                f"lift {r['lift']:.2f})"
            )

        lines.append("")

    return "\n".join(lines)


def write_report(rules, useful, example_text):

    best = useful.iloc[0]

    lines = [
        "# Interpretation\n",
        "## What the three measures mean\n",
        "- **Support**: share of users who liked ALL movies in the rule "
        "(how common the pattern is).",
        "- **Confidence**: among users who liked the left side, the share "
        "who also liked the right side (how reliable the rule is).",
        "- **Lift**: confidence divided by how popular the right-side movie "
        "is on its own. Lift above 1 means a real link, 1 means no link. "
        "Lift is the fairest measure because it ignores simple popularity.\n",

        "## Interpretation of the best rule\n",
        f"**{rule_name(best, 80)}**\n",
        f"- Support {best['support']:.1%}: this share of users liked all "
        "of these movies.",
        f"- Confidence {best['confidence']:.0%}: of users who liked the "
        "left side, this share also liked the right-side movie.",
        f"- Lift {best['lift']:.2f}: these users are "
        f"{best['lift']:.1f} times more likely to like the right-side "
        "movie than a random user.\n",

        "## Main findings\n",
        "- The strongest links are **sequels** (Terminator and "
        "Terminator 2, Alien and Aliens). People who like one part "
        "tend to like the other.",
        "- Many strong rules point to **The Empire Strikes Back**: "
        "users who like other adventure / sci-fi classics are very "
        "likely to like it too.",
        "- Rules ending in a very popular movie (like Star Wars) have "
        "high confidence mostly because everyone likes that movie. "
        "Lift shows this, so lift should be used to judge them.",
        "- The rules use only a small set of very popular movies, so "
        "they cannot recommend rare movies.",
    ]

    with open(
        os.path.join(OUT, "interpretation.md"),
        "w",
        encoding="utf-8"
    ) as f:
        f.write("\n".join(lines))

    with open(
        os.path.join(OUT, "recommendation_examples.md"),
        "w",
        encoding="utf-8"
    ) as f:
        f.write(example_text)

    print("\n5) Saved: interpretation.md and recommendation_examples.md")


# Main function for Member 8
def evaluation():

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(VISUALIZATIONS_OUT, exist_ok=True)

    print("\nLoading Association Rules...")

    if not os.path.exists(RULES_FILE):
        print("Error: association_rules.csv was not found!")
        return

    rules = pd.read_csv(RULES_FILE)

    if rules.empty:
        print("Error: No association rules found!")
        return

    print("Total Rules:", len(rules))

    print("\n--- Evaluation ---")
    summary = evaluate(rules)

    print("\n--- Filtering and Ranking ---")
    useful = filter_and_rank(rules)

    print("\n--- Creating Visualizations ---")
    make_charts(rules, useful)

    if useful.empty:
        print("\nNo useful rules found with the current thresholds.")
        print("Try reducing MIN_SUPPORT, MIN_CONFIDENCE or MIN_LIFT.")
        return

    print("\n--- Recommendation Examples ---")
    example_text = examples(useful)

    print("\n--- Generating Reports ---")
    write_report(rules, useful, example_text)

    print("\nEvaluation Summary:")
    print(summary)

    print("\nUseful Rules:")
    print(
        useful[["rule", "support", "confidence", "lift"]]
        .head(10)
        .to_string(index=False)
    )

    print("\nAll Member 8 outputs saved successfully!")
    print("Output folder:", OUT)


if __name__ == "__main__":
    evaluation()
