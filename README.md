# Language Identification (LID) Project

This project contains tools for language identification and evaluation of language models on Indic tasks.

## Evaluation with LightEval

### IndicQA Telugu Evaluation

The project includes a script to evaluate models (e.g., `qwen/qwen3-4b-instruct-2507`) on the IndicQA Telugu benchmark using LightEval.

#### Setup

1. Install dependencies:
```bash
pip install -e .
# or
uv sync
```

2. Ensure LightEval is installed (it should be included in dependencies):
```bash
pip install lighteval
```
3. Install multilingual task dependency:
```bash
pip install langcodes
```
4. Ensure `datasets` supports dataset scripts (IndicQA uses a script):
```bash
pip install "datasets<4"
```

#### Usage

Run the evaluation script:

```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task indicqa_tel
```

Or for a different model variant:

```bash
python eval_indicqa_tel.py --model Qwen/Qwen1.5-4B-Chat --task indicqa_tel --output_dir ./results
```

If you want to run a suite-qualified task (e.g., leaderboard TruthfulQA MC):

```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task "leaderboard|truthfulqa:mc|0|0"
```

If you want to use the `vllm` backend, it doesn't accept `--load-tasks-multilingual`. Use a custom task file:

```bash
python -m lighteval vllm \
  "model_name=qwen/qwen3-4b-instruct-2507,batch_size=1,trust_remote_code=True,override_chat_template=True" \
  "indicqa_tel|0" \
  --custom-tasks /home/safertek/Projects/lid/custom_tasks_indicqa.py \
  --output-dir ./evals/
```

#### Command-line Options

- `--model`: HuggingFace model identifier (default: `qwen/qwen3-4b-instruct-2507`)
- `--task`: Task name or full suite-qualified task (default: `indicqa_tel`)
- `--output_dir`: Output directory for results (default: `./eval_results`)
- `--batch_size`: Batch size for evaluation (default: `1`)
- `--num_fewshot`: Number of few-shot examples (default: `0` for zero-shot)
- `--limit`: Limit number of examples (default: `None` for all)
- `--no_chat_template`: Disable chat template (use raw model)
- `--max_memory_fraction`: Fraction of GPU memory to allow for model loading (default: `0.9`)

#### Examples

**Zero-shot evaluation:**
```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task indicqa_tel
```

**Few-shot evaluation (5-shot):**
```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task indicqa_tel --num_fewshot 5
```

**Limited evaluation (first 100 examples):**
```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task indicqa_tel --limit 100
```

**Limit GPU memory to 90% (default) or change it:**
```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task indicqa_tel --max_memory_fraction 0.9
```

**Custom output directory:**
```bash
python eval_indicqa_tel.py --model qwen/qwen3-4b-instruct-2507 --task indicqa_tel --output_dir ./my_results
```

### Dataset Information

- **Dataset**: `ai4bharat/IndicQA`
- **Subset**: Telugu (`te`)
- **Task Type**: Extractive Question Answering / Reading Comprehension
- **Metrics**: Exact Match (EM) and F1-Score

### Notes

- The script automatically falls back to Python API if CLI is not available
- Results are saved in JSON format in the specified output directory
- The evaluation uses the model's chat template by default (disable with `--no_chat_template`)
