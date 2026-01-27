#!/bin/bash

# Phase 2C: Train JEPA Model for Chemistry Tutor
# This script trains the JEPA model on chemistry teaching data

echo "======================================================================"
echo "  PHASE 2C: TRAINING JEPA CHEMISTRY TUTOR"
echo "======================================================================"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo ""
    echo "Activating virtual environment..."
    source venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo ""
    echo "⚠️  Virtual environment not found!"
    echo "Please run: ./setup_venv_and_install.sh first"
    exit 1
fi

# Configuration
MODEL_NAME="Qwen/Qwen2-1.5B-Instruct"
OUTPUT_DIR="./models/chemistry-tutor-ch1"
TRAIN_FILE="datasets/chemistry_ch1_train_final.jsonl"
EVAL_FILE="datasets/chemistry_ch1_test_final.jsonl"

# Training parameters
BATCH_SIZE=4
GRAD_ACCUM=4
LEARNING_RATE=2e-5
NUM_EPOCHS=4
LORA_RANK=16
LBD=0.1  # JEPA loss weight
GAMMA=1.0  # LLM loss weight
PREDICTORS=1  # Number of predictor tokens

echo ""
echo "Configuration:"
echo "  Model: $MODEL_NAME"
echo "  Output: $OUTPUT_DIR"
echo "  Train examples: $(wc -l < $TRAIN_FILE)"
echo "  Test examples: $(wc -l < $EVAL_FILE)"
echo "  Batch size: $BATCH_SIZE"
echo "  Gradient accumulation: $GRAD_ACCUM"
echo "  Learning rate: $LEARNING_RATE"
echo "  Epochs: $NUM_EPOCHS"
echo "  LoRA rank: $LORA_RANK"
echo "  JEPA loss weight (λ): $LBD"
echo "  LLM loss weight (γ): $GAMMA"
echo ""

# Check if files exist
if [ ! -f "$TRAIN_FILE" ]; then
    echo "❌ Error: Training file not found: $TRAIN_FILE"
    exit 1
fi

if [ ! -f "$EVAL_FILE" ]; then
    echo "❌ Error: Evaluation file not found: $EVAL_FILE"
    exit 1
fi

echo "Starting training..."
echo ""

# Run training
python finetune.py \
  --train_file "$TRAIN_FILE" \
  --eval_file "$EVAL_FILE" \
  --model_name "$MODEL_NAME" \
  --output_dir "$OUTPUT_DIR" \
  --max_length 512 \
  --batch_size $BATCH_SIZE \
  --grad_accum $GRAD_ACCUM \
  --learning_rate $LEARNING_RATE \
  --num_epochs $NUM_EPOCHS \
  --lora \
  --lora_rank $LORA_RANK \
  --lbd $LBD \
  --gamma $GAMMA \
  --predictors $PREDICTORS \
  --eval_steps 20 \
  --finetune_seed 42

# Check if training succeeded
if [ $? -eq 0 ]; then
    echo ""
    echo "======================================================================"
    echo "  TRAINING COMPLETE!"
    echo "======================================================================"
    echo ""
    echo "Model saved to: $OUTPUT_DIR"
    echo ""
    echo "Next steps:"
    echo "  1. Train action classifier (Phase 2D)"
    echo "  2. Integrate into tutor system (Phase 2E)"
    echo "  3. Test with real students"
    echo ""
else
    echo ""
    echo "❌ Training failed. Check error messages above."
    exit 1
fi
