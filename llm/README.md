# LLM-JEPA + Adaptive Tutor System

This repository contains the original LLM-JEPA implementation plus an **adaptive tutoring system** that uses JEPA representations to create pedagogical, student-aware AI.

## 🎯 What's New: JEPA Tutor System

We've extended LLM-JEPA to build an **adaptive education AI** that:
- **Predicts teaching actions** (ask questions, explain, give examples) using JEPA embeddings
- **Remembers student context** (past interactions, learning progress, mistakes)
- **Adapts teaching strategy** based on student state and interaction history
- **Teaches step-by-step** using pedagogical patterns (Socratic method, scaffolding)

### Quick Start - Try the Tutor Demo

```bash
# Run tests (no PyTorch needed for Phase 1)
python3 test_phase1.py

# See the adaptive tutor in action
python3 demo_auto.py
```

**See**: `README_TUTOR.md` for complete tutor system documentation

---

## 📚 Original LLM-JEPA Documentation

### Set Up

See `setup.sh`.

**NOTE**: Do NOT run `setup.sh` directly. Read the file, choose the configuration for your environment, and execute the relevant commands manually.

## 📖 Original LLM-JEPA Features

### LLM-JEPA Fine-tuning

The fine-tuning script is in `finetune.py`. A convenient driver script, `run.sh`, provides `run_regular()` for standard fine-tuning, and `run_jepa()` for LLM-JEPA fine-tuning.

For all experiments, we fix number of epochs to 4. The `last_token` setting depends on the model family; see the commented lines in `run.sh` for how to set it. Each configuration is run with 5 random seeds. We report mean accuracy and standard deviation.

The original implementation required two additional forward passes to encode `Text` and `Code` separately. The latest version combines them into a single forward pass using a 4D additive attention mask. Enable this feature with `--additive_mask`. **NOTE**: `--additive_mask` may not work if the tokenizer applies left-padding.

## Large models

Similarly, we provide `finetune8bh200.py` and `run8bh200.sh` for training modesl up to 8B parameters on NVIDIA H200 GPUs.

## LLM-JEPA with LoRA

Use `--lora` and `--lora_rank <N>` to enable LoRA fine-tuning for LLM-JEPA.

## Pretraining

Use `--pretrain` to start from randomly initialized weights.

For pretraining on the `paraphrase` dataset, pass `--plain --trainall` to disable the OpenAI message format, train next-token prediction, and jointly minimize distances between paraphrase variants.

