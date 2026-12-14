
import json

from src.association_algorithms import apriori, fpgrowth


TRANSACTIONS_PATH = "results/transactions.json"
SUPPORT_VALUES = [0.20, 0.15, 0.10, 0.07]
MAX_LEN = 3
TOLERANCE = 1e-12


def load_transactions():
    with open(TRANSACTIONS_PATH, "r", encoding="utf-8") as file:
        transactions_data = json.load(file)

    transactions = [
        item["movies"]
        for item in transactions_data
    ]

    return transactions


def verify_algorithms():
    transactions = load_transactions()

    print("Apriori vs FP-Growth Verification")
    print("Number of transactions:", len(transactions))
    print("Maximum itemset length:", MAX_LEN)

    all_passed = True

    for min_support in SUPPORT_VALUES:
        apriori_result = apriori(
            transactions,
            min_support=min_support,
            max_len=MAX_LEN
        )

        fpgrowth_result = fpgrowth(
            transactions,
            min_support=min_support,
            max_len=MAX_LEN
        )

        apriori_itemsets = set(apriori_result.keys())
        fpgrowth_itemsets = set(fpgrowth_result.keys())

        only_apriori = apriori_itemsets - fpgrowth_itemsets
        only_fpgrowth = fpgrowth_itemsets - apriori_itemsets

        common_itemsets = apriori_itemsets & fpgrowth_itemsets

        support_mismatches = [
            itemset
            for itemset in common_itemsets
            if abs(
                apriori_result[itemset]
                - fpgrowth_result[itemset]
            ) > TOLERANCE
        ]

        print(f"\nMinimum support: {min_support}")
        print("Apriori itemsets:", len(apriori_itemsets))
        print("FP-Growth itemsets:", len(fpgrowth_itemsets))
        print("Only in Apriori:", len(only_apriori))
        print("Only in FP-Growth:", len(only_fpgrowth))
        print("Support mismatches:", len(support_mismatches))

        if (
            not only_apriori
            and not only_fpgrowth
            and not support_mismatches
        ):
            print("Result: PASS - Both algorithms match.")
        else:
            all_passed = False
            print("Result: CHECK - Differences were found.")

            if only_apriori:
                print("Examples only in Apriori:")
                for itemset in list(only_apriori)[:5]:
                    print(" ", itemset)

            if only_fpgrowth:
                print("Examples only in FP-Growth:")
                for itemset in list(only_fpgrowth)[:5]:
                    print(" ", itemset)

            if support_mismatches:
                print("Examples of support mismatches:")
                for itemset in support_mismatches[:5]:
                    print(
                        " ",
                        itemset,
                        "Apriori =", apriori_result[itemset],
                        "FP-Growth =", fpgrowth_result[itemset]
                    )

    print("\nOverall result:",
          "PASS - All tests matched."
          if all_passed
          else "CHECK - Some tests found differences.")


if __name__ == "__main__":
    verify_algorithms()


