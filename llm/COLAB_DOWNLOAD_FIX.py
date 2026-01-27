# ═══════════════════════════════════════════════════════════════════════
# PASTE THIS INTO A NEW COLAB CELL TO DOWNLOAD YOUR MODEL
# ═══════════════════════════════════════════════════════════════════════

import os
from google.colab import files

print("="*70)
print("  FINDING AND DOWNLOADING YOUR MODEL")
print("="*70)

# Step 1: Find the model directory
print("\n1. Looking for model directory...")
all_dirs = [d for d in os.listdir('.') if os.path.isdir(d)]
print(f"   All directories: {all_dirs}")

# Look for model directory (could be named differently)
model_dir = None
for d in all_dirs:
    if 'chemistry' in d.lower() or 'checkpoint' in d.lower() or 'tutor' in d.lower():
        model_dir = d
        break

if not model_dir:
    # Try the expected name
    if os.path.exists('./chemistry-tutor-ch1'):
        model_dir = './chemistry-tutor-ch1'
    elif os.path.exists('chemistry-tutor-ch1'):
        model_dir = 'chemistry-tutor-ch1'

if model_dir:
    print(f"   ✅ Found: {model_dir}")
    
    # Step 2: Check what's inside
    print(f"\n2. Checking contents of {model_dir}...")
    files_inside = os.listdir(model_dir)
    print(f"   Files: {len(files_inside)} files found")
    
    # Step 3: Zip it
    print(f"\n3. Creating zip file...")
    zip_command = f'zip -r chemistry-tutor-ch1.zip "{model_dir}"'
    os.system(zip_command)
    
    # Step 4: Verify zip was created
    if os.path.exists('chemistry-tutor-ch1.zip'):
        size_mb = os.path.getsize('chemistry-tutor-ch1.zip') / (1024 * 1024)
        print(f"   ✅ Zip created: {size_mb:.1f} MB")
        
        # Step 5: Download
        print(f"\n4. Downloading...")
        files.download('chemistry-tutor-ch1.zip')
        
        print("\n" + "="*70)
        print("  ✅ SUCCESS! MODEL DOWNLOADED")
        print("="*70)
        print("\nNext steps on your computer:")
        print("  cd ~/llm/llm-jepa")
        print("  mkdir -p models")
        print("  unzip ~/Downloads/chemistry-tutor-ch1.zip -d models/")
        print("="*70)
    else:
        print("   ❌ Failed to create zip file")
        print("\n   Trying alternative method...")
        
        # Alternative: tar instead of zip
        os.system(f'tar -czf chemistry-tutor-ch1.tar.gz "{model_dir}"')
        if os.path.exists('chemistry-tutor-ch1.tar.gz'):
            print("   ✅ Created tar.gz instead")
            files.download('chemistry-tutor-ch1.tar.gz')
            print("\n   Extract with: tar -xzf chemistry-tutor-ch1.tar.gz")
        else:
            print("   ❌ Both zip and tar failed")
            print("\n   Manual download needed - see COLAB_TROUBLESHOOTING.md")
else:
    print("   ❌ No model directory found!")
    print("\n   Possible reasons:")
    print("   - Training hasn't completed yet")
    print("   - Training failed (check output above)")
    print("   - Model saved with different name")
    print("\n   All directories found:")
    for d in all_dirs:
        print(f"     - {d}")
