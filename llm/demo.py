"""Demo Script - Normal LLM vs JEPA Tutor

Demonstrates the difference between direct LLM responses and 
adaptive JEPA tutor behavior.
"""

from tutor_engine import JEPATutorEngine
import time


def print_separator(title=""):
    """Print a visual separator"""
    if title:
        print(f"\n{'='*70}")
        print(f"  {title}")
        print(f"{'='*70}\n")
    else:
        print(f"{'='*70}\n")


def demo_normal_llm():
    """Show normal LLM behavior - direct answers"""
    print_separator("NORMAL LLM BEHAVIOR")
    
    scenarios = [
        {
            "question": "What is a derivative?",
            "response": "A derivative measures the rate of change of a function. It's defined as the limit of (f(x+h) - f(x))/h as h approaches 0. For example, if f(x) = x², then f'(x) = 2x."
        },
        {
            "question": "I don't understand recursion",
            "response": "Recursion is when a function calls itself. It needs a base case to stop and a recursive case. Example: def factorial(n): if n == 0: return 1; else: return n * factorial(n-1)"
        },
        {
            "question": "Can you show me an example?",
            "response": "Sure, here's an example of recursion with Fibonacci: def fib(n): if n <= 1: return n; return fib(n-1) + fib(n-2)"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"Interaction {i}:")
        print(f"Student: {scenario['question']}")
        print(f"LLM: {scenario['response']}")
        print()
        time.sleep(0.5)
    
    print("❌ Problem: Direct answers, no adaptation, no checking understanding\n")


def demo_jepa_tutor():
    """Show JEPA tutor behavior - adaptive, Socratic"""
    print_separator("JEPA TUTOR BEHAVIOR (Adaptive)")
    
    # Initialize tutor engine (Phase 1: mock mode)
    tutor = JEPATutorEngine(use_llm=False)
    
    # Reset student for clean demo
    student_id = "demo_student_001"
    tutor.reset_student(student_id)
    
    # Scenario: Student learning recursion
    interactions = [
        {
            "question": "I don't understand recursion",
            "topic": "recursion"
        },
        {
            "question": "I know functions can call other functions",
            "topic": "recursion"
        },
        {
            "question": "Can you show me an example?",
            "topic": "recursion"
        },
        {
            "question": "It goes 5, 4, 3, 2, 1?",
            "topic": "recursion"
        }
    ]
    
    for i, interaction in enumerate(interactions, 1):
        result = tutor.respond_to_student(
            student_id=student_id,
            question=interaction["question"],
            topic=interaction.get("topic")
        )
        
        print(f"Interaction {i}:")
        print(f"Student: {interaction['question']}")
        print(f"Action Chosen: [{result['action']}]")
        print(f"Tutor: {result['response']}")
        print()
        time.sleep(0.5)
    
    print("✅ Benefit: Adaptive, checks understanding, builds step-by-step\n")
    
    # Show student progress
    summary = tutor.get_student_summary(student_id)
    print(f"Student Progress Summary:")
    print(f"  - Total interactions: {summary['interaction_count']}")
    print(f"  - Current topic: {summary['current_topic']}")
    print(f"  - Recent actions: {', '.join(summary['recent_actions'])}")
    print()


def demo_comparison():
    """Side-by-side comparison of same question"""
    print_separator("SIDE-BY-SIDE COMPARISON")
    
    question = "What is recursion?"
    
    print(f"Question: {question}\n")
    
    print("Normal LLM Response:")
    print("  → Recursion is when a function calls itself. It has a base case")
    print("     and recursive case. Example: factorial(n) = n * factorial(n-1)")
    print()
    
    print("JEPA Tutor Response:")
    tutor = JEPATutorEngine(use_llm=False)
    result = tutor.respond_to_student("comparison_student", question, topic="recursion")
    print(f"  → Action: [{result['action']}]")
    print(f"  → {result['response']}")
    print()


def demo_action_adaptation():
    """Show how actions adapt based on student state"""
    print_separator("ACTION ADAPTATION DEMO")
    
    tutor = JEPATutorEngine(use_llm=False)
    student_id = "adaptation_demo"
    tutor.reset_student(student_id)
    
    # Same question asked multiple times - different actions
    question = "I'm confused about this"
    
    print("Asking the same question multiple times:\n")
    
    for i in range(4):
        result = tutor.respond_to_student(student_id, question, topic="variables")
        print(f"Attempt {i+1}:")
        print(f"  Action: {result['action']}")
        print(f"  Response: {result['response'][:100]}...")
        print()
        time.sleep(0.3)
    
    print("Notice: Actions change based on interaction history!\n")


def main():
    """Run all demos"""
    print("\n" + "="*70)
    print("  JEPA TUTOR SYSTEM - PHASE 1 DEMO")
    print("  Comparing Normal LLM vs Adaptive JEPA Tutor")
    print("="*70)
    
    # Demo 1: Normal LLM
    demo_normal_llm()
    
    input("Press Enter to see JEPA Tutor behavior...")
    
    # Demo 2: JEPA Tutor
    demo_jepa_tutor()
    
    input("Press Enter for side-by-side comparison...")
    
    # Demo 3: Comparison
    demo_comparison()
    
    input("Press Enter to see action adaptation...")
    
    # Demo 4: Action adaptation
    demo_action_adaptation()
    
    print_separator("DEMO COMPLETE")
    print("Phase 1 Status: ✅ Working")
    print("\nNext Steps:")
    print("  1. Create action-labeled training data")
    print("  2. Train action classifier with JEPA embeddings")
    print("  3. Fine-tune LLM on teaching-specific data")
    print("  4. Replace mock responses with actual LLM generation")
    print("\nSee README_TUTOR.md for detailed implementation plan")


if __name__ == "__main__":
    main()
