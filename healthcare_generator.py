
import pandas as pd
import numpy as np
from sdv.metadata import Metadata
from sdv.single_table import GaussianCopulaSynthesizer

# 1. Create fictional healthcare training data
training_data = pd.DataFrame({
    "age": [5, 12, 24, 31, 8, 45, 19, 27, 36, 14, 52, 3],
    "sex": [
        "Female", "Male", "Female", "Male",
        "Female", "Male", "Female", "Male",
        "Female", "Male", "Female", "Male"
    ],
    "lga": [
        "Ikeduru", "Owerri", "Ikeduru", "Mbaitoli",
        "Owerri", "Ikeduru", "Mbaitoli", "Owerri",
        "Ikeduru", "Mbaitoli", "Owerri", "Ikeduru"
    ],
    "month": [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ],
    "fever": [
        "Yes", "Yes", "No", "Yes", "Yes", "No",
        "Yes", "No", "Yes", "Yes", "No", "Yes"
    ],
    "malaria_test": [
        "Positive", "Positive", "Negative", "Positive",
        "Positive", "Negative", "Positive", "Negative",
        "Positive", "Positive", "Negative", "Positive"
    ],
    "bed_net_use": [
        "Yes", "No", "Yes", "Yes", "No", "Yes",
        "Yes", "No", "Yes", "No", "Yes", "Yes"
    ]
})

# 2. Detect metadata
metadata = Metadata.detect_from_dataframes({
    "healthcare": training_data
})

# Save metadata
metadata.save_to_json("healthcare_metadata.json")

# 3. Train synthesizer
synthesizer = GaussianCopulaSynthesizer(metadata)
synthesizer.fit({"healthcare": training_data})

# 4. Generate 50 synthetic records
synthetic_data = synthesizer.sample(num_rows=50)
synthetic_data = synthetic_data["healthcare"]

# 5. Enforce realistic age values
rng = np.random.default_rng(42)

synthetic_data["age"] = rng.choice(
    training_data["age"].to_numpy(),
    size=50,
    replace=True
)

synthetic_data["age"] = synthetic_data["age"].astype(int)

# 6. Save dataset
synthetic_data.to_csv(
    "synthetic_malaria_data.csv",
    index=False
)

# 7. Display results
print("\nSUCCESS! Synthetic healthcare data generated.")

print("\nFirst 10 records:")
print(synthetic_data.head(10))

print("\nDATA VALIDATION")
print("Total records:", len(synthetic_data))
print("Minimum age:", synthetic_data["age"].min())
print("Maximum age:", synthetic_data["age"].max())
print("Missing values:", synthetic_data.isnull().sum().sum())

print("\nSaved as: synthetic_malaria_data.csv")
