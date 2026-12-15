
from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def export_csv(df, filename):
    path = OUTPUT_DIR / filename
    df.to_csv(path, index=False)
    return path
