import re
import json
from collections import defaultdict

# List of Hindi connectors to ignore for indexing
hindi_connectors = {
    "और", "एवं", "तथा", "तो", "नहीं तो", "क्योंकि", "चूँकि", "इसलिए", "अतः",
    "जबकि", "यद्यपि", "तथापि", "हालाँकि", "फिर भी", "लेकिन", "किन्तु", "परन्तु",
    "या", "अथवा", "इसके परिणामस्वरूप", "इसी कारण", "इसके विपरीत", "विपरीत",
    "इसके अलावा", "इसके अतिरिक्त", "इसके साथ-साथ", "इसके साथ साथ", "इस कारण",
    "इसके कारण", "इसके बावजूद", "ना केवल", "अर्थात", "दूसरे शब्दों में", "बाद में",
    "इसके बाद", "कि"
}

def txt_to_json(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find all segments defined by <segment_id=...> ... </segment_id>
    segments = re.findall(r'<segment_id=(.*?)>(.*?)</segment_id>', content, re.DOTALL)
    grouped_segments = defaultdict(list)

    for seg_id, seg_body in segments:
        # 1. Clean the ID of any hidden trailing spaces/newlines
        clean_seg_id = seg_id.strip()

        lines = [line.strip() for line in seg_body.strip().split('\n') if line.strip()]

        # 2. Extract Hindi Sentence
        sentence = ""
        for line in lines:
            if line.startswith('#'):
                sentence = line[1:].strip()
                break

        # Tokenize the sentence
        sentence_words = sentence.split()

        # Remove starting connector words so they don't consume an index
        while sentence_words and sentence_words[0] in hindi_connectors:
            sentence_words = sentence_words[1:]

        # 3. Map the Roots Locally
        roots_map = {}
        for line in lines:
            clean_line = re.sub(r'\\s*', '', line).strip()
            
            if not clean_line or clean_line.startswith('#') or clean_line.startswith('%'):
                continue

            parts = clean_line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                root = parts[0]
                idx = int(parts[1])

                if root in hindi_connectors:
                    continue

                if 0 < idx <= len(sentence_words):
                    roots_map[root] = sentence_words[idx - 1]

        # 4. SUPER-ROBUST ID SPLITTING
        # This matches everything up to the LAST digit as the base_id, and trailing letters as suffix
        match = re.match(r'^(.*?[0-9]+)([a-zA-Z]*)$', clean_seg_id)
        if match:
            base_id = match.group(1)
            suffix = match.group(2)
        else:
            base_id = clean_seg_id
            suffix = ''

        # Store in our group
        grouped_segments[base_id].append({
            "suffix": suffix,
            "sentence": sentence,
            "roots": roots_map
        })

    json_data = []

    # 5. Combine the Groups
    for base_id, seg_list in grouped_segments.items():
        # Sort so 'a' comes before 'b'
        seg_list.sort(key=lambda x: x['suffix'])

        combined_sentence_parts = []
        combined_roots = {}

        for i, seg in enumerate(seg_list):
            sent = seg['sentence']
            # Strip the full stop '।' if it's not the final segment being merged
            if i < len(seg_list) - 1:
                sent = re.sub(r'\s*।\s*$', '', sent)
            
            combined_sentence_parts.append(sent)
            # Merge the root dictionaries
            combined_roots.update(seg['roots'])

        combined_sentence = " ".join(combined_sentence_parts)

        json_data.append({
            "sentence_id": base_id,
            "sentence": combined_sentence,
            "roots": combined_roots
        })

    # Save to JSON file
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)

# Execute conversion
txt_to_json('cleanextract (3).txt', '12ch.json')
print("JSON conversion complete.")