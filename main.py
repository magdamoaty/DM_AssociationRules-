from src.evaluation import evaluation
from src.data_preparation import data_preparation
from src.frequent_itemsets import main as frequent_itemsets_and_rules


def main():
    print("=== Step 1: Data preparation & EDA (Member 6) ===")
    data_preparation()

    print("\n=== Step 2: Frequent itemsets & rules (Member 7) ===")
    frequent_itemsets_and_rules()

    print("\n=== Step 3: Evaluation & visualization (Member 8) ===")
    evaluation()



if __name__ == "__main__":
    main()
