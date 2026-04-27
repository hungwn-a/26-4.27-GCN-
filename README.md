# CP Graph Builder (Minimal)

This project implements exactly one feature:

`external CP Python code -> directed multi-relation graph`

## Scope
- Input: Python code string or `.py` file
- Output: directed multi-relation graph in JSON
- Relations: `DataFlow`, `ControlFlow`, `ParamRole` (+ optional reverse edges)

## Quick Start
```bash
python scripts/code_to_graph.py --input examples/sample_cp_code.py --output artifacts/sample_graph.json
```

## Python API
```python
from cp_graph.interface import code_to_graph_dict

graph = code_to_graph_dict(code_text)
```

## Output JSON (shape)
```json
{
  "nodes": [{"id": 0, "type": "Assign", "label": "...", "meta": {...}}],
  "edges": [{"src": 1, "dst": 2, "relation": "DataFlow"}],
  "meta": {"node_count": 0, "edge_count": 0}
}
```
