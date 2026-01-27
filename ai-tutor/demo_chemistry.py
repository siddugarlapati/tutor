#!/usr/bin/env python3
"""
Demo of AI Chemistry Tutor with pre-set questions
Shows the teaching style without needing interactive input
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def demo_tutor():
    print("=" * 70)
    print("AI CHEMISTRY TUTOR - Demo Session")
    print("11th Grade Chemistry - Teaching Style Demonstration")
    print("=" * 70)
    print()
    
    # Sample questions and responses
    qa_pairs = [
        {
            "question": "What is an atom?",
            "response": """An atom is the smallest unit of matter that retains the properties of an element. Think of it like a tiny building block - just like LEGO bricks make up structures, atoms make up everything around us! 🧱

**Structure of an atom:**
- **Nucleus** (center): Contains protons (+) and neutrons (neutral)
- **Electrons** (-): Orbit around the nucleus in shells

**Example:** A hydrogen atom has:
- 1 proton in the nucleus
- 1 electron orbiting around it
- It's the simplest atom!

**Real-world analogy:** Think of the atom like our solar system:
- Nucleus = Sun (center)
- Electrons = Planets (orbiting)

Would you like to know more about the parts of an atom or how atoms combine?"""
        },
        {
            "question": "What's the difference between an element and a compound?",
            "response": """Great question! This is a fundamental concept in chemistry. Let me explain with examples:

**ELEMENT** 🔬
- Made of only ONE type of atom
- Cannot be broken down chemically
- Examples: Gold (Au), Oxygen (O₂), Carbon (C)

**COMPOUND** 🧪
- Made of TWO or MORE different elements chemically combined
- Can be broken down into simpler substances
- Examples: Water (H₂O), Salt (NaCl), Sugar (C₁₂H₂₂O₁₁)

**Key Difference:**
Think of it like cooking:
- **Element** = A single ingredient (like salt)
- **Compound** = A recipe combining ingredients (like cake = flour + eggs + sugar)

**Important:** Compounds have DIFFERENT properties than their elements!
- Hydrogen (H) = explosive gas
- Oxygen (O) = helps things burn
- Water (H₂O) = puts out fires! 💧

Can you think of other compounds you use daily?"""
        },
        {
            "question": "Explain chemical bonding",
            "response": """Chemical bonds are the forces that hold atoms together! Think of them as the "glue" between atoms. 🔗

**Three Main Types:**

1. **IONIC BONDING** ⚡
   - One atom GIVES electrons, another TAKES them
   - Forms between metals and non-metals
   - Example: Na + Cl → NaCl (table salt)
   - Like a relationship where one person gives, one receives

2. **COVALENT BONDING** 🤝
   - Atoms SHARE electrons equally
   - Forms between non-metals
   - Example: H + H → H₂ (hydrogen gas)
   - Like friends sharing toys

3. **METALLIC BONDING** 🌊
   - Electrons move freely (like a "sea")
   - Only in metals
   - Why metals conduct electricity!

**Real-world analogy:**
- Ionic = Magnet attraction (opposite charges)
- Covalent = Holding hands (sharing)
- Metallic = Swimming pool (electrons flow freely)

**Why do atoms bond?**
To become more stable! Atoms want to have full outer electron shells (like completing a puzzle).

Which type of bonding would you like to explore deeper?"""
        },
        {
            "question": "What is a heterogeneous mixture?",
            "response": """Excellent question! Let's break down mixtures:

**HETEROGENEOUS MIXTURE** 🥗
- Components are NOT uniformly distributed
- You can SEE the different parts
- Can be separated physically (no chemical reaction needed)

**Examples:**
1. **Salad** - You can see lettuce, tomatoes, cucumbers separately
2. **Sand and water** - Sand settles at bottom
3. **Oil and water** - They don't mix, form layers
4. **Pizza** - You can see cheese, sauce, toppings
5. **Concrete** - Cement, sand, gravel visible

**Contrast with HOMOGENEOUS mixture:**
- Uniform throughout
- Can't see individual components
- Example: Salt water (looks like pure water)

**How to identify:**
Ask yourself: "Can I see different parts?"
- YES → Heterogeneous
- NO → Homogeneous

**Separation methods:**
- Filtration (sand from water)
- Decantation (oil from water)
- Magnetic separation (iron filings from sand)

**Real-life application:**
When you make fruit salad, it's heterogeneous - you can pick out fruits you don't like! 🍎🍌🍇

Would you like to know about separation techniques or homogeneous mixtures?"""
        },
        {
            "question": "What are the states of matter?",
            "response": """Matter exists in different states! Let's explore them:

**THREE MAIN STATES:** 🌡️

1. **SOLID** 🧊
   - Fixed shape and volume
   - Particles packed tightly, vibrate in place
   - Example: Ice, wood, metal
   - Like people standing in a crowded elevator

2. **LIQUID** 💧
   - Fixed volume, takes shape of container
   - Particles close but can slide past each other
   - Example: Water, oil, juice
   - Like people in a room, moving around

3. **GAS** 💨
   - No fixed shape or volume, fills container
   - Particles far apart, move freely
   - Example: Air, steam, oxygen
   - Like people in a huge stadium, spread out

**BONUS: Two more states!**
4. **PLASMA** ⚡ - Super hot gas (lightning, stars)
5. **BOSE-EINSTEIN CONDENSATE** ❄️ - Super cold (lab only)

**Phase Changes:**
- Solid → Liquid = Melting (ice → water)
- Liquid → Gas = Evaporation (water → steam)
- Gas → Liquid = Condensation (steam → water)
- Liquid → Solid = Freezing (water → ice)

**Real-world example: WATER**
- Ice (solid) at 0°C
- Water (liquid) at 25°C
- Steam (gas) at 100°C
Same substance, different states!

What state of matter interests you most?"""
        }
    ]
    
    # Display demo conversations
    for i, qa in enumerate(qa_pairs, 1):
        print(f"\n{'='*70}")
        print(f"EXAMPLE {i}")
        print(f"{'='*70}\n")
        
        print(f"🎓 Student: {qa['question']}")
        print()
        print(f"👨‍🏫 Tutor:\n{qa['response']}")
        print()
        
        if i < len(qa_pairs):
            input("Press Enter to see next example...")
    
    print("\n" + "="*70)
    print("TEACHING STYLE SUMMARY")
    print("="*70)
    print("""
✅ **What you saw:**

1. **Clear Explanations** - Simple language, no jargon
2. **Real-World Examples** - Relatable analogies (LEGO, cooking, solar system)
3. **Visual Aids** - Emojis and formatting for better understanding
4. **Structured Content** - Bullet points, numbered lists
5. **Engagement** - Questions at the end to check understanding
6. **Progressive Learning** - Builds from simple to complex
7. **Multiple Examples** - Different contexts for same concept
8. **Practical Applications** - How it relates to daily life

**Teaching Philosophy:**
- Start with what students know
- Use analogies they can relate to
- Check understanding frequently
- Encourage questions
- Make chemistry fun and accessible!

This is just a demo with pre-written responses. The full system with LLM
will be even more adaptive and personalized to each student's needs.
    """)
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("""
To use this with your actual chemistry syllabus:

1. **Provide your Google Drive link** with chemistry notes
2. I'll download and process the content
3. Load it into the knowledge base
4. The tutor will use YOUR syllabus to teach

The tutor will then:
- Answer questions based on YOUR curriculum
- Use examples from YOUR textbook
- Follow YOUR teaching style
- Cover YOUR specific topics

Ready to proceed with your syllabus? Share the Google Drive link!
    """)

if __name__ == "__main__":
    demo_tutor()
