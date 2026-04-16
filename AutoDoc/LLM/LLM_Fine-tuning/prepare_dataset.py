"""
📊 Dataset Preparation & Validation Tool
========================================
Validates, converts, and analyzes your training dataset.

Supports:
- JSONL to CSV conversion (and vice versa)
- Dataset validation
- Statistics and quality checks
- Train/validation split

Usage:
    python prepare_dataset.py --validate training_dataset.jsonl
    python prepare_dataset.py --convert training_dataset.jsonl --output data.csv
    python prepare_dataset.py --split training_dataset.jsonl --ratio 0.9
"""

import argparse
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict
import re


def load_jsonl(file_path: str) -> List[Dict]:
    """Load JSONL file"""
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            try:
                data.append(json.loads(line.strip()))
            except json.JSONDecodeError as e:
                print(f"⚠️ Line {i}: Invalid JSON - {e}")
    return data


def save_jsonl(data: List[Dict], file_path: str):
    """Save to JSONL file"""
    with open(file_path, "w", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"✅ Saved {len(data)} examples to {file_path}")


def load_csv(file_path: str) -> List[Dict]:
    """Load CSV file"""
    df = pd.read_csv(file_path)
    return df.to_dict(orient="records")


def save_csv(data: List[Dict], file_path: str):
    """Save to CSV file"""
    df = pd.DataFrame(data)
    df.to_csv(file_path, index=False)
    print(f"✅ Saved {len(data)} examples to {file_path}")


def validate_dataset(data: List[Dict]) -> Dict:
    """
    Validate dataset and return statistics
    """
    stats = {
        "total_examples": len(data),
        "valid_examples": 0,
        "invalid_examples": 0,
        "missing_input": 0,
        "missing_output": 0,
        "empty_input": 0,
        "empty_output": 0,
        "input_lengths": [],
        "output_lengths": [],
        "issues": []
    }
    
    for i, item in enumerate(data):
        valid = True
        
        # Check for required fields
        if "input" not in item:
            stats["missing_input"] += 1
            stats["issues"].append(f"Example {i+1}: Missing 'input' field")
            valid = False
        elif not item["input"] or not item["input"].strip():
            stats["empty_input"] += 1
            stats["issues"].append(f"Example {i+1}: Empty 'input' field")
            valid = False
        else:
            stats["input_lengths"].append(len(item["input"]))
        
        if "output" not in item:
            stats["missing_output"] += 1
            stats["issues"].append(f"Example {i+1}: Missing 'output' field")
            valid = False
        elif not item["output"] or not item["output"].strip():
            stats["empty_output"] += 1
            stats["issues"].append(f"Example {i+1}: Empty 'output' field")
            valid = False
        else:
            stats["output_lengths"].append(len(item["output"]))
        
        if valid:
            stats["valid_examples"] += 1
        else:
            stats["invalid_examples"] += 1
    
    return stats


def analyze_quality(data: List[Dict]) -> Dict:
    """
    Analyze dataset quality
    """
    quality = {
        "avg_input_length": 0,
        "avg_output_length": 0,
        "min_input_length": 0,
        "max_input_length": 0,
        "min_output_length": 0,
        "max_output_length": 0,
        "has_markdown_headers": 0,
        "has_code_blocks": 0,
        "has_lists": 0,
        "diversity_score": 0,
    }
    
    if not data:
        return quality
    
    input_lengths = []
    output_lengths = []
    unique_words = set()
    
    for item in data:
        inp = item.get("input", "")
        out = item.get("output", "")
        
        input_lengths.append(len(inp))
        output_lengths.append(len(out))
        
        # Check README features
        if re.search(r'^#+\s', out, re.MULTILINE):
            quality["has_markdown_headers"] += 1
        if "```" in out:
            quality["has_code_blocks"] += 1
        if re.search(r'^[-*]\s', out, re.MULTILINE):
            quality["has_lists"] += 1
        
        # Collect words for diversity
        unique_words.update(inp.lower().split())
    
    quality["avg_input_length"] = sum(input_lengths) / len(input_lengths)
    quality["avg_output_length"] = sum(output_lengths) / len(output_lengths)
    quality["min_input_length"] = min(input_lengths)
    quality["max_input_length"] = max(input_lengths)
    quality["min_output_length"] = min(output_lengths)
    quality["max_output_length"] = max(output_lengths)
    quality["diversity_score"] = len(unique_words) / len(data)  # Unique words per example
    
    return quality


