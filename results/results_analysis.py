
import pandas as pd
import matplotlib.pyplot as plt

data = {
    "Heuristic": [
        "H1 - Basic Pattern",
        "H2 - Center Preference",
        "H3 - Threat-Based",
        "H4 - Strategic Combined"
    ],
    "Total Wins": [50, 150, 100, 150]
}

df = pd.DataFrame(data)

print("\nOVERALL HEURISTIC PERFORMANCE")
print(df.to_string(index=False))

df.to_csv(
    "results/overall_performance.csv",
    index=False
)

plt.figure(figsize=(9, 5))
plt.bar(df["Heuristic"], df["Total Wins"])
plt.title("Overall AI Heuristic Performance")
plt.xlabel("Heuristic")
plt.ylabel("Total Wins")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig("results/heuristic_comparison.png")
plt.show()

print("\nAnalysis files saved successfully!")
