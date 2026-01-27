"""
Generate high-quality teaching responses based on textbook content

This creates realistic tutor responses by:
1. Using actual textbook content
2. Applying pedagogical patterns
3. Adapting to student state
4. Following teaching action guidelines
"""

import json
import random

# Textbook content extracted from kech101.pdf
TEXTBOOK_CONTENT = {
    "Nature of Matter": {
        "definition": "Anything which has mass and occupies space is called matter.",
        "examples": ["book", "pen", "pencil", "water", "air", "all living beings"],
        "key_points": [
            "Matter has mass",
            "Matter occupies space",
            "Everything around us is composed of matter"
        ]
    },
    "States of Matter": {
        "definition": "Matter can exist in three physical states: solid, liquid and gas.",
        "solid": "Particles are held very close to each other in an orderly fashion with not much freedom of movement. Solids have definite volume and definite shape.",
        "liquid": "Particles are close to each other but they can move around. Liquids have definite volume but do not have definite shape.",
        "gas": "Particles are far apart and their movement is easy and fast. Gases have neither definite volume nor definite shape.",
        "examples": ["ice-water-steam transformation"],
        "interconversion": "States are interconvertible by changing temperature and pressure"
    },
    "Classification of Matter": {
        "definition": "Matter can be classified as mixtures or pure substances.",
        "mixture": "Contains particles of two or more pure substances in any ratio with variable composition",
        "pure_substance": "All constituent particles are same in chemical nature with fixed composition",
        "examples": {
            "homogeneous": ["sugar solution", "air"],
            "heterogeneous": ["salt and sugar mixture", "grains and pulses with dirt"]
        }
    },
    "Pure Substances": {
        "definition": "Substances with fixed composition of constituent particles",
        "characteristics": [
            "Fixed composition",
            "Cannot be separated by physical methods",
            "Properties are characteristic"
        ],
        "examples": ["copper", "silver", "gold", "water", "glucose"]
    },
    "Elements": {
        "definition": "Particles consist of only one type of atoms",
        "characteristics": [
            "Cannot be broken down by chemical methods",
            "May exist as atoms or molecules",
            "All atoms are of one type"
        ],
        "examples": {
            "atomic": ["sodium", "copper", "silver"],
            "molecular": ["hydrogen (H2)", "oxygen (O2)", "nitrogen (N2)"]
        }
    },
    "Compounds": {
        "definition": "Formed when two or more atoms of different elements combine in a definite ratio",
        "characteristics": [
            "Fixed ratio of elements",
            "Properties different from constituent elements",
            "Cannot be separated by physical methods",
            "Require chemical methods for separation"
        ],
        "examples": {
            "water": "H2O - hydrogen and oxygen are gases, water is liquid that extinguishes fire",
            "carbon_dioxide": "CO2 - two oxygen atoms combined with one carbon atom"
        }
    },
    "Mixtures": {
        "definition": "Physical combination of two or more substances with variable composition",
        "characteristics": [
            "Variable composition",
            "Components retain their properties",
            "Can be separated by physical methods"
        ],
        "separation_methods": ["hand-picking", "filtration", "crystallisation", "distillation"],
        "examples": ["tea", "air", "sugar solution", "salt water"]
    },
    "Physical Properties": {
        "definition": "Properties that can be measured without changing identity or composition",
        "examples": ["colour", "odour", "melting point", "boiling point", "density"],
        "key_point": "Measurement does not require chemical change"
    },
    "Chemical Properties": {
        "definition": "Properties that require a chemical change to occur for measurement",
        "examples": ["acidity", "basicity", "combustibility", "reactivity with acids"],
        "key_point": "Observation requires transformation into new substance"
    },
    "Particle Theory of Matter": {
        "solid": "Particles close together in orderly fashion, vibrate in place",
        "liquid": "Particles close but mobile, can move around each other",
        "gas": "Particles far apart, move freely and fast",
        "key_concept": "Different states have different particle arrangements and spacing"
    }
}


def generate_warmup_question(concept, state):
    """Generate Socratic warmup questions"""
    questions = {
        "Nature of Matter": [
            "Before we start, can you tell me what you think matter is? What makes something 'matter'?",
            "Let me ask you this: Is air matter? What about your thoughts? How would you decide?",
            "Think about the things around you right now. What do they all have in common?"
        ],
        "States of Matter": [
            "Have you ever seen ice melt into water and then steam? What's changing there?",
            "Why do you think ice is hard but steam spreads out everywhere? What's different?",
            "Can you think of something that can be solid, liquid, and gas? What changes?"
        ],
        "Classification of Matter": [
            "If I give you salt water, is that one thing or two things mixed together? How can you tell?",
            "What's the difference between pure gold and a gold ring with other metals mixed in?",
            "Can you separate salt from salt water? What does that tell you about it?"
        ],
        "Elements": [
            "Can you break down gold into simpler substances? Why or why not?",
            "What do you think is the simplest form of matter that cannot be broken down further?",
            "If hydrogen gas has two atoms (H2), is it still an element or something else?"
        ],
        "Compounds": [
            "What happens when hydrogen burns in oxygen? Do you get a mixture or something new?",
            "Why does water put out fires when it's made of hydrogen (flammable) and oxygen (supports burning)?",
            "Can you separate water back into hydrogen and oxygen by filtering it?"
        ]
    }
    
    options = questions.get(concept, [f"What do you already know about {concept}?"])
    return random.choice(options)


