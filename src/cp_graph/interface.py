import json
from pathlib import Path
from typing import Dict

from .builder import CodeToGraphBuilder


def code_to_graph_dict(code_text: str, add_reverse_edges: bool = True) -> Dict:
    graph = CodeToGraphBuilder(add_reverse_edges=add_reverse_edges).build_from_code(code_text)
    return graph.to_dict()


def file_to_graph_dict(path: str, add_reverse_edges: bool = True) -> Dict:
    # Use utf-8-sig to tolerate BOM in externally provided code files.
    code_text = Path(path).read_text(encoding="utf-8-sig")
    return code_to_graph_dict(code_text=code_text, add_reverse_edges=add_reverse_edges)


def save_graph_json(graph_dict: Dict, output_path: str):
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(graph_dict, ensure_ascii=False, indent=2), encoding="utf-8")
