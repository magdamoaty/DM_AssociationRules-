# Interpretation

## What the three measures mean

- **Support**: share of users who liked ALL movies in the rule (how common the pattern is).
- **Confidence**: among users who liked the left side, the share who also liked the right side (how reliable the rule is).
- **Lift**: confidence divided by how popular the right-side movie is on its own. Lift above 1 means a real link, 1 means no link. Lift is the fairest measure because it ignores simple popularity.

## Interpretation of the best rule

**Raiders of the Lost Ark (1981) + Terminator 2: Judgment Day (1991)  ->  Terminator, The (1984)**

- Support 15.6%: this share of users liked all of these movies.
- Confidence 80%: of users who liked the left side, this share also liked the right-side movie.
- Lift 3.49: these users are 3.5 times more likely to like the right-side movie than a random user.

## Main findings

- The strongest links are **sequels** (Terminator and Terminator 2, Alien and Aliens). People who like one part tend to like the other.
- Many strong rules point to **The Empire Strikes Back**: users who like other adventure / sci-fi classics are very likely to like it too.
- Rules ending in a very popular movie (like Star Wars) have high confidence mostly because everyone likes that movie. Lift shows this, so lift should be used to judge them.
- The rules use only a small set of very popular movies, so they cannot recommend rare movies.