def generate_analogy(concept, state):
    """Generate simple analogies"""
    analogies = {
        "States of Matter": "Think of people in different spaces. In a crowded elevator, people are packed tightly and can barely move - that's like a solid. In a hallway, people can move around each other but stay close - that's like a liquid. In a large playground, people spread out and move freely - that's like a gas.",
        
        "Elements": "Imagine LEGO blocks that cannot be broken into smaller pieces. An element is like having only one type of LEGO block. You might have many blocks, but they're all the same type. That's what makes it an element - pure, one type only.",
        
        "Compounds": "Think of baking a cake. You mix flour, eggs, and sugar (elements) in a specific recipe (fixed ratio). Once baked, you get cake (compound) - something completely different from the ingredients. You can't just pick out the flour anymore!",
        
        "Mixtures": "A mixture is like a fruit salad. You can see the different fruits, they keep their own taste, and you can pick them out if you want. Each fruit is still itself, just mixed together.",
        
        "Classification of Matter": "Imagine sorting items in your room. Pure substances are like boxes with only one type of item - all books or all toys. Mixtures are like boxes with different items mixed together.",
        
        "Physical Properties": "It's like describing a person's appearance - height, eye color, hair color. You're just observing and measuring, not changing who they are.",
        
        "Chemical Properties": "This is like testing how someone reacts in different situations. You have to actually put them in that situation to see what happens - and sometimes things change as a result."
    }
    
    return analogies.get(concept, f"Let me explain {concept} with a simple analogy...")


def generate_definition(concept, state):
    """Generate clear definitions with context"""
    content = TEXTBOOK_CONTENT.get(concept, {})
    definition = content.get("definition", "")
    
    if state == "no_idea":
        return f"Let me give you a clear definition to start with. {definition} Let me break this down for you..."
    elif state == "confused":
        return f"I see the confusion. Let's go back to the basic definition: {definition} The key point to understand is..."
    else:
        return f"Now that you have some understanding, here's the formal definition: {definition}"


def generate_example(concept, state):
    """Generate concrete examples from textbook"""
    content = TEXTBOOK_CONTENT.get(concept, {})
    
    examples_map = {
        "States of Matter": "Let's look at water - the perfect example. Ice is solid (particles close and ordered), water is liquid (particles close but mobile), and steam is gas (particles far apart and fast-moving). When you heat ice, you're giving energy to particles so they can move more freely.",
        
        "Compounds": "Take water (H₂O) as an example. Hydrogen is a flammable gas that burns with a 'pop' sound. Oxygen supports combustion - it helps things burn. But when they combine chemically to form water, you get a liquid that actually puts out fires! The properties are completely different from the elements. This shows that compounds have new properties.",
        
        "Elements": "Copper is a good example of an element. No matter how you try - heating it, hammering it, dissolving it - you cannot break copper down into simpler substances. It's made of only copper atoms. Same with gold, silver, or sodium.",
        
        "Mixtures": "Think of air - it's a mixture of nitrogen, oxygen, carbon dioxide, and other gases. Each gas keeps its own properties. Oxygen still supports burning even though it's mixed with nitrogen. You can separate these gases using physical methods like fractional distillation.",
        
        "Physical Properties": "When you measure the melting point of ice (0°C), you're observing a physical property. Yes, ice melts to water, but if you cool it back down, you get ice again. The substance (H₂O) hasn't changed into something new.",
        
        "Chemical Properties": "When paper burns, you're observing a chemical property (combustibility). The paper reacts with oxygen and transforms into ash, smoke, and gases. You cannot get the paper back - it's a new substance now."
    }
    
    return examples_map.get(concept, f"Here's an example of {concept}...")


