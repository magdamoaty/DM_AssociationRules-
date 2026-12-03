
import pandas as pd
import json
import os
from collections import Counter

# ==========================================
# Dataset Path
# ==========================================

DATA_PATH = "dataset/ml-100k/ml-100k/"


# ==========================================
# 1. Read Ratings
# ==========================================

ratings = pd.read_csv(
    DATA_PATH + "u.data",
    sep="\t",
    names=["user_id", "movie_id", "rating", "timestamp"]
)


# ==========================================
# 2. Read Users
# ==========================================

users = pd.read_csv(
    DATA_PATH + "u.user",
    sep="|",
    names=["user_id", "age", "gender", "occupation", "zip_code"]
)


# ==========================================
# 3. Read Movies
# ==========================================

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


# ==========================================
# 4. Display Original Datasets
# ==========================================

print("Ratings Shape:", ratings.shape)
print("Users Shape:", users.shape)
print("Movies Shape:", movies.shape)


# ==========================================
# 5. Merge Datasets
# ==========================================

df = ratings.merge(users, on="user_id")
df = df.merge(movies, on="movie_id")

print("\nMerged Dataset Shape:", df.shape)


# ==========================================
# 6. Display First Rows
# ==========================================

print("\nFirst 5 Rows:")
print(df.head())


# ==========================================
# 7. Dataset Information
# ==========================================

print("\nDataset Information:")
df.info()


# ==========================================
# 8. Check Missing Values
# ==========================================

print("\nMissing Values:")
print(df.isnull().sum())


# ==========================================
# 9. Check Duplicates
# ==========================================

print("\nDuplicate Rows:", df.duplicated().sum())


# ==========================================
# Data Cleaning
# ==========================================

# Remove unnecessary columns
df = df.drop(columns=[
    "video_release_date",
    "imdb_url",
    "zip_code"
])

# Handle missing release dates
df["release_date"] = df["release_date"].fillna("Unknown")

# Check missing values after cleaning
print("\nMissing Values After Cleaning:")
print(df.isnull().sum().sum())


# ==========================================
# Sampling
# ==========================================

# Select 30,000 records
sampled_df = df.sample(
    n=30000,
    random_state=42
)

print("\nSampled Dataset Shape:", sampled_df.shape)

# Save the prepared dataset
os.makedirs("dataset", exist_ok=True)

sampled_df.to_csv(
    "dataset/cleaned_movies.csv",
    index=False
)

print("\nCleaned dataset saved successfully!")


# ==========================================
# Transaction Generation
# ==========================================

# Remove rows that do not represent a real movie
sampled_df = sampled_df[
    sampled_df["title"] != "unknown"
].copy()

# Select movies rated 4 or 5
liked_movies = sampled_df[
    sampled_df["rating"] >= 4
]

# Group liked movies by user
transactions = liked_movies.groupby("user_id")["title"].apply(
    lambda x: sorted(set(x))
)

# Convert transactions to a list
transactions_list = transactions.tolist()

# Remove empty transactions
transactions_list = [
    transaction for transaction in transactions_list
    if len(transaction) > 0
]

print("\nLiked Movies Shape:", liked_movies.shape)
print("Number of Transactions:", len(transactions_list))


# ==========================================
# Transaction Analysis
# ==========================================

transaction_sizes = [
    len(transaction)
    for transaction in transactions_list
]

print("\nAverage Movies per Transaction:",
      round(sum(transaction_sizes) / len(transaction_sizes), 2))

print("Minimum Movies:", min(transaction_sizes))
print("Maximum Movies:", max(transaction_sizes))

print("\nTransaction Statistics:")
print(pd.Series(transaction_sizes).describe())


# ==========================================
# Most Liked Movies
# ==========================================

movie_counts = Counter(
    movie
    for transaction in transactions_list
    for movie in transaction
)

print("\nTop 10 Most Liked Movies:")

for movie, count in movie_counts.most_common(10):
    print(movie, ":", count)


# ==========================================
# Save Transactions as JSON
# ==========================================

transactions_data = [
    {
        "user_id": int(user_id),
        "movies": movies
    }
    for user_id, movies in zip(
        transactions.index,
        transactions.tolist()
    )
]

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

print("\nTransactions saved successfully!")
print("File location: results/transactions.json")


# ==========================================
# Data Visualization (EDA)
# ==========================================

import matplotlib.pyplot as plt

# Create folder for visualizations
os.makedirs("results/visualizations", exist_ok=True)

VISUALS_PATH = "results/visualizations/"


# ------------------------------------------
# 1. Rating Distribution
# ------------------------------------------

rating_counts = sampled_df["rating"].value_counts().sort_index()

plt.figure(figsize=(8, 5))
plt.bar(rating_counts.index, rating_counts.values)

plt.title("Rating Distribution")
plt.xlabel("Rating")
plt.ylabel("Number of Ratings")
plt.xticks([1, 2, 3, 4, 5])

plt.tight_layout()
plt.savefig(VISUALS_PATH + "rating_distribution.png")
plt.close()


# ------------------------------------------
# 2. Top 10 Most Rated Movies
# ------------------------------------------

top_rated = (
    sampled_df["title"]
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


# ------------------------------------------
# 3. Top 10 Most Liked Movies
# ------------------------------------------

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


# ------------------------------------------
# 4. Transaction Size Distribution
# ------------------------------------------

plt.figure(figsize=(8, 5))
plt.hist(transaction_sizes, bins=20, edgecolor="black")

plt.title("Transaction Size Distribution")
plt.xlabel("Number of Liked Movies per User")
plt.ylabel("Number of Users")

plt.tight_layout()
plt.savefig(VISUALS_PATH + "transaction_size_distribution.png")
plt.close()


# ------------------------------------------
# 5. Genre Distribution Among Liked Movies
# ------------------------------------------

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


print("\nAll visualizations saved successfully!")
print("Visualization folder:", VISUALS_PATH)
