"""
Convert structured training data to JEPA training format (JSONL)

Takes the 4 outputs and creates training examples in the format:
{
  "messages": [
    {"role": "system", "content": "teaching prompt"},
    {"role": "user", "content": "student context"},
    {"role": "assistant", "content": "teaching response", "action": "action_type"}
  ]
}
"""

import json
import os


def load_training_data():
    """Load all 4 outputs"""
    base_path = "training_data"
    
    with open(f"{base_path}/output1_concept_graph.json") as f:
        concept_graph = json.load(f)
    
    with open(f"{base_path}/output2_teaching_actions.json") as f:
        teaching_actions = json.load(f)
    
    with open(f"{base_path}/output3_state_transitions.json") as f:
        state_transitions = json.load(f)
    
    with open(f"{base_path}/output4_teaching_prompts.json") as f:
        teaching_prompts = json.load(f)
    
    return concept_graph, teaching_actions, state_transitions, teaching_prompts


def get_prompt_for_action(concept, action, prompts):
    """Get appropriate prompt template for concept and action"""
    concept_prompts = prompts.get(concept, [])
    
    # Map actions to prompt indices
    action_to_prompt = {
        "ask_warmup_question": 0,
        "give_simple_analogy": 1,
        "give_definition": 2,
        "give_example": 3,
        "clarify_confusion": 4,
        "revise": 2  # Use definition prompt for revision
    }
    
    prompt_idx = action_to_prompt.get(action, 0)
    if prompt_idx < len(concept_prompts):
        return concept_prompts[prompt_idx].replace("{concept}", concept)
    
    return f"You are a tutor teaching {concept}. Use {action} strategy."


def generate_mock_response(concept, action, state_level):
    """Generate mock teaching response (to be replaced with real responses)"""
    
    responses = {
        "ask_warmup_question": f"[WARMUP QUESTION about {concept} for {state_level} student]",
        "give_simple_analogy": f"[ANALOGY explaining {concept} for {state_level} student]",
        "give_definition": f"[DEFINITION of {concept} for {state_level} student]",
        "give_example": f"[EXAMPLE illustrating {concept} for {state_level} student]",
        "clarify_confusion": f"[CLARIFICATION addressing {concept} confusion for {state_level} student]",
        "revise": f"[REVISION summarizing {concept} for {state_level} student]"
    }
    
    return responses.get(action, f"[Teaching response for {concept}]")


def create_training_examples(concept_graph, teaching_actions, state_transitions, teaching_prompts):
    """Convert to JEPA training format"""
    
    training_examples = []
    
    for transition in state_transitions:
        concept = transition["state_t"]["concept"]
        state_level = transition["state_t"]["level"]
        action = transition["action"]
        next_level = transition["state_t1"]["level"]
        
        # Get prompt template
        system_prompt = get_prompt_for_action(concept, action, teaching_prompts)
        
        # Create user context
        user_context = f"Student understanding level: {state_level}\nConcept: {concept}"
        
        # Generate mock response (in real training, use actual tutor responses)
        assistant_response = generate_mock_response(concept, action, state_level)
        
        # Create training example
        example = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_context},
                {"role": "assistant", "content": assistant_response, "action": action}
            ]
        }
        
        training_examples.append(example)
    
    return training_examples


def save_jsonl(examples, output_file):
    """Save examples in JSONL format"""
    with open(output_file, 'w') as f:
        for example in examples:
            f.write(json.dumps(example) + '\n')
    print(f"Saved {len(examples)} examples to {output_file}")


def split_train_test(examples, test_ratio=0.2):
    """Split into train and test sets"""
    import random
    random.seed(42)
    
    shuffled = examples.copy()
    random.shuffle(shuffled)
    
    split_idx = int(len(shuffled) * (1 - test_ratio))
    train = shuffled[:split_idx]
    test = shuffled[split_idx:]
    
    return train, test


def main():
    """Main conversion pipeline"""
    print("="*70)
    print("  Converting Training Data to JEPA Format")
    print("="*70)
    
    # Load data
    print("\n1. Loading structured training data...")
    concept_graph, teaching_actions, state_transitions, teaching_prompts = load_training_data()
    print(f"   - Loaded {len(concept_graph['concepts'])} concepts")
    print(f"   - Loaded {len(teaching_actions)} action definitions")
    print(f"   - Loaded {len(state_transitions)} state transitions")
    print(f"   - Loaded {len(teaching_prompts)} prompt templates")
    
    # Create training examples
    print("\n2. Creating training examples...")
    examples = create_training_examples(
        concept_graph, teaching_actions, state_transitions, teaching_prompts
    )
    print(f"   - Created {len(examples)} training examples")
    
    # Split train/test
    print("\n3. Splitting into train/test sets...")
    train_examples, test_examples = split_train_test(examples, test_ratio=0.2)
    print(f"   - Train: {len(train_examples)} examples")
    print(f"   - Test: {len(test_examples)} examples")
    
    # Save
    print("\n4. Saving JSONL files...")
    os.makedirs("datasets", exist_ok=True)
    save_jsonl(train_examples, "datasets/chemistry_ch1_train.jsonl")
    save_jsonl(test_examples, "datasets/chemistry_ch1_test.jsonl")
    
    print("\n" + "="*70)
    print("  Conversion Complete!")
    print("="*70)
    print("\nNext steps:")
    print("  1. Replace mock responses with real teaching responses")
    print("  2. Train JEPA model:")
    print("     python finetune.py \\")
    print("       --train_file datasets/chemistry_ch1_train.jsonl \\")
    print("       --eval_file datasets/chemistry_ch1_test.jsonl \\")
    print("       --model_name meta-llama/Llama-3.2-1B-Instruct \\")
    print("       --output_dir ./models/chemistry-tutor \\")
    print("       --lora --lora_rank 16 --lbd 0.1 --predictors 1")
    print("\n  3. Train action classifier using state transitions")
    print("  4. Integrate into tutor system")


if __name__ == "__main__":
    main()
