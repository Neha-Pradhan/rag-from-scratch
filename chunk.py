import json
from pathlib import Path

SECTIONS = ["Overview", "Specifications", "Fitting and care"]
SKIP = ("Zentrova Tires (fictional", "<!-- image")  # page footer and image markers

chunks = []

for path in sorted(Path("output").glob("*.md")):
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    tire = lines[0].strip("# ")  # the first line is the tire name

    # Collect the lines under each section heading
    sections = {name: [] for name in SECTIONS}
    current = "Overview"
    for line in lines[1:]:
        heading = line.strip("# ")
        if heading in SECTIONS:
            current = heading
        elif not line.startswith(SKIP):
            sections[current].append(line)

    # One section = one chunk, with the tire name inside the text
    for section, body in sections.items():
        chunks.append({
            "text": f"{tire}, {section}\n\n" + "\n".join(body).strip(),
            "metadata": {"tire": tire, "section": section, "source": path.name},
        })

Path("chunks.json").write_text(json.dumps(chunks, indent=2), encoding="utf-8")

print(f"{len(chunks)} chunks saved\n")
for chunk in chunks:
    print(chunk["metadata"], "|", len(chunk["text"]), "characters")

print("\n--- Example ---")
print(next(c["text"] for c in chunks if c["metadata"]["section"] == "Specifications"))