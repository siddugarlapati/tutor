# 🚀 START HERE - JEPA Chemistry Tutor

## You Are Here: Ready to Train on Google Colab

Everything is prepared. You just need to run the training on Google Colab (free GPU).

---

## ⚡ Quick Start (5 Minutes to Begin Training)

### 1. Open Google Colab
- Go to: **https://colab.research.google.com/**
- Sign in with Google account

### 2. Upload Notebook
- **File → Upload notebook**
- Select: `JEPA_Chemistry_Tutor_Training.ipynb` (from this folder)

### 3. Enable GPU ⚠️ CRITICAL
- **Runtime → Change runtime type**
- **Hardware accelerator → GPU**
- Click **Save**

### 4. Run Training
- **Runtime → Run all**
- Upload 3 files when prompted:
  - `finetune.py`
  - `datasets/chemistry_ch1_train_final.jsonl`
  - `datasets/chemistry_ch1_test_final.jsonl`
- Wait 30-60 minutes
- Download trained model

**That's it!** The notebook handles everything else.

---

## 📊 Why Google Colab?

| Your i5 CPU | Google Colab GPU |
|-------------|------------------|
| 10-20 hours | 30-60 minutes |
| Ties up computer | Runs in cloud |
| No progress tracking | Live progress |

**Colab is 20x faster and free!**

---

## 📁 Files You Need

Verify these exist before starting:

```bash
cd ~/llm/llm-jepa

# Check files
ls -lh finetune.py                                    # ~35 KB
ls -lh datasets/chemistry_ch1_train_final.jsonl       # ~1.2 MB
ls -lh datasets/chemistry_ch1_test_final.jsonl        # ~310 KB
ls -lh JEPA_Chemistry_Tutor_Training.ipynb            # ~15 KB
```

All should exist. If missing, run:
```bash
python3 generate_quality_responses.py
```

---

## 🎯 What This System Does

### Normal LLM
```
Student: "What is matter?"
LLM: "Matter is anything that has mass and occupies space. 
      It exists in three states: solid, liquid, and gas..."
```
*Just dumps information.*

### JEPA Tutor (Your System)
```
Student: "What is matter?"
Tutor: "Before I explain, can you tell me what you think about 
        the things around you - like water, air, or this book?"

[Student responds]

Tutor: [Adapts explanation based on student's understanding]
      [Remembers confusion points]
      [Teaches step-by-step]
      [Uses analogies if needed]
```
*Adaptive, personalized, Socratic teaching.*

---

## 🏗️ System Architecture

```
Student Question
    ↓
Student State Tracker (memory of past learning)
    ↓
JEPA Action Predictor (predicts best teaching action)
    ↓
Action → Prompt Template
    ↓
LLM (generates actual response)
    ↓
Update Student State
```

**Key Insight**: JEPA predicts *what to do*, LLM generates *what to say*.

---

## ✅ What You've Already Built

### Phase 1: Architecture (Complete)
- ✅ Student state tracking
- ✅ Action predictor (6 teaching actions)
- ✅ Tutor engine
- ✅ Demo working

### Phase 2A: Training Data (Complete)
- ✅ 10 concepts from textbook
- ✅ 60 teaching actions
- ✅ 520 state transitions
- ✅ 50 prompt templates

### Phase 2B: Response Generation (Complete)
- ✅ 416 training examples
- ✅ 104 test examples
- ✅ All grounded in textbook

### Phase 2C: Training (You Are Here)
- 🔄 Train JEPA model on Colab
- ⏱️ 30-60 minutes with GPU

### Phase 2D: Action Classifier (Next)
- 📋 Train classifier (30 min on your CPU)
- 📋 Uses 520 state transitions

### Phase 2E: Integration (Final)
- 📋 Load trained model
- 📋 Test complete system
- 📋 Deploy!

---

## 🔧 After Training: What to Do

### 1. Extract Model (5 minutes)
```bash
cd ~/llm/llm-jepa
mkdir -p models
unzip ~/Downloads/chemistry-tutor-ch1.zip -d models/
```

### 2. Train Action Classifier (30 minutes, no GPU needed)
```bash
python3 << 'EOF'
from action_predictor import TeachingActionPredictor
import json
import torch

predictor = TeachingActionPredictor(
    model_path="./models/chemistry-tutor-ch1",
    use_ml=True
)

with open('training_data/output3_state_transitions.json') as f:
    transitions = json.load(f)

training_data = [(
    f"Student: {t['state_t']['level']} on {t['state_t']['concept']}",
    t['action']
) for t in transitions]

predictor.train_classifier(training_data, epochs=10)

torch.save(
    predictor.action_classifier.state_dict(),
    "./models/chemistry_action_classifier.pth"
)
print("✅ Action classifier trained!")
EOF
```

### 3. Test Complete System (5 minutes)
```bash
python3 demo_auto.py
```

---

## 📚 Detailed Guides (If You Need Help)

- **`USE_GOOGLE_COLAB.md`** - Quick reference
- **`GOOGLE_COLAB_GUIDE.md`** - Step-by-step with screenshots
- **`COMPLETE_SUMMARY.md`** - Full project documentation

---

## 🐛 Troubleshooting

### "No GPU detected"
1. Runtime → Change runtime type
2. Hardware accelerator → **GPU** (not None or TPU)
3. Save
4. Runtime → Restart runtime

### "CUDA out of memory"
In notebook cell 4, change:
```python
BATCH_SIZE = 2  # Instead of 4
GRAD_ACCUM = 8  # Instead of 4
```

### "Upload failed"
- Check file exists locally
- Check internet connection
- Try uploading again

### "Training too slow"
Run in a cell: `!nvidia-smi`
- Should show GPU usage ~80-100%
- If showing CPU, GPU not enabled

---

## 🎓 What You're Training

**Model**: Llama-3.2-1B-Instruct  
**Method**: JEPA (Joint-Embedding Predictive Architecture)  
**Data**: 416 examples from NCERT Chemistry Class 11  
**Loss**: JEPA loss (action prediction) + LLM loss (text generation)  
**Technique**: LoRA fine-tuning (efficient, fast)  

**Result**: A tutor that understands student state and adapts teaching style.

---

## 🚀 Ready? Let's Go!

1. Open: https://colab.research.google.com/
2. Upload: `JEPA_Chemistry_Tutor_Training.ipynb`
3. Enable GPU
4. Run all cells
5. Come back in 30-60 minutes

**The notebook will guide you through everything!**

---

**Status**: ✅ Ready to train  
**Time needed**: 30-60 minutes (Colab) or 10-20 hours (your CPU)  
**Recommendation**: Use Colab!

**Next**: Open Colab and upload the notebook 👆
