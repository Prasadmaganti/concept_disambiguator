import re

def clean_hindi_file(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    cleaned_lines = []

    for line in lines:
        stripped = line.strip()

        # 1. Skip metadata rows starting with % or containing $
        if stripped.startswith('%') or '$' in stripped:
            continue

        # 2. PROTECT SEGMENT IDs: Do NOT remove _1 from these lines
        if '<segment_id=' in line or '</segment_id>' in line:
            cleaned_lines.append(line.rstrip())
            continue

        # 3. Skip actual Hindi sentence lines (usually start with #)
        if stripped.startswith('#'):
            cleaned_lines.append(stripped)
            continue

        # --- Cleaning Logic for dictionary/word lines ---

        # 4. Remove bracketed comments or metadata like [ne_1] or [verb]
        # If you want to keep the word inside brackets but remove _1,
        # we handle brackets first.
        line = re.sub(r'\[(.*?)\]', r'\1', line)

        # 5. Remove everything from the first '[' to the end of the line (if any remain)
        line = re.sub(r'\[.*', '', line).rstrip()

        # 6. Handle the hyphen (-) logic for compounds:
        # Example: 'laga_1-wA_hE_1' -> 'laga_1'
        # (This keeps the primary root before the first hyphen)
        line = re.sub(r'^([^\s\-]+)-[^\s]+', r'\1', line)

        # 7. NOW remove _1 specifically from words, but NOT from segment IDs
        # (We already 'continued' above for segment IDs, so this is safe)
        line = line.replace('_1', '')

        # Final check: add if not empty or just whitespace
        if line.strip():
            cleaned_lines.append(line.rstrip())

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(cleaned_lines))

# Run the script
clean_hindi_file('/content/13.txt', '/content/clean.txt')
print("✅ Processing complete.")
print("✨ Segment IDs (and _1 within them) preserved.")
print("✨ Word tags cleaned (suffixes removed).")