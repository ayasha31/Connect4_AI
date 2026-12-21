
import csv
import os
from ai_vs_ai import run_match

matchups = [
    (1, 2), (1, 3), (1, 4),
    (2, 3), (2, 4), (3, 4)
]

heuristic_names = {
    1: "Basic Pattern Evaluation",
    2: "Center Preference",
    3: "Threat-Based",
    4: "Strategic Combined"
}

os.makedirs("results", exist_ok=True)

file_path = "results/experiment_results.csv"

with open(file_path, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Heuristic 1",
        "Heuristic 2",
        "Games",
        "H1 Wins",
        "H2 Wins",
        "Draws",
        "H1 Win Rate (%)",
        "H2 Win Rate (%)"
    ])

    for h1, h2 in matchups:
        print(f"\nRunning H{h1} vs H{h2}...")

        wins_1, wins_2, draws = run_match(h1, h2, 100)

        writer.writerow([
            heuristic_names[h1],
            heuristic_names[h2],
            100,
            wins_1,
            wins_2,
            draws,
            wins_1,
            wins_2
        ])

        print(f"H{h1} wins: {wins_1}")
        print(f"H{h2} wins: {wins_2}")
        print(f"Draws: {draws}")

print("\nExperiment completed!")
print("Results saved to:", file_path)
