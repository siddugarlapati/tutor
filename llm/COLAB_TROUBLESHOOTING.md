# Colab Troubleshooting Guide

## Issue: "zip error: Nothing to do!" or "Cannot find file"

This happens when the model directory has a different name than expected.

### Solution: Find and Download the Model Manually

Run this in a Colab cell:

```python
import os
from google.colab import files

# Find all directories
print("Looking for model directories...")
dirs = [d for d in os.listdir('.') if os.path.isdir(d)]
print("\nDirectories found:")
for d in dirs:
    print(f"  - {d}")

# Look for the model directory
model_candidates = [d for d in dirs if 'chemistry' in d.lower() or 'checkpoint' in d.lower() or 'llama' in d.lower() or 'gemma' in d.lower()]

if model_candidates:
    print(f"\n✅ Found model directory: {model_candidates[-1]}")
    model_dir = model_candidates[-1]
    
    # Zip it
    print(f"\nZipping {model_dir}...")
    !zip -r model.zip {model_dir}
    
    # Check size
    if os.path.exists('model.zip'):
        size_mb = os.path.getsize('model.zip') / 1024**2
        print(f"✅ Zip created: {size_mb:.1f} MB")
        
        # Download
        files.download('model.zip')
        print("\n✅ Downloaded! Rename to chemistry-tutor-ch1.zip on your computer")
    else:
        print("❌ Failed to create zip")
else:
    print("\n❌ No model directory found!")
    print("\nCheck if training completed successfully.")
    print("Look for 'Training completed!' or '✅' in the training output above.")
```

### Alternative: Download Individual Files

If zip fails, download the model files directly:

```python
import os
from google.colab import files

# Find model directory
model_dir = "./chemistry-tutor-ch1"  # Or whatever directory you found above

if os.path.exists(model_dir):
    print(f"Downloading files from {model_dir}...")
    
    # Download key files
    important_files = [
        'pytorch_model.bin',
        'config.json',
        'tokenizer_config.json',
        'tokenizer.json',
        'special_tokens_map.json',
        'generation_config.json'
    ]
    
    for filename in important_files:
        filepath = os.path.join(model_dir, filename)
        if os.path.exists(filepath):
            print(f"Downloading {filename}...")
            files.download(filepath)
        else:
            print(f"⚠️  {filename} not found")
    
    print("\n✅ Key files downloaded!")
    print("\nCreate this directory on your computer:")
    print("  mkdir -p ~/llm/llm-jepa/models/chemistry-tutor-ch1/")
    print("\nMove all downloaded files there.")
else:
    print(f"❌ Directory not found: {model_dir}")
```

## Issue: Training Failed or Stopped

### Check GPU

```python
!nvidia-smi
```

Should show:
- GPU name (T4, V100, etc.)
- GPU usage ~80-100% during training
- Memory usage

If showing 0% usage or no GPU, enable GPU:
1. Runtime → Change runtime type
2. Hardware accelerator → GPU
3. Save
4. Runtime → Restart runtime

### Check Training Output

Look for these in the training cell output:

✅ **Success indicators:**
- "Training completed!"
- "Saving final model..."
- "✅ Training completed!"
- No error messages

❌ **Error indicators:**
- "CUDA out of memory"
- "RuntimeError"
- "Killed" (out of memory)
- Training stops suddenly

### Fix: CUDA Out of Memory

In Cell 4 (Configuration), change:

```python
BATCH_SIZE = 2  # Reduced from 4
GRAD_ACCUM = 8  # Increased from 4
```

Then:
1. Runtime → Restart runtime
2. Run all cells again

### Fix: Training Too Slow

Check GPU usage:
```python
!nvidia-smi
```

If GPU usage is low (<50%):
- Check GPU is enabled
- Check no other notebooks are running
- Try restarting runtime

## Issue: Model Quality is Poor

### After Training, Test the Model

Run Cell 6 (Test the Model) to verify quality.

If responses are poor:

1. **Train longer**: Increase epochs
   ```python
   NUM_EPOCHS = 6  # Instead of 4
   ```

2. **Adjust learning rate**:
   ```python
   LEARNING_RATE = 1e-5  # Lower (more stable)
   # or
   LEARNING_RATE = 5e-5  # Higher (faster learning)
   ```

3. **Check training data**: Verify files uploaded correctly
   ```python
   !wc -l datasets/*.jsonl
   ```
   Should show:
   - chemistry_ch1_train_final.jsonl: 416 lines
   - chemistry_ch1_test_final.jsonl: 104 lines

## Issue: Cannot Access Gemma Model

If you get "Cannot access gated repo" for Gemma:

### Solution 1: Use Different Gemma Version

```python
MODEL_NAME = "google/gemma-2b-it"  # Older version, no gating
```

### Solution 2: Use Phi-3

```python
MODEL_NAME = "microsoft/Phi-3-mini-4k-instruct"  # 3.8B, no gating
```

### Solution 3: Use Qwen

```python
MODEL_NAME = "Qwen/Qwen2-1.5B-Instruct"  # 1.5B, no gating
```

## Issue: Upload Failed

If file upload fails:

1. **Check file exists locally**:
   ```bash
   ls -lh ~/llm/llm-jepa/finetune.py
   ls -lh ~/llm/llm-jepa/datasets/*.jsonl
   ```

2. **Check file size**: Should be:
   - finetune.py: ~47 KB
   - train_final.jsonl: ~210 KB
   - test_final.jsonl: ~51 KB

3. **Try uploading again**: Click the upload button again

4. **Check internet connection**: Stable connection needed

## Issue: Notebook Disconnected

If Colab disconnects during training:

### Prevention:
1. Keep browser tab active (don't close)
2. Disable sleep mode on computer
3. Use stable internet connection

### Recovery:
If disconnected mid-training:
1. Reconnect to runtime
2. Check if model directory exists:
   ```python
   !ls -la
   ```
3. If checkpoint exists, you can resume (advanced)
4. Otherwise, restart training from beginning

## Getting Help

If none of these solutions work:

1. **Check training output**: Look for specific error messages
2. **Check GPU**: Run `!nvidia-smi`
3. **Check files**: Run `!ls -lh datasets/`
4. **Restart runtime**: Runtime → Restart runtime, try again

## Quick Reference

| Problem | Solution |
|---------|----------|
| No GPU | Runtime → Change runtime type → GPU |
| Out of memory | Reduce BATCH_SIZE to 2 |
| Zip failed | Use manual download script above |
| Training failed | Check error message, restart runtime |
| Upload failed | Check file exists, try again |
| Poor quality | Increase epochs, adjust learning rate |

---

**Most Common Fix**: Runtime → Restart runtime → Run all cells again
