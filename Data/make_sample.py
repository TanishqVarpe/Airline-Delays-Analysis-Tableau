import pandas as pd

chunks = pd.read_csv(
    "flights.csv",
    chunksize=500_000,
    dtype={"ORIGIN_AIRPORT": str, "DESTINATION_AIRPORT": str},
)
sample = pd.concat(c.sample(frac=0.08, random_state=42) for c in chunks)
sample.to_csv("flights_sample.csv", index=False)

print("Rows in sample:", len(sample))
bad = sample[sample["ORIGIN_AIRPORT"].str.len() != 3]
print("Rows with numeric (non-IATA) origin codes:", len(bad))
print(bad["MONTH"].value_counts().sort_index())