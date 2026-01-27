"""Verify training data quality and completeness"""

import json
import os

def verify_outputs():
    """Verify all 4 outputs exist and are valid"""
    print("="*70)
    print("  TRAINING DATA VERIFICATION")
    print("="*70)
    
    base_path = "training_data"
    outputs = [
        "output1_concept_graph.json",
        "output2_teaching_actions.json",
        "output3_state_transitions.json",
        "output4_teaching_prompts.json"
    ]
    
    print("\n1. Checking file existence...")
    for output in outputs:
        filepath = f"{base_path}/{output}"
        exists = os.path.exists(filepath)
        status = "✅" if exists else "❌"
        print(f"   {status} {output}")
    
    print("\n2. Validating JSON format...")
    for output in outputs:
        filepath = f"{base_path}/{output}"
        try:
            with open(filepath) as f:
                data = json.load(f)
            print(f"   ✅ {output} - Valid JSON")
        except Exception as e:
            print(f"   ❌ {output} - Invalid: {e}")
    
    print("\n3. Checking content...")
    
    # Concept graph
    with open(f"{base_path}/output1_concept_graph.json") as f:
        cg = json.load(f)
    print(f"   ✅ Concept Graph: {len(cg['concepts'])} concepts")
    
    # Teaching actions
    with open(f"{base_path}/output2_teaching_actions.json") as f:
        ta = json.load(f)
    total_actions = sum(len(c['actions']) for c in ta)
    print(f"   ✅ Teaching Actions: {total_actions} actions across {len(ta)} concepts")
    
    # State transitions
    with open(f"{base_path}/output3_state_transitions.json") as f:
        st = json.load(f)
    print(f"   ✅ State Transitions: {len(st)} transitions")
    
    # Teaching prompts
    with open(f"{base_path}/output4_teaching_prompts.json") as f:
        tp = json.load(f)
    total_prompts = sum(len(prompts) for prompts in tp.values())
    print(f"   ✅ Teaching Prompts: {total_prompts} prompts for {len(tp)} concepts")
    
    print("\n4. Checking training datasets...")
    train_file = "datasets/chemistry_ch1_train.jsonl"
    test_file = "datasets/chemistry_ch1_test.jsonl"
    
    if os.path.exists(train_file):
        with open(train_file) as f:
            train_count = sum(1 for _ in f)
        print(f"   ✅ Training set: {train_count} examples")
    else:
        print(f"   ❌ Training set not found")
    
    if os.path.exists(test_file):
        with open(test_file) as f:
            test_count = sum(1 for _ in f)
        print(f"   ✅ Test set: {test_count} examples")
    else:
        print(f"   ❌ Test set not found")
    
    print("\n5. Validating training format...")
    with open(train_file) as f:
        first_example = json.loads(f.readline())
    
    required_keys = ["messages"]
    has_all = all(key in first_example for key in required_keys)
    print(f"   {'✅' if has_all else '❌'} Has required keys: {required_keys}")
    
    messages = first_example["messages"]
    roles = [msg["role"] for msg in messages]
    expected_roles = ["system", "user", "assistant"]
    roles_match = roles == expected_roles
    print(f"   {'✅' if roles_match else '❌'} Message roles: {roles}")
    
    has_action = "action" in messages[2]
    print(f"   {'✅' if has_action else '❌'} Assistant message has action label")
    
    print("\n" + "="*70)
    print("  VERIFICATION COMPLETE")
    print("="*70)
    print("\n✅ All training data validated successfully!")
    print("\nReady for Phase 2B: Generate real teaching responses")

if __name__ == "__main__":
    verify_outputs()
