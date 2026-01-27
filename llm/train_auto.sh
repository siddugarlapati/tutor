#!/bin/bash

# Automated JEPA Chemistry Tutor Training Script
# This script handles everything automatically on your local machine

set -e  # Exit on error

echo "═══════════════════════════════════════════════════════════════════════"
echo "  AUTOMATED JEPA CHEMISTRY TUTOR TRAINING"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

# Check if we're in the right directory
if [ ! -f "finetune.py" ]; then
    echo "❌ Error: finetune.py not found. Please run this script from ~/llm/llm-jepa/"
    exit 1
fi

# Check if training data exists
if [ ! -f "datasets/chemistry_ch1_train_final.jsonl" ]; then
    echo "❌ Error: Training data not found. Generating now..."
    python3 generate_quality_responses.py
fi

echo "✅ All files found"
echo ""

# Check for GPU
echo "Checking hardware..."
if command -v nvidia-smi &> /dev/null; then
    GPU_AVAILABLE=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null || echo "none")
    if [ "$GPU_AVAILABLE" != "none" ]; then
        echo "✅ GPU detected: $GPU_AVAILABLE"
        USE_GPU=true
    else
        echo "⚠️  No GPU detected - training will use CPU (10-20 hours)"
        echo ""
        echo "RECOMMENDATION: Use Google Colab instead for 20x faster training!"
        echo "See: QUICK_START.txt or USE_GOOGLE_COLAB.md"
        echo ""
        read -p "Continue with CPU training? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            echo "Training cancelled. Use Google Colab for faster training."
            exit 0
        fi
        USE_GPU=false
    fi
else
    echo "⚠️  nvidia-smi not found - assuming CPU only"
    echo ""
    echo "RECOMMENDATION: Use Google Colab instead for 20x faster training!"
    echo "See: QUICK_START.txt or USE_GOOGLE_COLAB.md"
    echo ""
    read -p "Continue with CPU training? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Training cancelled. Use Google Colab for faster training."
        exit 0
    fi
    USE_GPU=false
fi

echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo "  STEP 1: CHECKING DEPENDENCIES"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

# Check Python packages
echo "Checking Python packages..."
MISSING_PACKAGES=()

for package in torch transformers peft datasets accelerate; do
    if ! python3 -c "import $package" 2>/dev/null; then
        MISSING_PACKAGES+=($package)
    fi
done

if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo "⚠️  Missing packages: ${MISSING_PACKAGES[*]}"
    echo ""
    read -p "Install missing packages now? (Y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Nn]$ ]]; then
        echo "Installing dependencies..."
        if [ -f "install_dependencies.sh" ]; then
            bash install_dependencies.sh
        else
            pip3 install torch transformers peft datasets accelerate protobuf sentencepiece
        fi
    else
        echo "❌ Cannot proceed without required packages"
        exit 1
    fi
fi

echo "✅ All dependencies installed"
echo ""

echo "═══════════════════════════════════════════════════════════════════════"
echo "  STEP 2: TRAINING CONFIGURATION"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""

MODEL_NAME="meta-llama/Llama-3.2-1B-Instruct"
OUTPUT_DIR="./models/chemistry-tutor-ch1"
TRAIN_FILE="datasets/chemistry_ch1_train_final.jsonl"
EVAL_FILE="datasets/chemistry_ch1_test_final.jsonl"
MAX_LENGTH=512
BATCH_SIZE=4
GRAD_ACCUM=4
LEARNING_RATE=2e-5
NUM_EPOCHS=4
LORA_RANK=16
LBD=0.1
GAMMA=1.0

# Adjust for CPU if needed
if [ "$USE_GPU" = false ]; then
    BATCH_SIZE=1
    GRAD_ACCUM=16
    echo "⚠️  CPU mode: Reduced batch size to 1, increased grad accumulation to 16"
fi

echo "Model: $MODEL_NAME"
echo "Output: $OUTPUT_DIR"
echo "Training data: $TRAIN_FILE (416 examples)"
echo "Test data: $EVAL_FILE (104 examples)"
echo "Epochs: $NUM_EPOCHS"
echo "Batch size: $BATCH_SIZE"
echo "Gradient accumulation: $GRAD_ACCUM"
echo "LoRA rank: $LORA_RANK"
echo "JEPA loss weight (λ): $LBD"
echo "LLM loss weight (γ): $GAMMA"
echo ""

if [ "$USE_GPU" = true ]; then
    echo "⏱️  Estimated time: 1-2 hours"
else
    echo "⏱️  Estimated time: 10-20 hours"
fi

echo ""
read -p "Start training now? (Y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Nn]$ ]]; then
    echo "Training cancelled"
    exit 0
fi

echo ""
echo "═══════════════════════════════════════════════════════════════════════"
echo "  STEP 3: TRAINING JEPA MODEL"
echo "═══════════════════════════════════════════════════════════════════════"
echo ""
echo "Starting training at $(date)"
echo "Keep this terminal open. Training will take a while..."
echo ""

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Run training
python3 finetune.py \
    --train_file "$TRAIN_FILE" \
    --eval_file "$EVAL_FILE" \
    --model_name "$MODEL_NAME" \
    --output_dir "$OUTPUT_DIR" \
    --max_length $MAX_LENGTH \
    --batch_size $BATCH_SIZE \
    --grad_accum $GRAD_ACCUM \
    --learning_rate $LEARNING_RATE \
    --num_epochs $NUM_EPOCHS \
    --lora \
    --lora_rank $LORA_RANK \
    --lbd $LBD \
    --gamma $GAMMA \
    --predictors 1 \
    --eval_steps 20 \
    --finetune_seed 42

TRAINING_EXIT_CODE=$?

echo ""
if [ $TRAINING_EXIT_CODE -eq 0 ]; then
    echo "═══════════════════════════════════════════════════════════════════════"
    echo "  ✅ TRAINING COMPLETE!"
    echo "═══════════════════════════════════════════════════════════════════════"
    echo ""
    echo "Model saved to: $OUTPUT_DIR"
    echo "Training completed at: $(date)"
    echo ""
    echo "═══════════════════════════════════════════════════════════════════════"
    echo "  NEXT STEPS"
    echo "═══════════════════════════════════════════════════════════════════════"
    echo ""
    echo "Phase 2D: Train Action Classifier (30 minutes)"
    echo "  Run: python3 train_action_classifier.py"
    echo ""
    echo "Phase 2E: Test Complete System"
    echo "  Run: python3 demo_auto.py"
    echo ""
    echo "See START_HERE.md for detailed instructions"
    echo ""
else
    echo "═══════════════════════════════════════════════════════════════════════"
    echo "  ❌ TRAINING FAILED"
    echo "═══════════════════════════════════════════════════════════════════════"
    echo ""
    echo "Exit code: $TRAINING_EXIT_CODE"
    echo ""
    echo "Common issues:"
    echo "  - Out of memory: Reduce batch_size or use Google Colab"
    echo "  - Missing dependencies: Run ./install_dependencies.sh"
    echo "  - CUDA errors: Check nvidia-smi and CUDA installation"
    echo ""
    echo "For faster training, use Google Colab (see QUICK_START.txt)"
    echo ""
    exit $TRAINING_EXIT_CODE
fi
