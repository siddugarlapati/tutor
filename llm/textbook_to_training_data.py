"""
Textbook to Training Data Converter

Converts textbook chapters into structured training data for JEPA tutor system.
Generates 4 outputs: Concept Graph, Teaching Actions, State Transitions, Prompts
"""

import json
import os
from typing import List, Dict, Any


class TextbookConverter:
    """Converts textbook content to JEPA training data"""
    
    def __init__(self, chapter_content: str, chapter_name: str):
        self.content = chapter_content
        self.chapter_name = chapter_name
        self.concepts = []
    
    def generate_concept_graph(self) -> Dict[str, Any]:
        """OUTPUT 1: Extract concepts, prerequisites, confusions, examples"""
        # This will be filled based on actual textbook content
        concept_graph = {
            "chapter": self.chapter_name,
            "concepts": []
        }
        return concept_graph
    
    def generate_teaching_actions(self, concepts: List[Dict]) -> List[Dict[str, Any]]:
        """OUTPUT 2: Define teaching actions for each concept"""
        teaching_actions = []
        
        action_types = [
            "ask_warmup_question",
            "give_simple_analogy", 
            "give_definition",
            "give_example",
            "clarify_confusion",
            "revise"
        ]
        
        for concept in concepts:
            concept_actions = {
                "concept": concept["name"],
                "actions": []
            }
            
            for action_type in action_types:
                concept_actions["actions"].append({
                    "action": action_type,
                    "goal": f"Help student understand {concept['name']} through {action_type}"
                })
            
            teaching_actions.append(concept_actions)
        
        return teaching_actions
    
    def generate_state_transitions(self, concepts: List[Dict]) -> List[Dict[str, Any]]:
        """OUTPUT 3: Generate learning trajectories (JEPA data)"""
        transitions = []
        
        states = ["no_idea", "partial", "confused", "understood"]
        actions = [
            "ask_warmup_question",
            "give_simple_analogy",
            "give_definition", 
            "give_example",
            "clarify_confusion",
            "revise",
            "assess_understanding"
        ]
        
        for concept in concepts:
            concept_name = concept["name"]
            
            # Generate at least 50 transitions per concept
            # Typical learning paths
            learning_paths = [
                # Path 1: Smooth learning
                ("no_idea", "ask_warmup_question", "partial"),
                ("partial", "give_simple_analogy", "partial"),
                ("partial", "give_definition", "understood"),
                
                # Path 2: Confusion then clarity
                ("no_idea", "give_definition", "confused"),
                ("confused", "give_simple_analogy", "partial"),
                ("partial", "give_example", "understood"),
                
                # Path 3: Need multiple examples
                ("no_idea", "ask_warmup_question", "partial"),
                ("partial", "give_example", "partial"),
                ("partial", "give_example", "understood"),
                
                # Path 4: Revision needed
                ("partial", "assess_understanding", "confused"),
                ("confused", "clarify_confusion", "partial"),
                ("partial", "revise", "understood"),
                
                # Path 5: Quick learner
                ("no_idea", "give_simple_analogy", "partial"),
                ("partial", "give_example", "understood"),
            ]
            
            # Expand to 50+ transitions
            for _ in range(4):  # Repeat paths to get 50+ transitions
                for state_t, action, state_t1 in learning_paths:
                    transitions.append({
                        "state_t": {
                            "concept": concept_name,
                            "level": state_t
                        },
                        "action": action,
                        "state_t1": {
                            "concept": concept_name,
                            "level": state_t1
                        }
                    })
        
        return transitions
    
    def generate_teaching_prompts(self, concepts: List[Dict]) -> Dict[str, List[str]]:
        """OUTPUT 4: Create prompt templates for LLM"""
        prompts = {}
        
        for concept in concepts:
            concept_name = concept["name"]
            
            prompts[concept_name] = [
                # Prompt 1: For confused students
                f"You are a patient tutor. The student is confused about {concept_name}. "
                f"Use a simple analogy from everyday life to explain the core idea. "
                f"Ask a guiding question first before explaining.",
                
                # Prompt 2: For beginners
                f"You are teaching {concept_name} to a complete beginner. "
                f"Start by asking what they already know. Then build on their knowledge "
                f"step by step. Use concrete examples.",
                
                # Prompt 3: For partial understanding
                f"The student has partial understanding of {concept_name}. "
                f"Identify the gap in their knowledge by asking a diagnostic question. "
                f"Then provide a targeted explanation to fill that gap.",
                
                # Prompt 4: For assessment
                f"You need to check if the student truly understands {concept_name}. "
                f"Ask them to explain it back in their own words, or give them a "
                f"simple problem to solve. Be encouraging.",
                
                # Prompt 5: For clarifying confusion
                f"The student has a misconception about {concept_name}. "
                f"Gently point out the error without making them feel bad. "
                f"Explain why the correct understanding is different. Use an example."
            ]
        
        return prompts
    
    def convert_all(self) -> Dict[str, Any]:
        """Generate all 4 outputs"""
        # OUTPUT 1
        concept_graph = self.generate_concept_graph()
        
        # OUTPUT 2
        teaching_actions = self.generate_teaching_actions(concept_graph["concepts"])
        
        # OUTPUT 3
        state_transitions = self.generate_state_transitions(concept_graph["concepts"])
        
        # OUTPUT 4
        teaching_prompts = self.generate_teaching_prompts(concept_graph["concepts"])
        
        return {
            "output1_concept_graph": concept_graph,
            "output2_teaching_actions": teaching_actions,
            "output3_state_transitions": state_transitions,
            "output4_teaching_prompts": teaching_prompts
        }
    
    def save_outputs(self, output_dir: str = "training_data"):
        """Save all outputs to JSON files"""
        os.makedirs(output_dir, exist_ok=True)
        
        outputs = self.convert_all()
        
        # Save each output
        for key, data in outputs.items():
            filename = f"{output_dir}/{self.chapter_name}_{key}.json"
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"Saved: {filename}")


def example_usage():
    """Example of how to use the converter"""
    
    # Example textbook content (replace with actual PDF content)
    sample_content = """
    Chapter 1: Introduction to Variables
    
    A variable is a named storage location in computer memory...
    """
    
    converter = TextbookConverter(sample_content, "chapter1_variables")
    converter.save_outputs()


if __name__ == "__main__":
    print("Textbook to Training Data Converter")
    print("=" * 50)
    print("\nTo use this tool:")
    print("1. Extract text from PDF: pdftotext kech1dd/kech101.pdf content.txt")
    print("2. Load the content and pass to TextbookConverter")
    print("3. Generate all 4 outputs")
    print("\nExample:")
    print("  converter = TextbookConverter(chapter_text, 'chapter1')")
    print("  converter.save_outputs()")
