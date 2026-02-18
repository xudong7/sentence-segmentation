import json
import sys
from pathlib import Path
from src.segmenter import segment_text


def process_samples(input_path: str, output_path: str):
    with open(input_path, "r") as f:
        samples = json.load(f)

    results = []
    for sample in samples:
        sentences = segment_text(sample["text"])
        results.append(
            {"id": sample["id"], "original": sample["text"], "segmented": sentences}
        )

    with open(output_path, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"Processed {len(results)} samples")
    print(f"Output written to {output_path}")


def main():
    data_dir = Path(__file__).parent / "data"
    input_path = data_dir / "samples.json"
    output_path = data_dir / "results.json"

    if len(sys.argv) > 1:
        if sys.argv[1] == "--cli":
            text = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else None
            if text is None:
                print("Usage: python main.py --cli <text>")
                return

            sentences = segment_text(text)
            for i, sent in enumerate(sentences, 1):
                print(f"{i}. {sent}")
        else:
            print(f"Processing {input_path}")
            process_samples(str(input_path), str(output_path))
    else:
        print(f"Processing {input_path}")
        process_samples(str(input_path), str(output_path))


if __name__ == "__main__":
    main()
