import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cp_graph.interface import file_to_graph_dict, save_graph_json


def parse_args():
    parser = argparse.ArgumentParser(description="Convert CP Python code to directed multi-relation graph")
    parser.add_argument("--input", required=True, help="Input Python code file path")
    parser.add_argument("--output", required=True, help="Output graph JSON path")
    parser.add_argument("--no-reverse", action="store_true", help="Disable reverse relation edges")
    return parser.parse_args()


def main():
    args = parse_args()
    graph = file_to_graph_dict(path=args.input, add_reverse_edges=not args.no_reverse)
    save_graph_json(graph, args.output)
    print(json.dumps({"output": args.output, "meta": graph["meta"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
