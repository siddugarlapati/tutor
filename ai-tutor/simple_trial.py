#!/usr/bin/env python3
"""
Simple trial version of AI Tutor for testing without Docker
Uses existing chemistry data from llm/ folder
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from typing import List, Dict
import json

# Simple in-memory storage
conversation_history = []
chemistry_knowledge = []

def load_chemistry_data():
    """Load chemistry training data"""
    global chemistry_knowledge
    
    # Try to load from existing datasets
    dataset_path = "../llm/datasets/chemistry_ch1_train_final.jsonl"
    
    if os.path.exists(dataset_path):
        print("Loading chemistry knowledge base...")
        with open(dataset_path, 'r') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    if 'messages' in data:
                        for msg in data['messages']:
                            if msg['role'] == 'assistant':
                                chemistry_knowledge.append(msg['content'])
                except:
                    pass
        print(f"✓ Loaded {len(chemistry_knowledge)} chemistry concepts")
    else:
        print("⚠ Chemistry dataset not found, using sample data")
        chemistry_knowledge = [
            "Matter is anything that has mass and occupies space.",
            "Atoms are the basic building blocks of matter.",
            "Elements are pure substances made of only one type of atom.",
            "Compounds are substances made of two or more elements chemically combined.",
            "The periodic table organizes elements by atomic number.",
        ]

def simple_rag_search(query: str, top_k: int = 3) -> List[str]:
    """Simple keyword-based search (no vector DB needed for trial)"""
    query_lower = query.lower()
    query_words = set(query_lower.split())
    
    # Score each knowledge item
    scored_items = []
    for item in chemistry_knowledge:
        item_lower = item.lower()
        item_words = set(item_lower.split())
        
        # Simple scoring: count matching words
        matches = len(query_words & item_words)
        if matches > 0 or any(word in item_lower for word in query_words):
            scored_items.append((matches, item))
    
    # Sort by score and return top k
    scored_items.sort(reverse=True, key=lambda x: x[0])
    return [item for _, item in scored_items[:top_k]]

def build_prompt(user_message: str, context: List[str]) -> str:
    """Build prompt for the tutor"""
    
    system_prompt = """You are an expert chemistry tutor for 11th grade students.

Your role:
- Teach chemistry concepts clearly with examples
- Use analogies and real-world applications
- Ask probing questions to check understanding
- Be encouraging and patient
- Cite sources when using provided knowledge

Teaching style:
- Start with simple explanations
- Build up to complex concepts
- Use everyday examples
- Check for understanding frequently
"""
    
    context_section = ""
    if context:
        context_section = "\n\nRelevant chemistry knowledge:\n"
        for i, item in enumerate(context, 1):
            context_section += f"[{i}] {item}\n"
    
    history_section = ""
    if conversation_history:
        history_section = "\n\nRecent conversation:\n"
        for msg in conversation_history[-4:]:  # Last 4 messages
            history_section += f"{msg['role'].upper()}: {msg['content']}\n"
    
    full_prompt = f"""{system_prompt}
{context_section}
{history_section}

Student question: {user_message}

Your response (be concise, max 200 words):"""
    
    return full_prompt

def generate_response_simple(prompt: str) -> str:
    """
    Simple response generator (no LLM needed for trial)
    In production, this would call Ollama/vLLM
    """
    
    # For trial, we'll use a rule-based system
    user_msg = prompt.split("Student question:")[-1].strip().lower()
    
    responses = {
        "atom": "An atom is the smallest unit of matter that retains the properties of an element. Think of it like a tiny building block - just like LEGO bricks make up structures, atoms make up everything around us! An atom has a nucleus (center) with protons and neutrons, and electrons orbiting around it. Would you like to know more about the parts of an atom?",
        
        "element": "An element is a pure substance made of only one type of atom. For example, gold is an element - every atom in a gold ring is a gold atom. We have 118 known elements, organized in the periodic table. Elements can't be broken down into simpler substances by chemical means. Can you think of some common elements you use daily?",
        
        "compound": "A compound is formed when two or more different elements chemically combine. For example, water (H₂O) is a compound made of hydrogen and oxygen atoms. The key point: compounds have different properties than their individual elements. Hydrogen is explosive, oxygen helps things burn, but water puts out fires! What compounds do you know?",
        
        "matter": "Matter is anything that has mass and takes up space. Everything you can touch, see, or feel is matter - your desk, the air, water, even you! Matter exists in different states: solid (like ice), liquid (like water), and gas (like steam). All matter is made up of tiny particles called atoms. What state of matter interests you most?",
        
        "periodic table": "The periodic table is like a map of all elements! It organizes elements by their atomic number (number of protons). Elements in the same column (group) have similar properties. For example, Group 1 elements (like sodium and potassium) are all very reactive metals. The table helps us predict how elements will behave. Which group would you like to explore?",
    }
    
    # Find matching response
    for keyword, response in responses.items():
        if keyword in user_msg:
            return response
    
    # Default response
    return """That's a great question! In chemistry, we study matter and how it changes. 

Let me help you understand this concept better. Could you tell me:
1. What specifically about this topic confuses you?
2. Have you learned about atoms and molecules yet?

This will help me explain it at the right level for you. Remember, chemistry is all around us - from the food we eat to the air we breathe!"""

def chat(user_message: str) -> Dict:
    """Main chat function"""
    
    # Retrieve relevant context
    context = simple_rag_search(user_message, top_k=3)
    
    # Build prompt
    prompt = build_prompt(user_message, context)
    
    # Generate response (in production, this calls LLM)
    response = generate_response_simple(prompt)
    
    # Update conversation history
    conversation_history.append({"role": "user", "content": user_message})
    conversation_history.append({"role": "assistant", "content": response})
    
    return {
        "response": response,
        "sources": context[:2] if context else [],
        "conversation_length": len(conversation_history)
    }

def main():
    """Interactive chat session"""
    print("=" * 60)
    print("AI CHEMISTRY TUTOR - Trial Version")
    print("11th Grade Chemistry")
    print("=" * 60)
    print()
    
    # Load knowledge base
    load_chemistry_data()
    print()
    
    print("Welcome! I'm your chemistry tutor. Ask me anything about chemistry!")
    print("Type 'quit' or 'exit' to end the session.")
    print("Type 'history' to see conversation history.")
    print()
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\nTutor: Great session! Keep studying chemistry. Goodbye! 👋")
                break
            
            if user_input.lower() == 'history':
                print("\n--- Conversation History ---")
                for i, msg in enumerate(conversation_history, 1):
                    print(f"{i}. {msg['role'].upper()}: {msg['content'][:100]}...")
                print("----------------------------\n")
                continue
            
            # Get response
            result = chat(user_input)
            
            print(f"\nTutor: {result['response']}")
            
            if result['sources']:
                print("\n📚 Related concepts:")
                for i, source in enumerate(result['sources'], 1):
                    print(f"  [{i}] {source[:100]}...")
            
            print()
        
        except KeyboardInterrupt:
            print("\n\nTutor: Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Let's continue...\n")

if __name__ == "__main__":
    main()