After pretaining, fine-tune with `--plain` on `rotten_tomatoes` and `yelp`. For evaluation, run with `--plain --statswith` to bypass the OpenAI message format and score only the first token(the model isn't instruction-tuned, so it may not emit a clean stop).

## Ablation of JEPA-loss

We provide several options for ablating JEPA-loss in `finetune.py`:

*  L2 norm: pass `--jepa_l2`
*  Mean squred error: pass `--jepa_mse`
*  Prepend `[PRED]` token to `Text`: pass `--front_pred`
*  Let `Code` predict `Text`: pass `--reverse_pred`
*  Use InfoNCE loss, pass `--infonce`

## FLOPs

To track FLOPs per step, pass `--track_flop` to `finetune.py`. This prints the FLOPs for the first 10 steps. The total FLOPs can be estimated as `PER_STEP_FLOPS * NUMBER_OF_STEPS`. When `--jepa_ratio` is enabled (see [Random JEPA-loss Dropout](#random-jepa-loss-dropout) below), FLOPs may vary across steps; in this case, use the _average_ FLOPs per step instead.

For fair comparisons, we provide `--same_flop`, which computes the number of training steps required to match the total FLOPs of standard fine-tuning, taking into account `--additive_mask` and/or `--jepa_ratio`. Checkpoints are saved at those steps and can be used for evaluatioin. 

*  If `--additive_mask` is enabled, the same number of steps requires `2X` the compute.
*  If `--jepa_ratio` is set to `1 - alpha`, the same number of steps use `(2 - alpha)X` the compute.

## Random JEPA-loss Dropout

The fine-tuning script `finetune.py` supports `--jepa_ratio` to implement **random JEPA-loss dropout**. The idea is that randomly dorpping some JEPA-loss has little impact on performance, but can substaintially reduce compute cost.

When dropout is active, the extra forward pass for `Enc(Text)` and `Enc(Code)` is skipped. If the dropout rate `LD = alpha`, then correspondingly `--jepa_ratio` should be set to `1 - alpha`. On average, one training step costs `(2 - alpha)X` the compute of standard fine-tuning.

Empirical results show that LLM-JEPA can tolerate aggressive dropout rate (e.g., `LD = 0.75`), requiring `1.25X` the compute while maintaining fine-tuning performance.

## Datasets

Most datasets include `_train.jsonl` and `_test.jsonl` files for fine-tuning and evaluation, respectively. The originals come from prior publications; we preprocessed them and include the results here for convenience.

*  `synth` and `turk`, from https://arxiv.org/abs/1608.03000
*  `gsm8k`, from https://arxiv.org/abs/2110.14168
*  `spider`, from https://arxiv.org/abs/1809.08887. You also need to unzip `spider_data.zip` which contains `sqlite` databases to execute and evaluate the generated queries.
*  `paraphrase`, from HuggingFace `cestwc/paraphrase` dataset. Only have `train` split, for pre-training only.
*  `rotten_tomatoes`, from HuggingFace `cornell-movie-review-data/rotten_tomatoes` dataset. Used for fine-tuning and evaluating models pretrained by `paraphrase` dataset.
*  `yelp`, from HuggingFace `Yelp/yelp_review_full` dataset. Used for fine-tuning and evaluating models pretrained by `paraphrase` dataset.
*  `nq_open`, from https://arxiv.org/abs/1906.00300.
*  `hellaswag`, from HuggingFace `hellaswag` dataset.

---

## 🎓 Tutor System Architecture

### How It Works

```
Student Question → Student State → Action Predictor → LLM → Adaptive Response
                        ↓              (JEPA-based)        ↓
                   [Memory DB]                      [Update State]
```

### Components

**New Files** (Tutor System):
- `student_state.py` - Tracks student learning history and context
- `action_predictor.py` - Predicts teaching actions using JEPA embeddings
- `tutor_engine.py` - Main orchestrator coordinating all components
- `demo_auto.py` - Demonstration of adaptive vs normal LLM behavior
- `test_phase1.py` - Component tests
- `README_TUTOR.md` - Complete tutor system documentation
- `PHASE1_COMPLETE.md` - Implementation status and next steps

**Original Files** (Unchanged):
- `finetune.py` - JEPA training (DO NOT MODIFY)
- `evaluate.py` - Model evaluation (DO NOT MODIFY)
- `datasets/` - Training datasets

### Teaching Actions

The system predicts 6 pedagogical actions:
1. **ask_guiding_question** - Socratic method, guide discovery
2. **explain_concept** - Step-by-step explanations
3. **provide_example** - Concrete illustrations
4. **give_hint** - Subtle nudges without answers
5. **correct_mistake** - Gentle corrections
6. **assess_understanding** - Check comprehension

### Example: Normal LLM vs JEPA Tutor

**Normal LLM** (direct, no adaptation):
```
Student: "I don't understand recursion"
LLM: "Recursion is when a function calls itself. Example: factorial(n)..."
```

**JEPA Tutor** (adaptive, pedagogical):
```
Student: "I don't understand recursion"
Action: [ask_guiding_question]
Tutor: "Before I explain, can you tell me what you already know?"

Student: "I know functions can call other functions"
Action: [explain_concept]
Tutor: "Great! Let me break down recursion step by step..."

Student: "Can you show me an example?"
Action: [provide_example]
Tutor: "Here's a concrete example: counting down from 5..."
```

### Implementation Status

**Phase 1: ✅ COMPLETE**
- Student state management working
- Rule-based action prediction working
- Mock response generation working
- All tests passing
- Demo functional

**Phase 2: 🔄 IN PROGRESS**
- Create action-labeled teaching dataset
- Train JEPA model on teaching data
- Train action classifier using JEPA embeddings
- Integrate ML components

**Phase 3: 📋 PLANNED**
- Database storage (SQLite/PostgreSQL)
- API wrapper (FastAPI)
- Production hardening
- Monitoring and evaluation

### Usage

```python
from tutor_engine import JEPATutorEngine

# Initialize tutor (Phase 1: mock mode)
tutor = JEPATutorEngine(use_llm=False)

# Interact with student
response = tutor.respond_to_student(
    student_id="student_001",
    question="What is recursion?",
    topic="recursion"
)

print(f"Action: {response['action']}")
print(f"Response: {response['response']}")
```

### Key Design Principles

1. ✅ **Original repo unchanged** - No modifications to `finetune.py` or `evaluate.py`
2. ✅ **Token loss preserved** - Essential for LLM text generation
3. ✅ **JEPA for planning** - Uses representations for action prediction, not text generation
4. ✅ **External memory** - Student state stored separately, not in model
5. ✅ **Modular design** - Easy to upgrade components independently

### Documentation

- **README_TUTOR.md** - Complete tutor system guide
- **PHASE1_COMPLETE.md** - Current status and next steps
- **demo_auto.py** - Working demonstration
- **test_phase1.py** - Verification tests

---

## 📖 Original LLM-JEPA Features


---

## 🚀 Quick Reference

### For Tutor System Users

```bash
# Test all components
python3 test_phase1.py

# Run demo
python3 demo_auto.py

# Use in code
python3 -c "
from tutor_engine import JEPATutorEngine
tutor = JEPATutorEngine(use_llm=False)
result = tutor.respond_to_student('student_001', 'What is recursion?', 'recursion')
print(f'Action: {result[\"action\"]}')
print(f'Response: {result[\"response\"]}')
"
```

### For LLM-JEPA Researchers

```bash
# Standard JEPA fine-tuning
python finetune.py \
  --train_file datasets/synth_train.jsonl \
  --eval_file datasets/synth_test.jsonl \
  --model_name meta-llama/Llama-3.2-1B-Instruct \
  --output_dir ./models/llama3-jepa \
  --lora --lora_rank 16 \
  --lbd 0.1 --predictors 1

# Evaluate
python evaluate.py \
  --model_name ./models/llama3-jepa \
  --original_model_name meta-llama/Llama-3.2-1B-Instruct \
  --input_file datasets/synth_test.jsonl \
  --output_file results.jsonl
```

### File Structure

```
llm-jepa/
├── README.md                    # This file
├── README_TUTOR.md              # Tutor system documentation
├── PHASE1_COMPLETE.md           # Implementation status
│
├── finetune.py                  # Original JEPA training
├── evaluate.py                  # Original evaluation
├── run.sh                       # Training scripts
│
├── student_state.py             # NEW: Student memory
├── action_predictor.py          # NEW: Action prediction
├── tutor_engine.py              # NEW: Main orchestrator
├── demo_auto.py                 # NEW: Demo script
├── test_phase1.py               # NEW: Tests
│
├── datasets/                    # Training data
│   ├── synth_train.jsonl
│   ├── gsm8k_train.jsonl
│   └── ...
│
└── student_states/              # NEW: Student data (runtime)
```

## 📄 License

Same as original LLM-JEPA repository

## 🙏 Acknowledgments

- Original LLM-JEPA implementation: https://github.com/galilai-group/llm-jepa
- Tutor system extension: Built on top of LLM-JEPA for adaptive education AI

## 📞 Support

- **Tutor System**: See `README_TUTOR.md` and `PHASE1_COMPLETE.md`
- **LLM-JEPA**: Refer to original repository documentation
- **Issues**: Check test results with `python3 test_phase1.py`
