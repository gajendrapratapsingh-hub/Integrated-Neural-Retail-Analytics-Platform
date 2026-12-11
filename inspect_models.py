import joblib
from pathlib import Path

MODEL_DIR = Path(__file__).resolve().parent / "models"

for file in MODEL_DIR.glob("*.pkl"):

    print("\n" + "=" * 50)
    print("MODEL:", file.name)
    print("=" * 50)

    try:
        model = joblib.load(file)

        print("Model Type:", type(model))
        print("Model Details:", model)

        if hasattr(model, "get_params"):
            print("Parameters:", model.get_params())

    except Exception as e:
        print("Error:", e)

print("\nAll model inspections completed!")