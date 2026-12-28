import json
from pathlib import Path

import pdfplumber

source = Path("data/VBL600/chunks.jsonl")
output_dir = Path("data/VBLALLTABLES")
output_dir.mkdir(parents=True, exist_ok=True)

def clean(value):
    return " ".join((value or "").split())

chunks = [json.loads(line) for line in source.open(encoding="utf-8")]
original_count = len(chunks)
table_count = 0

with pdfplumber.open("data/VBL_AR.pdf") as pdf:
    for page_number, page in enumerate(pdf.pages, start=1):
        for table_number, table in enumerate(page.extract_tables()):
            if len(table) < 2:
                continue

            # Treat the first row as column headings.
            headers = [clean(cell) for cell in table[0]]

            for row_number, row in enumerate(table[1:], start=1):
                cells = [clean(cell) for cell in row]

                if sum(bool(cell) for cell in cells) < 2:
                    continue

                fields = []
                for column, value in enumerate(cells):
                    if not value:
                        continue
                    heading = (
                        headers[column]
                        if column < len(headers) and headers[column]
                        else f"Column {column + 1}"
                    )
                    fields.append(f"{heading}: {value}")

                chunks.append({
                    "id": f"table_p{page_number}_t{table_number}_r{row_number}",
                    "page": page_number,
                    "text": (
                        f"VBL annual report 2025. PDF page {page_number}. "
                        + "; ".join(fields)
                    ),
                })
                table_count += 1

with (output_dir / "chunks.jsonl").open("w", encoding="utf-8") as file:
    for chunk in chunks:
        file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

print(f"Original chunks: {original_count}")
print(f"Table-row chunks added: {table_count}")
print(f"Total chunks: {len(chunks)}")