#!/bin/bash

# Installation script for JEPA Chemistry Tutor dependencies
# Run this before training

echo "======================================================================"
echo "  INSTALLING DEPENDENCIES FOR JEPA CHEMISTRY TUTOR"
echo "======================================================================"

# Check Python version
echo ""
echo "Checking Python version..."
python3 --version

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 not found. Please install pip first."
    exit 1
fi

echo ""
echo "Installing PyTorch and dependencies..."
echo ""

# Install PyTorch (adjust for your CUDA version)
# For CUDA 12.6 (check your nvidia-smi output)
pip3 install torch torchvision --index-url https://download.pytorch.org/whl/cu126

# Install other required packages
pip3 install transformers datasets accelerate tqdm peft protobuf sentencepiece

echo ""
echo "======================================================================"
echo "  VERIFYING INSTALLATION"
echo "======================================================================"

# Verify installation
python3 << 'EOF'
import sys

try:
    import torch
    print(f"✅ PyTorch {torch.__version__}")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   CUDA version: {torch.version.cuda}")
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
except ImportError as e:
    print(f"❌ PyTorch: {e}")
    sys.exit(1)

try:
    import transformers
    print(f"✅ Transformers {transformers.__version__}")
except ImportError as e:
    print(f"❌ Transformers: {e}")
    sys.exit(1)

try:
    import peft
    print(f"✅ PEFT {peft.__version__}")
except ImportError as e:
    print(f"❌ PEFT: {e}")
    sys.exit(1)

try:
    import datasets
    print(f"✅ Datasets {datasets.__version__}")
except ImportError as e:
    print(f"❌ Datasets: {e}")
    sys.exit(1)

print("")
print("✅ All dependencies installed successfully!")
print("")
print("Ready to train! Run:")
print("  ./train_chemistry_tutor.sh")
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "======================================================================"
    echo "  INSTALLATION COMPLETE!"
    echo "======================================================================"
    echo ""
    echo "Next step: Start training"
    echo "  ./train_chemistry_tutor.sh"
    echo ""
else
    echo ""
    echo "❌ Installation verification failed"
    echo "Please check error messages above"
    exit 1
fi
