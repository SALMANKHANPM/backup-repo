# Git Patches for LightEval Compatibility Fixes

This directory contains git patches for compatibility fixes applied to LightEval, vLLM, and SGLang packages.

## Patch Files

1. **lighteval-imports-vllm-version-fix.patch**
   - Fixes vLLM version compatibility check
   - File: `lighteval/utils/imports.py`

2. **lighteval-main-vllm-multilingual-option.patch**
   - Adds `--load-tasks-multilingual` option to vllm backend
   - File: `lighteval/main_vllm.py`

3. **vllm-tokenizer-gemma-compat.patch**
   - Fixes GemmaTokenizer compatibility issue
   - File: `vllm/transformers_utils/tokenizer.py`

4. **sglang-awq-fused-marlin-moe-optional.patch**
   - Makes fused_marlin_moe import optional
   - File: `sglang/srt/layers/quantization/awq.py`

## How to Apply Patches

### For LightEval

If you have the LightEval source repository cloned:

```bash
cd /path/to/lighteval
git apply /path/to/patches/lighteval-imports-vllm-version-fix.patch
git apply /path/to/patches/lighteval-main-vllm-multilingual-option.patch
```

Or apply all LightEval patches at once:

```bash
cd /path/to/lighteval
git apply /path/to/patches/lighteval-*.patch
```

### For vLLM

```bash
cd /path/to/vllm
git apply /path/to/patches/vllm-tokenizer-gemma-compat.patch
```

### For SGLang

```bash
cd /path/to/sglang
git apply /path/to/patches/sglang-awq-fused-marlin-moe-optional.patch
```

## Alternative: Using `patch` Command

If you don't have git or want to apply patches manually:

```bash
# For LightEval
cd /path/to/lighteval
patch -p1 < /path/to/patches/lighteval-imports-vllm-version-fix.patch
patch -p1 < /path/to/patches/lighteval-main-vllm-multilingual-option.patch

# For vLLM
cd /path/to/vllm
patch -p1 < /path/to/patches/vllm-tokenizer-gemma-compat.patch

# For SGLang
cd /path/to/sglang
patch -p1 < /path/to/patches/sglang-awq-fused-marlin-moe-optional.patch
```

## Applying to Installed Packages

If you want to apply these patches to packages installed in a virtual environment:

```bash
# Activate your virtual environment
source /path/to/venv/bin/activate

# Apply patches directly to installed packages
cd /path/to/venv/lib/python3.12/site-packages/lighteval
patch -p1 < /path/to/patches/lighteval-imports-vllm-version-fix.patch
patch -p1 < /path/to/patches/lighteval-main-vllm-multilingual-option.patch

cd /path/to/venv/lib/python3.12/site-packages/vllm
patch -p1 < /path/to/patches/vllm-tokenizer-gemma-compat.patch

cd /path/to/venv/lib/python3.12/site-packages/sglang
patch -p1 < /path/to/patches/sglang-awq-fused-marlin-moe-optional.patch
```

## Verifying Patches

After applying, verify the changes:

```bash
# Check if patches apply cleanly (dry-run)
git apply --check /path/to/patches/lighteval-*.patch

# Or with patch command
patch -p1 --dry-run < /path/to/patches/lighteval-imports-vllm-version-fix.patch
```

## Notes

- These patches are based on the installed package versions in the virtual environment
- Line numbers in patches may differ slightly if applied to different versions
- Always test after applying patches
- Consider creating a backup before applying patches to installed packages
- For production use, consider submitting these patches upstream to the respective projects

## Creating Your Own Patches

If you modify the source code and want to create patches:

```bash
# For git repositories
git diff > my-changes.patch

# For non-git directories
diff -u original_file.py modified_file.py > my-changes.patch
```
