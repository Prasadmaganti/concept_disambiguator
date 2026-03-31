import re

def extract_roots_formatted(input_path, output_path):
    output_lines = []

    with open(input_path, 'r', encoding='utf-8') as f:
        for line in f:
            clean_line = line.strip()

            # Skip empty lines
            if not clean_line:
                continue

            # 1. Keep segment opening/closing tags and original sentences
            if clean_line.startswith('<') or clean_line.startswith('#') or clean_line.startswith('</'):
                if clean_line.startswith('<segment_id') and output_lines:
                    output_lines.append("")
                output_lines.append(clean_line)
                continue

            # 2. Remove the entire row if it starts with '$'
            if clean_line.startswith('$'):
                continue

            # --- UPDATED RULE ---
            # 3. Remove the entire row if it starts with '['
            if clean_line.startswith('['):
                continue

            # 4. Process data rows to extract ONLY the root word
            parts = clean_line.split()

            # Ensure it's a data row (starts with word and followed by a numeric index)
            if len(parts) >= 2:
                raw_root_word = parts[0]
                index = parts[1]

                # Check if the second part is an index (digit)
                if index.isdigit():
                    # Remove parentheses and everything inside them
                    cleaned_root_word = re.sub(r'\(.*?\)', '', raw_root_word)

                    # Append the cleaned word
                    output_lines.append(cleaned_root_word)
                    # Add an empty line after data rows
                    output_lines.append("")

    # 5. Write results to output file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))

# Execute the extraction
extract_roots_formatted('/content/clean.txt', '/content/cleanextract.txt')
print("Extraction complete. Rows starting with '[' have been removed.")