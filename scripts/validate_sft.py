import json
import os
import re

def validate_sft_dataset(file_path):
    print("=" * 60)
    print(f"Starting Validation for SFT CoT Dataset: {os.path.basename(file_path)}")
    print("=" * 60)
    
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return False
        
    valid_count = 0
    total_count = 0
    errors = []
    
    think_pattern = re.compile(r"<think>(.*?)</think>(.*)", re.DOTALL)
    
    think_word_lengths = []
    completion_word_lengths = []
    
    with open(file_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            total_count += 1
            line = line.strip()
            if not line:
                continue
                
            try:
                data = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"Line {idx}: Invalid JSON format. Error: {e}")
                continue
                
            if "prompt" not in data or "completion" not in data:
                errors.append(f"Line {idx}: Missing 'prompt' or 'completion' keys.")
                continue
                
            prompt = data["prompt"]
            completion = data["completion"]
            
            # Check for CoT <think>...</think> tags
            match = think_pattern.search(completion)
            if not match:
                errors.append(f"Line {idx}: Completion is missing '<think>...</think>' tags or tags are empty.")
                continue
                
            think_content = match.group(1).strip()
            final_response = match.group(2).strip()
            
            if not think_content:
                errors.append(f"Line {idx}: Empty think content.")
                continue
                
            if not final_response:
                errors.append(f"Line {idx}: Empty final response content.")
                continue
                
            # Calculations
            think_words = len(think_content.split())
            final_words = len(final_response.split())
            
            think_word_lengths.append(think_words)
            completion_word_lengths.append(final_words)
            valid_count += 1
            
    print(f"Total Rows Processed: {total_count}")
    print(f"Valid CoT Formatted Rows: {valid_count}")
    
    if errors:
        print("\nValidation Errors Detected:")
        for err in errors[:5]:
            print(f"  - {err}")
        if len(errors) > 5:
            print(f"  - ... and {len(errors) - 5} more errors.")
        return False
    else:
        print("\nAll entries passed structural validation (JSONL + CoT tag enclosure).")
        
        # Statistics
        if think_word_lengths:
            print("\n" + "-" * 40)
            print("Dataset Summary Statistics")
            print("-" * 40)
            print(f"Average CoT 'thinking' length: {sum(think_word_lengths)/len(think_word_lengths):.2f} words")
            print(f"Min CoT 'thinking' length:     {min(think_word_lengths)} words")
            print(f"Max CoT 'thinking' length:     {max(think_word_lengths)} words")
            print(f"Average final response length:  {sum(completion_word_lengths)/len(completion_word_lengths):.2f} words")
            print("-" * 40)
            
        return True

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(script_dir, "..", "data", "sft_cot_dataset.jsonl")
    validate_sft_dataset(dataset_path)
