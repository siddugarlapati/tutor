"""
Phase 2B: Human Tutor Response Generation Framework

This script provides a framework for human tutors to write teaching responses.
It loads the training data and presents each example for human input.
"""

import json
import os
from typing import Dict, List


class HumanResponseCollector:
    """Interactive tool for collecting human tutor responses"""
    
    def __init__(self, train_file: str, output_file: str):
        self.train_file = train_file
        self.output_file = output_file
        self.examples = []
        self.completed = []
        
    def load_examples(self):
        """Load training examples"""
        with open(self.train_file) as f:
            self.examples = [json.loads(line) for line in f]
        print(f"Loaded {len(self.examples)} examples")
        
        # Check if output file exists (resume capability)
        if os.path.exists(self.output_file):
            with open(self.output_file) as f:
                self.completed = [json.loads(line) for line in f]
            print(f"Found {len(self.completed)} completed responses")
    
    def collect_responses_interactive(self):
        """Interactive mode - one by one"""
        start_idx = len(self.completed)
        
        print("\n" + "="*70)
        print("  HUMAN TUTOR RESPONSE COLLECTION")
        print("="*70)
        print("\nInstructions:")
        print("  - Read the context and prompt")
        print("  - Write a natural teaching response")
        print("  - Type 'skip' to skip this example")
        print("  - Type 'quit' to save and exit")
        print("="*70 + "\n")
        
        for idx in range(start_idx, len(self.examples)):
            example = self.examples[idx]
            
            print(f"\n{'='*70}")
            print(f"Example {idx + 1} / {len(self.examples)}")
            print(f"{'='*70}")
            
            # Show context
            system_prompt = example["messages"][0]["content"]
            user_context = example["messages"][1]["content"]
            action = example["messages"][2].get("action", "unknown")
            
            print(f"\n📋 TEACHING CONTEXT:")
            print(f"   Action: {action}")
            print(f"\n   System Prompt:")
            print(f"   {system_prompt[:200]}...")
            print(f"\n   Student State:")
            print(f"   {user_context}")
            
            print(f"\n✍️  YOUR RESPONSE (as a tutor):")
            print(f"   (Type your teaching response below)")
            print(f"   " + "-"*66)
            
            # Get response
            response_lines = []
            print("   ", end="")
            while True:
                line = input()
                if line.lower() == 'quit':
                    self._save_progress()
                    print(f"\n✅ Saved {len(self.completed)} responses")
                    return
                elif line.lower() == 'skip':
                    print("   ⏭️  Skipped")
                    break
                elif line == "":
                    if response_lines:  # Empty line ends input
                        break
                    else:
                        continue
                else:
                    response_lines.append(line)
                    print("   ", end="")
            
            if response_lines:
                response = "\n".join(response_lines)
                example["messages"][2]["content"] = response
                self.completed.append(example)
                
                # Save after each response
                self._save_progress()
                print(f"   ✅ Saved ({len(self.completed)}/{len(self.examples)})")
        
        print(f"\n{'='*70}")
        print(f"  COLLECTION COMPLETE!")
        print(f"  Total responses: {len(self.completed)}")
        print(f"{'='*70}")
    
    def _save_progress(self):
        """Save completed responses"""
        with open(self.output_file, 'w') as f:
            for example in self.completed:
                f.write(json.dumps(example) + '\n')
    
    def generate_sample_responses(self, num_samples: int = 20):
        """Generate sample responses to show the pattern"""
        print("\n" + "="*70)
        print("  GENERATING SAMPLE RESPONSES")
        print("="*70)
        
        samples = []
        for idx, example in enumerate(self.examples[:num_samples]):
            concept = self._extract_concept(example)
            state = self._extract_state(example)
            action = example["messages"][2].get("action", "unknown")
            
            # Generate sample response based on action type
            response = self._generate_sample_response(concept, state, action)
            example["messages"][2]["content"] = response
            samples.append(example)
        
        # Save samples
        sample_file = self.output_file.replace('.jsonl', '_samples.jsonl')
        with open(sample_file, 'w') as f:
            for example in samples:
                f.write(json.dumps(example) + '\n')
        
        print(f"✅ Generated {num_samples} sample responses")
        print(f"   Saved to: {sample_file}")
        print(f"\n   Review these samples to understand the pattern,")
        print(f"   then write the remaining {len(self.examples) - num_samples} responses")
    
    def _extract_concept(self, example):
        """Extract concept from user context"""
        context = example["messages"][1]["content"]
        if "Concept:" in context:
            return context.split("Concept:")[1].strip()
        return "unknown"
    
    def _extract_state(self, example):
        """Extract state from user context"""
        context = example["messages"][1]["content"]
        if "level:" in context:
            return context.split("level:")[1].split("\n")[0].strip()
        return "unknown"
    
    def _generate_sample_response(self, concept, state, action):
        """Generate a sample teaching response"""
        
        # Sample responses for different actions
        if action == "ask_warmup_question":
            return f"Before we dive into {concept}, let me ask you something: What comes to mind when you think about this topic? Have you encountered anything similar in your daily life?"
        
        elif action == "give_simple_analogy":
            if concept == "States of Matter":
                return "Think of it like people in different spaces. In a crowded elevator, people are packed tightly together and can barely move - that's like a solid. In a hallway, people can move around each other but stay close - that's like a liquid. In a large playground, people spread out and move freely - that's like a gas. Does this help you visualize it?"
            elif concept == "Elements":
                return "Imagine LEGO blocks. An element is like a single type of LEGO block that you cannot break down into smaller, different pieces. You might have many of the same block, but they're all the same type. That's what an element is - a pure substance made of only one type of atom."
            else:
                return f"Let me give you an analogy to understand {concept} better. Think of it like... [analogy would be here based on concept]"
        
        elif action == "give_definition":
            return f"Let me give you a clear definition of {concept}. [Definition would be provided here based on the specific concept, using precise scientific language while remaining accessible]"
        
        elif action == "give_example":
            if concept == "Compounds":
                return "Let's look at water as a perfect example. Water (H₂O) is a compound made of hydrogen and oxygen. Here's what's interesting: hydrogen is a flammable gas, oxygen supports burning, but when they combine to form water, you get a liquid that puts out fires! The properties are completely different from the elements that make it up. Can you think of why this happens?"
            else:
                return f"Here's a concrete example of {concept}: [Specific example from textbook would be provided here]"
        
        elif action == "clarify_confusion":
            if state == "confused":
                return f"I can see where the confusion is coming from with {concept}. Let me clarify the key point that often trips students up: [Specific clarification addressing the common misconception]. Does this make more sense now?"
            else:
                return f"Let me clear up a common misunderstanding about {concept}. [Clarification would be provided here]"
        
        elif action == "revise":
            return f"Let's review what we've learned about {concept}. The key points are: [Summary of main concepts]. Can you explain back to me in your own words what you understood?"
        
        else:
            return f"[Teaching response for {action} on {concept} would be written here]"