def print_stats(stats: Dict, quality: Dict):
    """Print formatted statistics"""
    print("\n" + "="*60)
    print("📊 DATASET STATISTICS")
    print("="*60)
    
    print(f"\n📁 Examples:")
    print(f"   Total: {stats['total_examples']}")
    print(f"   Valid: {stats['valid_examples']} ✅")
    print(f"   Invalid: {stats['invalid_examples']} ❌")
    
    if stats["issues"]:
        print(f"\n⚠️ Issues found ({len(stats['issues'])}):")
        for issue in stats["issues"][:10]:
            print(f"   - {issue}")
        if len(stats["issues"]) > 10:
            print(f"   ... and {len(stats['issues']) - 10} more")
    
    print(f"\n📏 Input (prompts):")
    print(f"   Average length: {quality['avg_input_length']:.0f} chars")
    print(f"   Range: {quality['min_input_length']} - {quality['max_input_length']} chars")
    
    print(f"\n📄 Output (READMEs):")
    print(f"   Average length: {quality['avg_output_length']:.0f} chars")
    print(f"   Range: {quality['min_output_length']} - {quality['max_output_length']} chars")
    
    print(f"\n✨ Quality Indicators:")
    print(f"   With markdown headers: {quality['has_markdown_headers']}/{stats['total_examples']}")
    print(f"   With code blocks: {quality['has_code_blocks']}/{stats['total_examples']}")
    print(f"   With bullet lists: {quality['has_lists']}/{stats['total_examples']}")
    print(f"   Vocabulary diversity: {quality['diversity_score']:.1f} unique words/example")
    
    # Recommendations
    print("\n" + "="*60)
    print("💡 RECOMMENDATIONS")
    print("="*60)
    
    if stats['total_examples'] < 50:
        print(f"⚠️  Only {stats['total_examples']} examples - aim for 50-200+ for good results")
    elif stats['total_examples'] < 100:
        print(f"📈 {stats['total_examples']} examples is okay, but 100+ would be better")
    else:
        print(f"✅ {stats['total_examples']} examples is a good dataset size!")
    
    if quality['avg_input_length'] < 200:
        print("⚠️  Input prompts are short - more detailed prompts improve generation")
    
    if quality['avg_output_length'] < 2000:
        print("⚠️  READMEs are short - consider including more comprehensive examples")
    
    if quality['has_code_blocks'] < stats['total_examples'] * 0.5:
        print("💡 Consider adding more examples with code blocks")
    
    print("="*60)


def convert_format(input_file: str, output_file: str):
    """Convert between JSONL and CSV"""
    input_path = Path(input_file)
    output_path = Path(output_file)
    
    # Load
    if input_path.suffix == ".jsonl":
        data = load_jsonl(input_file)
    elif input_path.suffix == ".csv":
        data = load_csv(input_file)
    else:
        raise ValueError(f"Unsupported input format: {input_path.suffix}")
    
    # Extract only input/output
    clean_data = [
        {"input": item.get("input", ""), "output": item.get("output", "")}
        for item in data
    ]
    
    # Save
    if output_path.suffix == ".jsonl":
        save_jsonl(clean_data, output_file)
    elif output_path.suffix == ".csv":
        save_csv(clean_data, output_file)
    else:
        raise ValueError(f"Unsupported output format: {output_path.suffix}")


def split_dataset(input_file: str, train_ratio: float = 0.9):
    """Split dataset into train and validation sets"""
    input_path = Path(input_file)
    
    # Load
    if input_path.suffix == ".jsonl":
        data = load_jsonl(input_file)
    else:
        data = load_csv(input_file)
    
    # Shuffle
    import random
    random.shuffle(data)
    
    # Split
    split_idx = int(len(data) * train_ratio)
    train_data = data[:split_idx]
    val_data = data[split_idx:]
    
    # Save
    train_file = input_path.stem + "_train" + input_path.suffix
    val_file = input_path.stem + "_val" + input_path.suffix
    
    if input_path.suffix == ".jsonl":
        save_jsonl(train_data, train_file)
        save_jsonl(val_data, val_file)
    else:
        save_csv(train_data, train_file)
        save_csv(val_data, val_file)
    
    print(f"\n📊 Split: {len(train_data)} train, {len(val_data)} validation")


def main():
    parser = argparse.ArgumentParser(description="Dataset preparation tool")
    parser.add_argument(
        "--validate", "-v",
        type=str,
        help="Validate dataset file"
    )
    parser.add_argument(
        "--convert", "-c",
        type=str,
        help="Convert dataset format"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        help="Output file for conversion"
    )
    parser.add_argument(
        "--split", "-s",
        type=str,
        help="Split dataset into train/val"
    )
    parser.add_argument(
        "--ratio", "-r",
        type=float,
        default=0.9,
        help="Train ratio for split (default: 0.9)"
    )
    
    args = parser.parse_args()
    
    if args.validate:
        if not Path(args.validate).exists():
            print(f"❌ File not found: {args.validate}")
            return
        
        if args.validate.endswith(".jsonl"):
            data = load_jsonl(args.validate)
        else:
            data = load_csv(args.validate)
        
        stats = validate_dataset(data)
        quality = analyze_quality(data)
        print_stats(stats, quality)
    
    elif args.convert:
        if not args.output:
            print("❌ Please specify output file with --output")
            return
        convert_format(args.convert, args.output)
    
    elif args.split:
        split_dataset(args.split, args.ratio)
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
