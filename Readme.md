Concept Disambiguator - Data Processing Pipeline
This project implements an automated data processing pipeline that cleans Hindi text, extracts linguistic features, converts it to JSON format, and performs concept disambiguation using the Qwen-2.5-7B-Instruct LLM.

Pipeline Overview
Plaintext
Input (User .txt file)
        ↓
   clean.py (Data Cleaning) -> Output: clean.txt
        ↓
  extraction.py (Feature Extraction) -> Output: cleanextract.txt
        ↓
  jsonconverter.py (JSON Conversion) -> Output: 12ch.json
        ↓
   modal.py (LLM Processing with concept_dictionary_Mar4.csv)
        ↓
   Output (llm_analyzed_output2.json)


Project Structure
clean.py: Cleans raw Hindi text by removing metadata and bracketed tags while preserving segment IDs.

>Input File: /content/13.txt (The raw user text file containing Hindi segments).

<!-- <segment_id=<segment_id=Geo_ncert_6stnd_1ch_0001>>
#सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।
sUryAswa_1	1	-	-	9:k7t	-	-	-	-
bAxa_1	3	-	-	1:k7p	-	-	-	-
AkASa_1	4	-	-	-	-	-	-	12:begin
xeKa_1	6	-	-	9:k1	-	-	-	-
$kim	7	-	-	8:k2	-	-	-	-
acCA_1	8	-	-	-	-	-	-	13:kriyAmUla
laga_1-wA_hE_1	9	-	-	-	-	-	-	13:verbalizer
[ne_1]	12	per	-	6:k2	-	-	-	-
[cp_1]	13	-	-	0:main	-	-	-	-
%affirmative
</segment_id> -->



>Output File: /content/clean.txt (Normalized text with metadata and bracketed tags removed).
<!-- <segment_id=<segment_id=Geo_ncert_6stnd_1ch_0001>>
#सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।
sUryAswa	1	-	-	9:k7t	-	-	-	-
bAxa	3	-	-	1:k7p	-	-	-	-
AkASa	4	-	-	-	-	-	-	12:begin
</segment_id> -->

extraction.py: Extracts root words and their numeric indices into a formatted list.

>Input File: /content/clean.txt (The output from the cleaning stage).

<!-- <segment_id=<segment_id=Geo_ncert_6stnd_1ch_0001>>
#सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।
sUryAswa	1	-	-	9:k7t	-	-	-	-
bAxa	3	-	-	1:k7p	-	-	-	-
AkASa	4	-	-	-	-	-	-	12:begin
xeKa	6	-	-	9:k1	-	-	-	-
acCA	8	-	-	-	-	-	-	13:kriyAmUl
</segment_id> -->

>Output File: /content/cleanextract.txt (A formatted file containing only root words and their numeric indices).
<!-- 
<segment_id=Geo_ncert_6stnd_1ch_0001>
#सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।
sUryAswa  1
bAxa	3
AkASa	4	
xeKa	6
acCA	8
</segment_id> -->

jsonconverter.py: Maps root words to their sentence positions, filters connectors, and merges sub-segments (e.g., 101a, 101b) into a single JSON object.

>Input File: cleanextract (3).txt (The formatted extraction file).

<!-- 
<segment_id=Geo_ncert_6stnd_1ch_0001>
#सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।
sUryAswa  1
bAxa	3
AkASa	4	
xeKa	6
acCA	8
</segment_id> -->

>Output File: 12ch.json (Structured JSON mapping roots to the Hindi sentence and merging sub-segments like 101a and 101b).

[
  {
    "sentence_id": "Geo_ncert_6stnd_1ch_0001",
    "sentence": "सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।",
    "roots": {
      "sUryAswa": "सूर्यास्त",
      "bAxa": "बाद",
      "AkASa": "आकाश",
      "xeKa":"देखना",
      "acCA":"अच्छा"
    }
  }
]

modal.py: Uses a 4-bit quantized LLM to match roots against a dictionary and select the correct English meaning based on context.

>Input File 1: /content/12ch.json (The structured data from the conversion stage).

[
  {
    "sentence_id": "Geo_ncert_6stnd_1ch_0001",
    "sentence": "सूर्यास्त के बाद आकाश को देखना कितना अच्छा लगता है ।",
    "roots": {
      "sUryAswa": "सूर्यास्त",
      "bAxa": "बाद",
      "AkASa": "आकाश",
      "xeKa":"देखना",
      "acCA":"अच्छा"
    }
  }
]


>Input File 2: /content/concept_dictionary_Mar4.csv (The reference dictionary used to provide candidate meanings to the LLM).

>Output File: /content/llm_analyzed_output2.json (The final enriched JSON containing the contextually correct English IDs and disambiguation status).

concept_dictionary_Mar4.csv: The reference CSV containing concept_label, english_label, and hindi_label.

Detailed Stage Processing
Stage 1: Cleaning (clean.py)
Function: clean_hindi_file(input_path, output_path)

Logic:

Removes metadata rows starting with % or containing $.

Preserves segment IDs (e.g., <segment_id=...>) and Hindi sentences (prefixed with #).

Removes bracketed metadata like [ne_1] or [verb].

Strips _1 suffixes from words but not from segment IDs.

Output: /content/clean.txt

Stage 2: Feature Extraction (extraction.py)
Function: extract_roots_formatted(input_path, output_path)

Logic:

Extracts the root word and its index from each data row.

Removes rows starting with [ or $.

Removes parentheses () and their content from root words.

Output: /content/cleanextract.txt

Stage 3: JSON Conversion (jsonconverter.py)
Function: txt_to_json(input_path, output_path)

Logic:

Maps roots to the actual words in the Hindi sentence using indices.

Connector Filtering: Automatically skips common Hindi conjunctions (e.g., और, लेकिन, क्योंकि).

Segment Merging: Combines related segments (like 001a and 001b) into a single sentence_id entry.

Output: 12ch.json

Stage 4: Concept Disambiguation (modal.py)
Function: analyze_with_llm(input_file_path, output_file_path)

Logic:

Loads Qwen-2.5-7B-Instruct in 4-bit mode using BitsAndBytesConfig.

Queries the LLM with the Hindi sentence and a list of candidate meanings from concept_dictionary_Mar4.csv.

The LLM responds with the integer index of the most contextually appropriate meaning.

Output: llm_analyzed_output2.json

Installation & Requirements
The pipeline requires a T4 GPU (or better) and the following Python packages:


Bash
pip install torch transformers pandas bitsandbytes accelerate


Output Format Example
JSON
[
  {
    "sentence_id": "1",
    "sentence": "Sentence text here",
    "analysis": [
      {
        "Root Key": "word",
        "Hindi Word": "शब्द",
        "Status": "DISAMBIGUATED",
        "Matched Dict ID": "word_1",
        "English ID": "word_1",
        "English Replaced": "word"
      }
    ]
  }
]