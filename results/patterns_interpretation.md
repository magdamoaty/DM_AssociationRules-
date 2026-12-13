# Meaningful patterns found by the association rules

Settings: min support = 15%, min confidence = 60%. 339 rules from 942 users (a user's basket is the set of movies they liked).

How to read a rule `A -> C`:
- **Support**: share of all users who liked every movie in the rule.
- **Confidence**: among users who liked A, the share who also liked C.
- **Lift**: confidence divided by how popular C is on its own. Above 1 means A and C go together more than chance; the higher, the stronger the link.

## Pattern 1: Strongest association (highest lift)

**Raiders of the Lost Ark (1981) | Terminator 2: Judgment Day (1991)  ->  Terminator, The (1984)**

- Support 15.6%: about 147 of 942 users liked all of these movies.
- Confidence 80%: of the users who liked Raiders of the Lost Ark (1981) and Terminator 2: Judgment Day (1991), 80% also liked Terminator, The (1984).
- Lift 3.49: Terminator, The (1984) is liked by 23% of all users, but by 80% of those who liked Raiders of the Lost Ark (1981) and Terminator 2: Judgment Day (1991), so they are 3.5 times more likely to like it.
- Interpretation: users who like Raiders of the Lost Ark (1981) and Terminator 2: Judgment Day (1991) are a good audience to recommend Terminator, The (1984) to.

## Pattern 2: Most reliable rule (highest confidence)

**Alien (1979) | Return of the Jedi (1983)  ->  Star Wars (1977)**

- Support 15.1%: about 142 of 942 users liked all of these movies.
- Confidence 99%: of the users who liked Alien (1979) and Return of the Jedi (1983), 99% also liked Star Wars (1977).
- Lift 1.87: Star Wars (1977) is liked by 53% of all users, but by 99% of those who liked Alien (1979) and Return of the Jedi (1983), so they are 1.9 times more likely to like it.
- Interpretation: users who like Alien (1979) and Return of the Jedi (1983) are a good audience to recommend Star Wars (1977) to.
- Caution: Star Wars (1977) is popular on its own, so part of the high confidence comes from its popularity. The lift is the fairer number here.

## Pattern 3: Most common pattern (highest support)

**Star Wars (1977)  ->  Return of the Jedi (1983)**

- Support 37.0%: about 349 of 942 users liked all of these movies.
- Confidence 70%: of the users who liked Star Wars (1977), 70% also liked Return of the Jedi (1983).
- Lift 1.73: Return of the Jedi (1983) is liked by 40% of all users, but by 70% of those who liked Star Wars (1977), so they are 1.7 times more likely to like it.
- Interpretation: users who like Star Wars (1977) are a good audience to recommend Return of the Jedi (1983) to.
- Caution: Return of the Jedi (1983) is popular on its own, so part of the high confidence comes from its popularity. The lift is the fairer number here.

## Pattern 4: Rule built on two movies (highest lift)

**Princess Bride, The (1987) | Return of the Jedi (1983)  ->  Empire Strikes Back, The (1980)**

- Support 15.2%: about 143 of 942 users liked all of these movies.
- Confidence 88%: of the users who liked Princess Bride, The (1987) and Return of the Jedi (1983), 88% also liked Empire Strikes Back, The (1980).
- Lift 2.82: Empire Strikes Back, The (1980) is liked by 31% of all users, but by 88% of those who liked Princess Bride, The (1987) and Return of the Jedi (1983), so they are 2.8 times more likely to like it.
- Interpretation: users who like Princess Bride, The (1987) and Return of the Jedi (1983) are a good audience to recommend Empire Strikes Back, The (1980) to.

## Pattern 5: Best rule that is not about a blockbuster (target liked by under 40% of users)

**Terminator 2: Judgment Day (1991)  ->  Terminator, The (1984)**

- Support 17.1%: about 161 of 942 users liked all of these movies.
- Confidence 71%: of the users who liked Terminator 2: Judgment Day (1991), 71% also liked Terminator, The (1984).
- Lift 3.09: Terminator, The (1984) is liked by 23% of all users, but by 71% of those who liked Terminator 2: Judgment Day (1991), so they are 3.1 times more likely to like it.
- Interpretation: users who like Terminator 2: Judgment Day (1991) are a good audience to recommend Terminator, The (1984) to.

## Limits of these rules

- The rules use only 45 of 1433 movies, and 133 of 339 rules recommend a movie that 40%+ of users like. Most common targets: Star Wars (1977) (82), Raiders of the Lost Ark (1981) (66), Return of the Jedi (1983) (46).
- Raw rules: 425. After removing weak ones (lift < 1.5) 390, and after keeping only single-movie targets 339. Those 339 are the rules used everywhere else.
- Without the 10% users who like the most movies, the lift stays at 1.5 or more for 338 of 339 rules (100%), so the rules are not driven by heavy users.
- 206 rules recommend a movie that is not a blockbuster; they are in rules_not_blockbusters.csv.
