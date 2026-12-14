
import pandas as pd
import json
import os
import matplotlib.pyplot as plt
from collections import Counter


def data_preparation():

    DATA_PATH = "dataset/ml-100k/ml-100k/"

    ratings = pd.read_csv(
        DATA_PATH + "u.data",
        sep="\t",
        names=["user_id", "movie_id", "rating", "timestamp"]
    )

    users = pd.read_csv(
        DATA_PATH + "u.user",
        sep="|",
        names=["user_id", "age", "gender", "occupation", "zip_code"]
    )

    movie_columns = [
        "movie_id", "title", "release_date",
        "video_release_date", "imdb_url",
        "unknown", "Action", "Adventure",
        "Animation", "Children", "Comedy",
        "Crime", "Documentary", "Drama",
        "Fantasy", "Film-Noir", "Horror",
        "Musical", "Mystery", "Romance",
        "Sci-Fi", "Thriller", "War", "Western"
    ]

    movies = pd.read_csv(
        DATA_PATH + "u.item",
        sep="|",
        encoding="latin-1",
        names=movie_columns
    )

    # Merge Datasets
    df = ratings.merge(users, on="user_id")
    df = df.merge(movies, on="movie_id")

    # Check duplicate rows before cleaning
    duplicates_before = df.duplicated().sum()
    print("Duplicate rows before cleaning:", duplicates_before)

    # Remove duplicate rows
    df = df.drop_duplicates()

    print("Dataset shape after removing duplicates:", df.shape)

    # Check missing values before cleaning
    print("\nMissing Values Before Cleaning:")
    print(df.isnull().sum())

    # Data Cleaning: remove unnecessary columns
    df = df.drop(columns=[
        "video_release_date",
        "imdb_url",
        "zip_code"
    ])

    # Handle missing release dates
    df["release_date"] = df["release_date"].fillna("Unknown")

    # Check missing values after cleaning
    print("\nMissing Values After Cleaning:")
    print(df.isnull().sum())

    print(
        "\nTotal Missing Values After Cleaning:",
        df.isnull().sum().sum()
    )

    print("Final Dataset Shape:", df.shape)

    # Use the entire dataset
    df = df.copy()

    # Save the prepared dataset
    os.makedirs("dataset", exist_ok=True)

    df.to_csv(
        "dataset/cleaned_movies.csv",
        index=False
    )

    # Transaction Generation
    # Remove rows that do not represent a real movie
    real_movies = df[
        df["title"] != "unknown"
    ].copy()

    # Select movies rated 4 or 5
    liked_movies = real_movies[
        real_movies["rating"] >= 4
    ]

    # Group liked movies by user
    transactions = liked_movies.groupby("user_id")["title"].apply(
        lambda x: sorted(set(x))
    )

    # Convert transactions to a structured format
    transactions_data = [
        {
            "user_id": int(user_id),
            "movies": movie_list
        }
        for user_id, movie_list in transactions.items()
        if len(movie_list) > 0
    ]

    # Convert transactions to a list for Apriori and FP-Growth
    transactions_list = [
        item["movies"] for item in transactions_data
    ]

    print("\nLiked Movies Shape:", liked_movies.shape)
    print("Number of Transactions:", len(transactions_list))

    # Transaction Analysis
    transaction_sizes = [
        len(transaction)
        for transaction in transactions_list
    ]

    if transaction_sizes:
        print(
            "\nAverage Movies per Transaction:",
            round(sum(transaction_sizes) / len(transaction_sizes), 2)
        )

        print("Minimum Movies:", min(transaction_sizes))
        print("Maximum Movies:", max(transaction_sizes))

        print("\nTransaction Statistics:")
        print(pd.Series(transaction_sizes).describe())
    else:
        print("\nNo transactions were generated.")

    # Most Liked Movies
    movie_counts = Counter(
        movie
        for transaction in transactions_list
        for movie in transaction
    )

    print("Top 10 Most Liked Movies:")
    for movie, count in movie_counts.most_common(10):
        print(movie, ":", count)

    # Save Transactions as JSON
    os.makedirs("results", exist_ok=True)

    with open(
        "results/transactions.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            transactions_data,
            file,
            ensure_ascii=False,
            indent=4
        )

    # Data Visualization (EDA)
    os.makedirs("results/visualizations", exist_ok=True)

    VISUALS_PATH = "results/visualizations/"

    # 1. Rating Distribution
    rating_counts = df["rating"].value_counts().sort_index()

    plt.figure(figsize=(8, 5))
    plt.bar(rating_counts.index, rating_counts.values)
    plt.title("Rating Distribution")
    plt.xlabel("Rating")
    plt.ylabel("Number of Ratings")
    plt.xticks([1, 2, 3, 4, 5])
    plt.tight_layout()
    plt.savefig(VISUALS_PATH + "rating_distribution.png")
    plt.close()

    # 2. Top 10 Most Rated Movies
    top_rated = (
        df["title"]
        .value_counts()
        .head(10)
        .sort_values()
    )

    plt.figure(figsize=(10, 6))
    plt.barh(top_rated.index, top_rated.values)
    plt.title("Top 10 Most Rated Movies")
    plt.xlabel("Number of Ratings")
    plt.ylabel("Movie")
    plt.tight_layout()
    plt.savefig(VISUALS_PATH + "top_10_most_rated_movies.png")
    plt.close()

    # 3. Top 10 Most Liked Movies
    top_liked = (
        liked_movies["title"]
        .value_counts()
        .head(10)
        .sort_values()
    )

    plt.figure(figsize=(10, 6))
    plt.barh(top_liked.index, top_liked.values)
    plt.title("Top 10 Most Liked Movies (Rating >= 4)")
    plt.xlabel("Number of Likes")
    plt.ylabel("Movie")
    plt.tight_layout()
    plt.savefig(VISUALS_PATH + "top_10_most_liked_movies.png")
    plt.close()

    # 4. Transaction Size Distribution
    plt.figure(figsize=(8, 5))
    plt.hist(transaction_sizes, bins=20, edgecolor="black")
    plt.title("Transaction Size Distribution")
    plt.xlabel("Number of Liked Movies per User")
    plt.ylabel("Number of Users")
    plt.tight_layout()
    plt.savefig(VISUALS_PATH + "transaction_size_distribution.png")
    plt.close()

    # 5. Genre Distribution Among Liked Movies
    genre_columns = [
        "Action", "Adventure", "Animation", "Children",
        "Comedy", "Crime", "Documentary", "Drama",
        "Fantasy", "Film-Noir", "Horror", "Musical",
        "Mystery", "Romance", "Sci-Fi", "Thriller",
        "War", "Western"
    ]

    genre_counts = liked_movies[genre_columns].sum().sort_values()

    plt.figure(figsize=(10, 7))
    plt.barh(genre_counts.index, genre_counts.values)
    plt.title("Genre Distribution Among Liked Movies")
    plt.xlabel("Number of Liked Ratings")
    plt.ylabel("Genre")
    plt.tight_layout()
    plt.savefig(VISUALS_PATH + "genre_distribution.png")
    plt.close()

    print("\nTransaction Validation")

    print(
        "Unique users in liked_movies:",
        liked_movies["user_id"].nunique()
    )

    print(
        "Transactions generated:",
        len(transactions_list)
    )

    print(
        "Users with no liked movies:",
        df["user_id"].nunique() - liked_movies["user_id"].nunique()
    )

    
    return df, transactions_list, transactions_data


if __name__ == "__main__":
    data_preparation()
