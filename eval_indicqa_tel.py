#!/usr/bin/env python3
"""
Evaluation script for Qwen/Qwen4-4B on IndicQA Telugu (indicqa_tel) task using LightEval.

This script evaluates the model on the ai4bharat/IndicQA dataset with the Telugu subset.
"""

import argparse
import os
import subprocess
import sys


def run_evaluation_cli(
    model_name: str = "qwen/qwen3-4b-instruct-2507",
    task_name: str = "indicqa_tel",
    output_dir: str = "./eval_results",
    batch_size: int = 1,
    num_fewshot: int = 0,
    limit: int = None,
    use_chat_template: bool = True,
    max_memory_fraction: float = 0.9,
):
    """
    Run evaluation on indicqa_tel task using LightEval CLI.
    
    Args:
        model_name: HuggingFace model identifier (e.g., "qwen/qwen3-4b-instruct-2507")
        task_name: Name of the task (default: "indicqa_tel")
        output_dir: Directory to save evaluation results
        batch_size: Batch size for evaluation
        num_fewshot: Number of few-shot examples (0 for zero-shot)
        limit: Limit number of examples (None for all)
        use_chat_template: Whether to use chat template for the model
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Avoid dataset remote code prompt for IndicQA
    os.environ.setdefault("HF_DATASETS_TRUST_REMOTE_CODE", "1")

    max_memory_arg = None
    if max_memory_fraction is not None:
        try:
            import torch

            total_gib = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            target_gib = max(1, int(total_gib * max_memory_fraction))
            max_memory_arg = f"model_loading_kwargs={{max_memory:{{0:'{target_gib}GiB'}}}}"
        except Exception:
            max_memory_arg = None
    
    # Build the command (LightEval uses subcommands like "accelerate")
    tasks_arg = task_name if "|" in task_name else (f"{task_name}|{num_fewshot}" if num_fewshot > 0 else task_name)
    model_args = [
        f"model_name={model_name}",
        f"batch_size={batch_size}",
        "trust_remote_code=True",
        f"override_chat_template={'True' if use_chat_template else 'False'}",
    ]
    if max_memory_arg:
        model_args.append(max_memory_arg)

    cmd = [
        sys.executable,
        "-m",
        "lighteval",
        "accelerate",
        ",".join(model_args),
        tasks_arg,
        "--output-dir",
        output_dir,
        "--load-tasks-multilingual",
    ]
    
    if limit is not None:
        cmd.extend(["--max-samples", str(limit)])
    
    print("Starting evaluation...")
    print(f"Model: {model_name}")
    print(f"Task: {task_name}")
    print(f"Batch size: {batch_size}")
    print(f"Few-shot: {num_fewshot}")
    print(f"Output directory: {output_dir}")
    print(f"Command: {' '.join(cmd)}")
    print("-" * 50)
    
    # Run evaluation
    try:
        result = subprocess.run(cmd, check=True, env=os.environ.copy())
        print("\n" + "=" * 50)
        print("Evaluation completed successfully!")
        print(f"Results saved to: {output_dir}")
        print("=" * 50)
        return result
    except subprocess.CalledProcessError as e:
        print(f"\nError during evaluation: {e}")
        raise
    except FileNotFoundError:
        print("\nError: LightEval CLI not found. Trying Python API...")
        return run_evaluation_api(
            model_name, task_name, output_dir, batch_size, num_fewshot, limit, use_chat_template
        )


def run_evaluation_api(
    model_name: str = "qwen/qwen3-4b-instruct-2507",
    task_name: str = "indicqa_tel",
    output_dir: str = "./eval_results",
    batch_size: int = 1,
    num_fewshot: int = 0,
    limit: int = None,
    use_chat_template: bool = True,
    max_memory_fraction: float = 0.9,
):
    """
    Run evaluation on indicqa_tel task using LightEval Python API.
    
    Args:
        model_name: HuggingFace model identifier (e.g., "qwen/qwen3-4b-instruct-2507")
        task_name: Name of the task (default: "indicqa_tel")
        output_dir: Directory to save evaluation results
        batch_size: Batch size for evaluation
        num_fewshot: Number of few-shot examples (0 for zero-shot)
        limit: Limit number of examples (None for all)
        use_chat_template: Whether to use chat template for the model
    """
    try:
        from lighteval.main_accelerate import accelerate as lighteval_accelerate
    except ImportError as e:
        print(f"Error importing LightEval: {e}")
        print("Please install LightEval: pip install lighteval")
        raise
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Avoid dataset remote code prompt for IndicQA
    os.environ.setdefault("HF_DATASETS_TRUST_REMOTE_CODE", "1")

    max_memory_arg = None
    if max_memory_fraction is not None:
        try:
            import torch

            total_gib = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            target_gib = max(1, int(total_gib * max_memory_fraction))
            max_memory_arg = f"model_loading_kwargs={{max_memory:{{0:'{target_gib}GiB'}}}}"
        except Exception:
            max_memory_arg = None
    
    tasks_arg = task_name if "|" in task_name else (f"{task_name}|{num_fewshot}" if num_fewshot > 0 else task_name)
    model_args = [
        f"model_name={model_name}",
        f"batch_size={batch_size}",
        "trust_remote_code=True",
        f"override_chat_template={'True' if use_chat_template else 'False'}",
    ]
    if max_memory_arg:
        model_args.append(max_memory_arg)
    
    print("Starting evaluation...")
    print(f"Model: {model_name}")
    print(f"Task: {task_name}")
    print(f"Batch size: {batch_size}")
    print(f"Few-shot: {num_fewshot}")
    print(f"Output directory: {output_dir}")
    print("-" * 50)
    
    # Run evaluation
    try:
        results = lighteval_accelerate(
            model_args=",".join(model_args),
            tasks=tasks_arg,
            output_dir=output_dir,
            max_samples=limit,
            load_tasks_multilingual=True,
        )
        print("\n" + "=" * 50)
        print("Evaluation completed successfully!")
        print(f"Results saved to: {output_dir}")
        print("=" * 50)
        return results
    except Exception as e:
        print(f"\nError during evaluation: {e}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate Qwen model on IndicQA Telugu task using LightEval"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="qwen/qwen3-4b-instruct-2507",
        help="HuggingFace model identifier (default: qwen/qwen3-4b-instruct-2507)",
    )
    parser.add_argument(
        "--task",
        type=str,
        default="indicqa_tel",
        help="Task name (default: indicqa_tel)",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="./eval_results",
        help="Output directory for results (default: ./eval_results)",
    )
    parser.add_argument(
        "--batch_size",
        type=int,
        default=1,
        help="Batch size for evaluation (default: 1)",
    )
    parser.add_argument(
        "--num_fewshot",
        type=int,
        default=0,
        help="Number of few-shot examples (default: 0 for zero-shot)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Limit number of examples (default: None for all)",
    )
    parser.add_argument(
        "--no_chat_template",
        action="store_true",
        help="Disable chat template (use raw model)",
    )
    parser.add_argument(
        "--max_memory_fraction",
        type=float,
        default=0.9,
        help="Fraction of GPU memory to allow for model loading (default: 0.9). Set to 0 to disable.",
    )
    
    args = parser.parse_args()
    
    run_evaluation_cli(
        model_name=args.model,
        task_name=args.task,
        output_dir=args.output_dir,
        batch_size=args.batch_size,
        num_fewshot=args.num_fewshot,
        limit=args.limit,
        use_chat_template=not args.no_chat_template,
        max_memory_fraction=args.max_memory_fraction if args.max_memory_fraction > 0 else None,
    )


if __name__ == "__main__":
    main()
