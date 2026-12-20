import pandas as pd
from pathlib import Path

project_folder = Path(__file__).resolve().parent
input_folder = project_folder / "input"
output_folder = project_folder / "output"


tables = []

for file_path in input_folder.glob("*.csv"):
    try:
        table = pd.read_csv(file_path, sep=";")
    except pd.errors.EmptyDataError:
        print("Пустой файл:", file_path.name)
        continue

    if "amount" not in table.columns or "store_id" not in table.columns:
        print("Отсутствуют обязательные столбцы:", file_path.name)
        continue

    table["amount"] = pd.to_numeric(table["amount"], errors="coerce")

    if table["amount"].isna().any():
        print("Некорректная сумма покупки:", file_path.name)
        continue

    table["source_file"] = file_path.name
    tables.append(table)

if len(tables) == 0:
    print("Нет подходящих таблиц для объединения")
else:
    all_purchases = pd.concat(tables, ignore_index=True)
    file_report = (
        all_purchases.groupby("source_file", as_index=False).agg(
            receipt_count=("amount", "count"),
            revenue=("amount","sum"),
            average_check=("amount", "mean")
        )
    )
    print(file_report)

    file_report.to_csv(
    output_folder / "file_report.csv",
    index=False,
    sep=";",
    encoding="utf-8-sig"
)