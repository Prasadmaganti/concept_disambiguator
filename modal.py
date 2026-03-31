
import pandas as pd

import json

import torch

import re

from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline, BitsAndBytesConfig



# --- 0. STRICT GPU CHECK ---

if not torch.cuda.is_available():

    raise SystemError("GPU is NOT detected! Go to Runtime > Change runtime type and select 'T4 GPU'. Do not proceed until you have a GPU.")

else:

    print(f"✅ GPU Detected: {torch.cuda.get_device_name(0)}")



# --- 1. Load the LLM STRICTLY on GPU in 4-bit ---

print("Loading LLM (Qwen-2.5-7B-Instruct) in 4-bit...")

model_id = "Qwen/Qwen2.5-7B-Instruct"


tokenizer = AutoTokenizer.from_pretrained(model_id)



# NEW: Create the quantization configuration

bnb_config = BitsAndBytesConfig(

    load_in_4bit=True,

    bnb_4bit_compute_dtype=torch.float16

)



# UPDATED: Pass the config to the model

model = AutoModelForCausalLM.from_pretrained(

    model_id,

    device_map={"": 0},

    quantization_config=bnb_config,  # <--- This replaces load_in_4bit=True

    torch_dtype=torch.float16

)



# Create a text-generation pipeline

pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=50)



# 2. Load Dictionary

print("Loading Dictionary...")

df_dict = pd.read_csv('/content/concept_dictionary_Mar4.csv')

for col in ['concept_label', 'english_label', 'hindi_label']:

    df_dict[col] = df_dict[col].astype(str).str.strip()



def analyze_with_llm(input_file_path, output_file_path):

    with open(input_file_path, 'r', encoding='utf-8') as f:

        json_input = json.load(f)



    all_results = []

    total_sentences = len(json_input)



    for idx, item in enumerate(json_input, 1):

        sentence_id = item.get("sentence_id")

        sentence = item.get("sentence")

        roots = item.get("roots", {})



        print(f"\nProcessing sentence {idx}/{total_sentences} | ID: {sentence_id}")

        sentence_results = []



        for root_key, root_value in roots.items():

            # Find candidate meanings

            candidates = df_dict[

                (df_dict['concept_label'].str.startswith(f"{root_key}_", na=False)) |

                (df_dict['concept_label'] == root_key)

            ]



            if not candidates.empty:

                # Build a numbered list of options for the LLM

                options_text = ""

                candidate_map = {} # To easily fetch the data later



                for i, row in enumerate(candidates.iterrows(), 1):

                    _, row_data = row

                    concept_id = row_data['concept_label']

                    eng_id = row_data['english_label'] # <--- Keep the full English ID (e.g., globe_3)

                    eng_meaning = eng_id.split('_')[0] # <--- Cleaned english for LLM Prompt (e.g., globe)



                    options_text += f"{i}. {eng_meaning} (ID: {concept_id})\n"

                    candidate_map[str(i)] = {

                        "concept_id": concept_id,

                        "eng_id": eng_id,          # <--- Save full ID in map

                        "eng_meaning": eng_meaning

                    }



                # Construct the Prompt

                prompt = f"""You are a Hindi-English linguistic expert. Look at the following Hindi sentence and determine the correct English meaning for the target word based on the context.\n\nSentence: "{sentence}"\nTarget Word: "{root_value}"\n\nCandidate Meanings:\n{options_text}\nRespond ONLY with the single integer number (e.g., 1, 2, 3) of the correct meaning. Do not explain."""



                # Format prompt for the model's chat template

                messages = [{"role": "user", "content": prompt}]

                formatted_prompt = pipe.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)



                # Generate the answer

                outputs = pipe(formatted_prompt, do_sample=False, temperature=0.0)

                generated_text = outputs[0]["generated_text"][len(formatted_prompt):].strip()



                # Extract the number from the LLM's response

                selected_num = ''.join(filter(str.isdigit, generated_text))



                if selected_num in candidate_map:

                    chosen = candidate_map[selected_num]

                    print(f"[{root_value}] -> LLM Chose: {chosen['eng_meaning']} (Dict ID: {chosen['concept_id']}, Eng ID: {chosen['eng_id']})")



                    sentence_results.append({

                        "Root Key": root_key,

                        "Hindi Word": root_value,

                        "Status": "DISAMBIGUATED",

                        "Matched Dict ID": chosen['concept_id'],

                        "English ID": chosen['eng_id'],           # <--- Added to Output JSON

                        "English Replaced": chosen['eng_meaning'] # <--- Added to Output JSON

                    })

                else:

                    print(f"[{root_value}] -> LLM failed to format output. Raw response: {generated_text}")

                    # Save error to JSON

                    sentence_results.append({

                        "Root Key": root_key,

                        "Hindi Word": root_value,

                        "Status": "LLM_ERROR",

                        "Matched Dict ID": "N/A",

                        "English ID": "N/A",

                        "English Replaced": "N/A"

                    })

            else:

                print(f"[{root_value}] -> NOT_IN_DICT")

                # Save NOT_IN_DICT to JSON

                sentence_results.append({

                    "Root Key": root_key,

                    "Hindi Word": root_value,

                    "Status": "NOT_IN_DICT",

                    "Matched Dict ID": f"{root_key}_u",

                    "English ID": "N/A",

                    "English Replaced": "N/A"

                })



        all_results.append({

            "sentence_id": sentence_id,

            "sentence": sentence,

            "analysis": sentence_results

        })



    # Save output

    with open(output_file_path, 'w', encoding='utf-8') as f:

        json.dump(all_results, f, ensure_ascii=False, indent=4)



    return all_results



# Run it

INPUT_JSON = '/content/12ch.json'

OUTPUT_JSON = '/content/llm_analyzed_output2.json'

final_output = analyze_with_llm(INPUT_JSON, OUTPUT_JSON)