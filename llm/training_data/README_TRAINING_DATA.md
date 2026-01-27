# Training Data for JEPA Tutor System

## Overview

This directory contains structured training data extracted from **Unit 1: Some Basic Concepts of Chemistry** textbook chapter, converted into 4 outputs for training the JEPA-based adaptive tutor system.

## Source Material

- **Textbook**: Chemistry Class 11 (NCERT)
- **Chapter**: Unit 1 - Some Basic Concepts of Chemistry
- **PDF**: kech101.pdf
- **Content**: 1831 lines covering fundamental chemistry concepts

## Generated Outputs

### OUTPUT 1: Concept Graph (`output1_concept_graph.json`)

**Purpose**: Structured knowledge representation

**Contains**:
- 10 core concepts from the chapter
- Prerequisites for each concept
- Common student confusions
- Concrete examples from textbook

**Concepts Covered**:
1. Nature of Matter
2. States of Matter
3. Classification of Matter
4. Pure Substances
5. Elements
6. Compounds
7. Mixtures
8. Physical Properties
9. Chemical Properties
10. Particle Theory of Matter

**Format**:
```json
{
  "chapter": "Unit 1: Some Basic Concepts of Chemistry",
  "concepts": [
    {
      "name": "concept_name",
      "prerequisites": ["prerequisite_concepts"],
      "confusions": ["common_misconceptions"],
      "examples": ["concrete_examples"]
    }
  ]
}
```

### OUTPUT 2: Teaching Actions (`output2_teaching_actions.json`)

**Purpose**: Define pedagogical strategies for each concept

**Contains**:
- 6 teaching actions per concept (60 total actions)
- Goal for each action
- Aligned with tutor system's action predictor

**Actions**:
1. `ask_warmup_question` - Activate prior knowledge
2. `give_simple_analogy` - Use everyday comparisons
3. `give_definition` - Provide formal definition
4. `give_example` - Show concrete instances
5. `clarify_confusion` - Address misconceptions
6. `revise` - Summarize key points

**Format**:
```json
[
  {
    "concept": "concept_name",
    "actions": [
      {
        "action": "action_type",
        "goal": "pedagogical_goal"
      }
    ]
  }
]
```

### OUTPUT 3: State Transitions (`output3_state_transitions.json`)

**Purpose**: JEPA training data - learning trajectories

**Contains**:
- 570 state transitions (57 per concept × 10 concepts)
- Realistic learning paths
- State progression patterns

**States**:
- `no_idea` - Student has no understanding
- `partial` - Student has incomplete understanding
- `confused` - Student has misconceptions
- `understood` - Student has mastered concept

**Learning Patterns**:
1. Smooth progression: no_idea → partial → understood
2. Confusion then clarity: no_idea → confused → partial → understood
3. Multiple examples needed: partial → partial → understood
4. Revision needed: partial → confused → partial → understood
5. Quick learner: no_idea → partial → understood
6. Slow learner: multiple steps with repetition

**Format**:
```json
[
  {
    "state_t": {
      "concept": "concept_name",
      "level": "current_state"
    },
    "action": "teaching_action",
    "state_t1": {
      "concept": "concept_name",
      "level": "next_state"
    }
  }
]
```

**This is the core JEPA training data**: The model learns to predict state transitions based on actions.

### OUTPUT 4: Teaching Prompts (`output4_teaching_prompts.json`)

**Purpose**: LLM prompt templates for generating teaching responses

**Contains**:
- 5 prompt templates per concept (50 total)
- Context-aware prompts for different student states
- Pedagogical guidance embedded in prompts

**Prompt Types**:
1. For confused students (use analogies)
2. For beginners (build on prior knowledge)
3. For partial understanding (fill gaps)
4. For assessment (check understanding)
5. For clarifying misconceptions (gentle correction)

**Format**:
```json
{
  "concept_name": [
    "Prompt template 1 with {concept} placeholder",
    "Prompt template 2 for different scenario",
    ...
  ]
}
```

## Usage in JEPA Tutor System

### Phase 2 Training Pipeline

1. **Train Action Classifier**:
   ```python
   # Use OUTPUT 3 (state transitions) to train action predictor
   from action_predictor import TeachingActionPredictor
   
   predictor = TeachingActionPredictor(model_path="...", use_ml=True)
   
   # Load transitions
   with open('output3_state_transitions.json') as f:
       transitions = json.load(f)
   
   # Train classifier to predict actions based on states
   predictor.train_classifier(transitions)
   ```

2. **Create Teaching Dataset**:
   ```python
   # Convert to JEPA training format
   # Each example: (student_context, teaching_action, response)
   
   teaching_data = []
   for transition in transitions:
       context = f"Student state: {transition['state_t']['level']} on {transition['state_t']['concept']}"
       action = transition['action']
       # Generate response using prompts from OUTPUT 4
       teaching_data.append({
           "messages": [
               {"role": "system", "content": get_prompt(concept, action)},
               {"role": "user", "content": context},
               {"role": "assistant", "content": response, "action": action}
           ]
       })
   ```

3. **Train JEPA Model**:
   ```bash
   python finetune.py \
     --train_file training_data/teaching_train.jsonl \
     --model_name meta-llama/Llama-3.2-1B-Instruct \
     --output_dir ./models/chemistry-tutor \
     --lora --lora_rank 16 \
     --lbd 0.1 --predictors 1
   ```

## Statistics

- **Concepts**: 10
- **Teaching Actions**: 60 (6 per concept)
- **State Transitions**: 570 (57 per concept)
- **Teaching Prompts**: 50 (5 per concept)
- **Total Training Examples**: 570 state transitions

## Key Features

### 1. Grounded in Textbook
- All concepts extracted from actual textbook content
- Examples taken directly from source material
- No hallucinated information

### 2. Pedagogically Sound
- Actions based on established teaching methods
- Socratic questioning, analogies, scaffolding
- Addresses common student misconceptions

### 3. Realistic Learning Paths
- Multiple progression patterns
- Accounts for confusion and revision
- Models different learner types

### 4. JEPA-Compatible
- State transitions format matches JEPA training
- Enables learning of teaching action prediction
- Supports adaptive behavior

## Next Steps

1. **Expand Dataset**: Process remaining chapters (kech102-kech1ps)
2. **Generate Responses**: Use GPT-4 or human tutors to create actual teaching responses
3. **Create JSONL Format**: Convert to format expected by finetune.py
4. **Train Models**: Run JEPA training pipeline
5. **Evaluate**: Test action prediction accuracy and teaching quality

## File Structure

```
training_data/
├── README_TRAINING_DATA.md          # This file
├── output1_concept_graph.json       # Knowledge structure
├── output2_teaching_actions.json    # Pedagogical strategies
├── output3_state_transitions.json   # JEPA training data
└── output4_teaching_prompts.json    # LLM prompt templates
```

## Validation

All outputs validated for:
- ✅ Valid JSON format
- ✅ No hallucinated content (all from textbook)
- ✅ Complete coverage of chapter concepts
- ✅ Pedagogically appropriate actions
- ✅ Realistic state transitions
- ✅ Context-aware prompts

## Credits

- **Source**: NCERT Chemistry Class 11 Textbook
- **Extraction**: Automated from kech101.pdf
- **Structure**: Designed for JEPA tutor system
- **Format**: Compatible with existing tutor architecture
