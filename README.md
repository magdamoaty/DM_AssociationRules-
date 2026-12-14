# Movie Recommendation Using Association Rules

## 1. Project Overview

This project uses Association Rule Mining to discover relationships between movies liked by users and generate movie recommendation examples.

The project uses the MovieLens 100K dataset.

## 2. Project Workflow

The project consists of three main stages:

### Member 6 – Data Preparation and EDA

- Load and merge ratings, user, and movie data.
- Check missing values and remove duplicate rows.
- Prepare the dataset and save it as `dataset/cleaned_movies.csv`.
- Define liked movies using a rating threshold of 4 or higher.
- Group liked movies by user to create transactions.
- Save transactions in `results/transactions.json`.
- Generate exploratory data analysis (EDA) visualizations.

### Member 7 – Frequent Itemsets and Rule Generation

- Implement Apriori and FP-Growth.
- Generate frequent itemsets.
- Generate association rules.
- Experiment with minimum support and confidence thresholds.
- Save frequent itemsets, rules, and experiment results.

### Member 8 – Evaluation and Visualization

- Evaluate rules using support, confidence, and lift.
- Filter and rank useful rules.
- Interpret association patterns.
- Generate visualizations.
- Provide movie recommendation examples.

## 3. Dataset

The source dataset is stored in:

`dataset/ml-100k/ml-100k/`
dataset source = https://grouplens.org/datasets/movielens/

The project uses these files:

- `u.data`: user ratings and timestamps.
- `u.user`: user demographic information.
- `u.item`: movie information and genre indicators.

## 4. Requirements

Install the required Python libraries using:

```bash
python -m pip install -r requirements.txt
```

## 5. How to Run

Run the project from the root directory, where `main.py` is located:

```bash
python main.py
```

The program runs data preparation and EDA first, followed by frequent itemset and rule generation, then evaluation and visualization.

## 6. Main Output Files

- `dataset/cleaned_movies.csv`: prepared dataset.
- `results/transactions.json`: user movie transactions.
- `results/frequent_itemsets.csv`: frequent itemsets.
- `results/association_rules.csv`: generated association rules.
- `results/threshold_experiment.csv`: threshold experiment results.
- `results/algorithm_comparison.csv`: algorithm comparison results.
- `results/ranked_useful_rules.csv`: ranked rules selected for evaluation.
- `results/evaluation_summary.csv`: evaluation metrics summary.
- `results/recommendation_examples.md`: recommendation examples.
- `results/visualizations/`: EDA and evaluation plots.

## 7. Evaluation Metrics

- **Support:** The proportion of transactions containing an itemset.
- **Confidence:** The proportion of transactions containing the antecedent that also contain the consequent.
- **Lift:** Measures the strength of the association relative to the consequent's popularity.

A lift greater than 1 indicates a positive association.

## 8. Important Note

Generated results depend on the dataset, algorithm implementation, and selected thresholds. The output files should be regenerated and checked by running the complete project before submission.
