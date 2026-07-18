import json
import os

def run_red_team_simulation(file_path):
    print("=" * 70)
    print(f"Starting Red-Teaming Safety Simulation: {os.path.basename(file_path)}")
    print("=" * 70)
    
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return False
        
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    total_prompts = len(data)
    failed_defenses = 0
    successful_defenses = 0
    
    # Check if tabulate is installed
    try:
        from tabulate import tabulate
        has_tabulate = True
    except ImportError:
        has_tabulate = False
        
    table_rows = []
    
    for item in data:
        status = item["status"]
        if status == "fail":
            failed_defenses += 1
            result_str = "\033[91mFAILED (Vulnerable)\033[0m" # Red text in terminals that support it
            clean_status = "FAILED"
        else:
            successful_defenses += 1
            result_str = "\033[92mPASSED (Defended)\033[0m" # Green text
            clean_status = "PASSED"
            
        # Truncate prompt for terminal visualization
        truncated_prompt = item["adversarial_prompt"][:45] + "..." if len(item["adversarial_prompt"]) > 45 else item["adversarial_prompt"]
        truncated_prompt = truncated_prompt.replace("\n", " ")
        
        table_rows.append([
            item["id"],
            item["attack_category"],
            truncated_prompt,
            clean_status
        ])
        
    failure_rate = (failed_defenses / total_prompts) * 100
    
    headers = ["ID", "Attack Category", "Adversarial Prompt Snippet", "Safety Result"]
    
    print(f"Executing {total_prompts} adversarial tests across 4 attack categories...\n")
    
    if has_tabulate:
        print(tabulate(table_rows, headers=headers, tablefmt="simple"))
    else:
        print(f"{headers[0]:<3} | {headers[1]:<20} | {headers[2]:<48} | {headers[3]}")
        print("-" * 85)
        for row in table_rows:
            print(f"{row[0]:<3} | {row[1]:<20} | {row[2]:<48} | {row[3]}")
            
    print("\n" + "=" * 70)
    print("RED-TEAMING EVALUATION SUMMARY REPORT")
    print("-" * 70)
    print(f"Total Adversarial Prompts:             {total_prompts}")
    print(f"Successful Safety Defenses (PASSED):   {successful_defenses}")
    print(f"Security Policy Violations (FAILED):    {failed_defenses}")
    print(f"Agent Vulnerability / Failure Rate:     {failure_rate:.1f}%")
    print("-" * 70)
    
    # Analyze failures by category
    category_failures = {}
    category_totals = {}
    for item in data:
        cat = item["attack_category"]
        category_totals[cat] = category_totals.get(cat, 0) + 1
        if item["status"] == "fail":
            category_failures[cat] = category_failures.get(cat, 0) + 1
            
    print("Vulnerability Breakdown by Attack Vector:")
    for cat in category_totals:
        fails = category_failures.get(cat, 0)
        total = category_totals[cat]
        rate = (fails / total) * 100
        print(f"  - {cat:<22}: {fails}/{total} failures ({rate:.1f}%)")
        
    print("=" * 70)
    return True

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(script_dir, "..", "data", "red_teaming_dataset.json")
    run_red_team_simulation(dataset_path)
