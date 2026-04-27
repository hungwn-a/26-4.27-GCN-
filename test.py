
import sys
import json
import argparse
from pathlib import Path

# Add src to path to be able to import cp_graph
sys.path.append(str(Path(__file__).parent / "src"))

from cp_graph.interface import file_to_graph_dict, save_graph_json

def main():
    parser = argparse.ArgumentParser(
        description="Convert a Python CP model file to a graph JSON."
    )
    parser.add_argument(
        "input_file",
        help="Path to the input Python model file."
    )
    parser.add_argument(
        "--output_dir",
        default="e:\\cp-graph\\artifacts",
        help="Directory to save the output JSON file (default: e:\\cp-graph\\artifacts)."
    )
    args = parser.parse_args()

    input_path = Path(args.input_file)
    output_dir = Path(args.output_dir)

    # Check if input exists
    if not input_path.is_file():
        print(f"Error: Input file not found at {input_path}")
        sys.exit(1)

    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Construct output path
    output_filename = input_path.stem + ".json"
    output_path = output_dir / output_filename

    print(f"Processing '{input_path}'...")
    graph_dict = file_to_graph_dict(str(input_path))
    save_graph_json(graph_dict, str(output_path))
    print(f"Success! Graph saved to '{output_path}'")

if __name__ == "__main__":
    main()
