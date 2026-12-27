import json
from pathlib import Path

import pdfplumber

source = Path("data/VBL600/chunks.jsonl")
output_dir = Path("data/VBLTABLE")
output_dir.mkdir(parents=True, exist_ok=True)

chunks = [json.loads(line) for line in source.open(encoding="utf-8")]

# These are the two consolidated-statement PDF pages we want to inspect.
pages = {
    248: "Consolidated Balance Sheet",
    249: "Consolidated Statement of Profit and Loss",
}

with pdfplumber.open("data/VBL_AR.pdf") as pdf:
    for page_number, section in pages.items():
        tables = pdf.pages[page_number - 1].extract_tables()

        for table_number, table in enumerate(tables):
            if not table:
                continue

            for row_number, row in enumerate(table[1:], start=1):
                cells = [" ".join((cell or "").split()) for cell in row]

                # On these pages: label, note number, 2025 value, 2024 value.
                if len(cells) < 4 or not cells[0] or not cells[2]:
                    continue

                chunks.append({
                    "id": f"table_p{page_number}_t{table_number}_r{row_number}",
                    "page": page_number,
                    "text": (
                        f"VBL annual report 2025. {section}. "
                        f"{cells[0]}. 31 December 2025: {cells[2]} million rupees. "
                        f"31 December 2024: {cells[3]} million rupees."
                    ),
                })

with (output_dir / "chunks.jsonl").open("w", encoding="utf-8") as file:
    for chunk in chunks:
        file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

print(f"Saved {len(chunks)} chunks to {output_dir / 'chunks.jsonl'}")