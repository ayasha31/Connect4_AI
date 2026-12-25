
import csv
import os

from ai_vs_ai import run_match


# =========================================================
# EXPERIMENT SETTINGS
# =========================================================

GAMES_PER_MATCHUP = 100

matchups = [
    (1, 2),
    (1, 3),
    (1, 4),
    (2, 3),
    (2, 4),
    (3, 4)
]

heuristic_names = {
    1: "Basic Pattern Evaluation",
    2: "Center Preference",
    3: "Threat-Based",
    4: "Strategic Combined"
}


# =========================================================
# RESULTS DIRECTORY
# =========================================================

os.makedirs("results", exist_ok=True)

file_path = "results/experiment_results.csv"


# =========================================================
# RUN EXPERIMENTS
# =========================================================

total_games = 0
total_wins = {1: 0, 2: 0, 3: 0, 4: 0}
total_draws = 0

print("\n" + "=" * 55)
print("       CONNECT FOUR AI - HEURISTIC EXPERIMENT")
print("=" * 55)

print(f"Games per matchup: {GAMES_PER_MATCHUP}")
print(f"Total matchups: {len(matchups)}")
print(f"Total planned games: {len(matchups) * GAMES_PER_MATCHUP}")


with open(file_path, "w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Heuristic 1",
        "Heuristic 2",
        "Games",
        "H1 Wins",
        "H2 Wins",
        "Draws",
        "H1 Win Rate (%)",
        "H2 Win Rate (%)",
        "Draw Rate (%)"
    ])

    for h1, h2 in matchups:

        print("\n" + "-" * 45)

        print(
            f"Running H{h1} vs H{h2}..."
        )

        wins_1, wins_2, draws = run_match(
            h1,
            h2,
            GAMES_PER_MATCHUP
        )

        # Calculate percentages
        h1_rate = (wins_1 / GAMES_PER_MATCHUP) * 100
        h2_rate = (wins_2 / GAMES_PER_MATCHUP) * 100
        draw_rate = (draws / GAMES_PER_MATCHUP) * 100

        # Save CSV row
        writer.writerow([
            heuristic_names[h1],
            heuristic_names[h2],
            GAMES_PER_MATCHUP,
            wins_1,
            wins_2,
            draws,
            round(h1_rate, 2),
            round(h2_rate, 2),
            round(draw_rate, 2)
        ])

        # Update overall statistics
        total_wins[h1] += wins_1
        total_wins[h2] += wins_2
        total_draws += draws

        total_games += GAMES_PER_MATCHUP

        # Display matchup results
        print(f"H{h1} wins: {wins_1}")
        print(f"H{h2} wins: {wins_2}")
        print(f"Draws: {draws}")

        print(f"H{h1} win rate: {h1_rate:.2f}%")
        print(f"H{h2} win rate: {h2_rate:.2f}%")
        print(f"Draw rate: {draw_rate:.2f}%")


# =========================================================
# FINAL SUMMARY
# =========================================================

print("\n" + "=" * 55)
print("              EXPERIMENT COMPLETED")
print("=" * 55)

print(f"Total games played: {total_games}")
print(f"Total draws: {total_draws}")

print("\nHeuristic win totals:")

for heuristic_id, wins in total_wins.items():

    print(
        f"H{heuristic_id} - "
        f"{heuristic_names[heuristic_id]}: {wins} wins"
    )

print("\nResults saved to:", file_path)

print("=" * 55)