def generate_clarification(concept, state):
    """Address common confusions"""
    clarifications = {
        "States of Matter": "A common confusion: students think liquid particles are far apart like gas particles. Actually, liquid particles are still close together - almost as close as in solids. The difference is that they can slide past each other. Gas particles are the ones that are truly far apart.",
        
        "Classification of Matter": "Here's where students often get confused: they think homogeneous mixtures (like sugar solution) are pure substances because they look uniform. But remember - a mixture can have variable composition. You can make sugar solution with different amounts of sugar. A pure substance always has the same composition.",
        
        "Pure Substances": "Many students think 'pure' means clean or filtered. In chemistry, 'pure' means fixed composition. Dirty gold is still pure gold (one substance). Clean salt water is still a mixture (two substances). It's about composition, not cleanliness.",
        
        "Elements": "Students get confused when they see H₂ or O₂. They ask: 'If there are two atoms, isn't it a compound?' No! It's still an element because both atoms are the same type. A compound needs different types of atoms.",
        
        "Compounds": "A key confusion: students expect compound properties to be a mix of element properties. But compounds have completely NEW properties. Water doesn't burn like hydrogen or support burning like oxygen - it does neither! It's a new substance with new properties.",
        
        "Mixtures": "Students often confuse mixtures with compounds. Key difference: mixtures have variable composition and can be separated physically. Compounds have fixed ratios and need chemical methods to separate."
    }
    
    return clarifications.get(concept, f"Let me clarify a common misunderstanding about {concept}...")


def generate_revision(concept, state):
    """Summarize key points"""
    content = TEXTBOOK_CONTENT.get(concept, {})
    
    revisions = {
        "States of Matter": "Let's review the three states: Solids have particles close together in fixed positions (definite shape and volume). Liquids have particles close but mobile (definite volume, no fixed shape). Gases have particles far apart and fast-moving (no definite shape or volume). States can change with temperature and pressure.",
        
        "Classification of Matter": "To summarize: Matter divides into pure substances and mixtures. Pure substances have fixed composition (elements and compounds). Mixtures have variable composition (homogeneous and heterogeneous). The key test: can you separate it by physical methods? If yes, it's a mixture.",
        
        "Elements": "Key points about elements: (1) Made of only one type of atom, (2) Cannot be broken down by any method, (3) May exist as single atoms (Na, Cu) or molecules (H₂, O₂), (4) All atoms in an element are identical.",
        
        "Compounds": "Remember these key facts: (1) Formed by chemical combination of elements, (2) Fixed ratio of elements, (3) Properties different from constituent elements, (4) Cannot be separated by physical methods, (5) Require chemical methods to break down."
    }
    
    return revisions.get(concept, f"Let's review what we've covered about {concept}...")


def generate_response(concept, state, action):
    """Generate appropriate response based on action type"""
    
    if action == "ask_warmup_question":
        return generate_warmup_question(concept, state)
    
    elif action == "give_simple_analogy":
        return generate_analogy(concept, state)
    
    elif action == "give_definition":
        return generate_definition(concept, state)
    
    elif action == "give_example":
        return generate_example(concept, state)
    
    elif action == "clarify_confusion":
        return generate_clarification(concept, state)
    
    elif action == "revise":
        return generate_revision(concept, state)
    
    else:
        return f"[Response for {action} on {concept}]"


def process_training_data(input_file, output_file):
    """Process all training examples and generate responses"""
    
    print("="*70)
    print("  GENERATING QUALITY TEACHING RESPONSES")
    print("="*70)
    
    with open(input_file) as f:
        examples = [json.loads(line) for line in f]
    
    print(f"\nProcessing {len(examples)} examples...")
    
    completed = []
    for idx, example in enumerate(examples):
        # Extract context
        user_context = example["messages"][1]["content"]
        action = example["messages"][2].get("action", "unknown")
        
        # Parse concept and state
        concept = "unknown"
        state = "partial"
        
        if "Concept:" in user_context:
            concept = user_context.split("Concept:")[1].strip()
        if "level:" in user_context:
            state = user_context.split("level:")[1].split("\n")[0].strip()
        
        # Generate response
        response = generate_response(concept, state, action)
        example["messages"][2]["content"] = response
        
        completed.append(example)
        
        if (idx + 1) % 50 == 0:
            print(f"  Progress: {idx + 1}/{len(examples)}")
    
    # Save
    with open(output_file, 'w') as f:
        for example in completed:
            f.write(json.dumps(example) + '\n')
    
    print(f"\n✅ Generated {len(completed)} responses")
    print(f"   Saved to: {output_file}")
    print("\n" + "="*70)


if __name__ == "__main__":
    # Process training data
    process_training_data(
        "datasets/chemistry_ch1_train.jsonl",
        "datasets/chemistry_ch1_train_final.jsonl"
    )
    
    # Process test data
    process_training_data(
        "datasets/chemistry_ch1_test.jsonl",
        "datasets/chemistry_ch1_test_final.jsonl"
    )
    
    print("\n✅ Phase 2B Complete!")
    print("\nReady for Phase 2C: Train JEPA Model")