def main():
    """Main execution"""
    import sys
    
    print("="*70)
    print("  PHASE 2B: HUMAN TUTOR RESPONSE GENERATION")
    print("="*70)
    
    train_file = "datasets/chemistry_ch1_train.jsonl"
    output_file = "datasets/chemistry_ch1_train_with_responses.jsonl"
    
    collector = HumanResponseCollector(train_file, output_file)
    collector.load_examples()
    
    print("\nOptions:")
    print("  1. Generate sample responses (20 examples)")
    print("  2. Interactive mode (write responses one by one)")
    print("  3. Batch mode (prepare template for bulk editing)")
    
    choice = input("\nChoose option (1/2/3): ").strip()
    
    if choice == "1":
        collector.generate_sample_responses(num_samples=20)
        print("\n✅ Sample responses generated!")
        print("   Review the samples, then use option 2 or 3 for the rest")
    
    elif choice == "2":
        print("\n⚠️  Interactive mode requires manual input for 416 examples")
        print("   This will take several hours. Continue? (y/n): ", end="")
        confirm = input().strip().lower()
        if confirm == 'y':
            collector.collect_responses_interactive()
        else:
            print("   Cancelled")
    
    elif choice == "3":
        print("\n📝 Batch mode: Creating template file...")
        template_file = "datasets/chemistry_ch1_template.txt"
        
        with open(template_file, 'w') as f:
            for idx, example in enumerate(collector.examples):
                concept = collector._extract_concept(example)
                state = collector._extract_state(example)
                action = example["messages"][2].get("action", "unknown")
                
                f.write(f"\n{'='*70}\n")
                f.write(f"EXAMPLE {idx + 1}\n")
                f.write(f"{'='*70}\n")
                f.write(f"Concept: {concept}\n")
                f.write(f"Student State: {state}\n")
                f.write(f"Action: {action}\n")
                f.write(f"\nSystem Prompt:\n{example['messages'][0]['content']}\n")
                f.write(f"\nStudent Context:\n{example['messages'][1]['content']}\n")
                f.write(f"\n>>> YOUR RESPONSE HERE <<<\n")
                f.write(f"\n\n")
        
        print(f"   ✅ Template created: {template_file}")
        print(f"   Edit this file, then run conversion script")
    
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
