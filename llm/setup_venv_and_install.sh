#!/bin/bash

# Setup virtual environment and install dependencies
# This solves the "externally-managed-environment" error

echo "======================================================================"
echo "  SETTING UP VIRTUAL ENVIRONMENT & INSTALLING DEPENDENCIES"
echo "======================================================================"

# Step 1: Create virtual environment
echo ""
echo "Step 1: Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    echo "Installing python3-venv..."
    sudo apt install python3-venv python3-full -y
    python3 -m venv venv
fi

echo "✅ Virtual environment created"

# Step 2: Activate virtual environment
echo ""
echo "Step 2: Activating virtual environment..."
source venv/bin/activate

echo "✅ Virtual environment activated"
echo "   Python: $(which python3)"
echo "   Pip: $(which pip3)"

# Step 3: Upgrade pip
echo ""
echo "Step 3: Upgrading pip..."
pip3 install --upgrade pip

# Step 4: Check CUDA version
echo ""
echo "Step 4: Checking CUDA version..."
if command -v nvidia-smi &> /dev/null; then
    CUDA_VERSION=$(nvidia-smi | grep "CUDA Version" | awk '{print $9}')
    echo "   CUDA Version: $CUDA_VERSION"
    
    # Determine PyTorch index URL based on CUDA version
    if [[ "$CUDA_VERSION" == 12.* ]]; then
        TORCH_INDEX="https://download.pytorch.org/whl/cu126"
        echo "   Using PyTorch for CUDA 12.6"
    elif [[ "$CUDA_VERSION" == 11.* ]]; then
        TORCH_INDEX="https://download.pytorch.org/whl/cu118"
        echo "   Using PyTorch for CUDA 11.8"
    else
        TORCH_INDEX="https://download.pytorch.org/whl/cu126"
        echo "   Using PyTorch for CUDA 12.6 (default)"
    fi
else
    echo "   ⚠️  CUDA not detected, installing CPU version"
    TORCH_INDEX="https://download.pytorch.org/whl/cpu"
fi

# Step 5: Install PyTorch
echo ""
echo "Step 5: Installing PyTorch..."
pip3 install torch torchvision --index-url $TORCH_INDEX

# Step 6: Install other dependencies
echo ""
echo "Step 6: Installing other dependencies..."
pip3 install transformers datasets accelerate tqdm peft protobuf sentencepiece

# Step 7: Verify installation
echo ""
echo "======================================================================"
echo "  VERIFYING INSTALLATION"
echo "======================================================================"

python3 << 'EOF'
import sys

try:
    import torch
    print(f"✅ PyTorch {torch.__version__}")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   CUDA version: {torch.version.cuda}")
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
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
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "======================================================================"
    echo "  INSTALLATION COMPLETE!"
    echo "======================================================================"
    echo ""
    echo "Virtual environment created at: ./venv"
    echo ""
    echo "IMPORTANT: Always activate the virtual environment before training:"
    echo "  source venv/bin/activate"
    echo ""
    echo "Then run training:"
    echo "  ./train_chemistry_tutor.sh"
    echo ""
    echo "To deactivate when done:"
    echo "  deactivate"
    echo ""
else
    echo ""
    echo "❌ Installation verification failed"
    exit 1
fi
