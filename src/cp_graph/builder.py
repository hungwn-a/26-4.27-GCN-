import ast
import re
from typing import Dict, List, Optional, Tuple

from .models import GraphEdge, GraphNode, MultiRelGraph

REL_DATA = "DataFlow"
REL_CTRL = "ControlFlow"
REL_PARAM = "ParamRole"


class CodeToGraphBuilder:
    NODE_TYPE_VOCAB = [
        "Role",
        "Stmt",
        "Assign",
        "NameStore",
        "NameLoad",
        "Constant",
        "BinOp",
        "Compare",
        "Call",
    ]
    NODE_TYPE_TO_IDX = {t: i for i, t in enumerate(NODE_TYPE_VOCAB)}

    # For label feature generation
    SUBTOKEN_VOCAB = [
        "<", "=", ">", "+", "-", "*", "/", "%", "&", "|", "^", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j",
        "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z", "_", "0", "1", "2",
        "3", "4", "5", "6", "7", "8", "9",
    ]
    SUBTOKEN_TO_IDX = {t: i for i, t in enumerate(SUBTOKEN_VOCAB)}
    def __init__(self, add_reverse_edges: bool = True):
        self.add_reverse_edges = add_reverse_edges
        self.nodes: List[GraphNode] = []
        self.edges: List[GraphEdge] = []
        self.last_def: Dict[str, int] = {}
        self.ctrl_stmt_ids: List[int] = []

        self.input_role = self._add_node("Role", "input_param", {})
        self.coeff_role = self._add_node("Role", "coefficient", {})

    def build_from_code(self, code_text: str) -> MultiRelGraph:
        tree = ast.parse(code_text)
        self._collect_control_flow(tree)
        self._visit(tree)
        self._link_control_flow()
        return MultiRelGraph(nodes=self.nodes, edges=self.edges)

    def _get_type_one_hot(self, node_type: str) -> List[float]:
        one_hot = [0.0] * len(self.NODE_TYPE_VOCAB)
        idx = self.NODE_TYPE_TO_IDX.get(node_type)
        if idx is not None:
            one_hot[idx] = 1.0
        return one_hot

    def _get_label_features(self, label: str) -> List[float]:
        label = label.lower()
        subtokens = re.findall("[a-z0-9]+|[^a-z0-9]", label)
        
        # Bag-of-words representation for subtokens
        features = [0.0] * len(self.SUBTOKEN_VOCAB)
        for subtoken in subtokens:
            for char in subtoken:
                if char in self.SUBTOKEN_TO_IDX:
                    features[self.SUBTOKEN_TO_IDX[char]] += 1.0
        return features

    def _add_node(self, node_type: str, label: str, meta: Dict) -> int:
        node_id = len(self.nodes)
        
        type_features = self._get_type_one_hot(node_type)
        label_features = self._get_label_features(label)
        
        # Combine features
        features = type_features + label_features
        
        node = GraphNode(id=node_id, type=node_type, label=label, meta=meta, features=features)
        self.nodes.append(node)
        return node_id

    def _add_edge(self, src: int, dst: int, relation: str):
        self.edges.append(GraphEdge(src=src, dst=dst, relation=relation))
        if self.add_reverse_edges:
            self.edges.append(GraphEdge(src=dst, dst=src, relation=f"{relation}_Rev"))

    def _collect_control_flow(self, root: ast.AST):
        for node in ast.walk(root):
            if isinstance(node, (ast.Assign, ast.Expr, ast.Return, ast.If, ast.For, ast.While)):
                sid = self._add_node("Stmt", type(node).__name__, {"ast_type": type(node).__name__})
                self.ctrl_stmt_ids.append(sid)

    def _link_control_flow(self):
        for i in range(len(self.ctrl_stmt_ids) - 1):
            self._add_edge(self.ctrl_stmt_ids[i], self.ctrl_stmt_ids[i + 1], REL_CTRL)

    def _visit(self, node: ast.AST) -> Optional[int]:
        fn = getattr(self, f"_visit_{type(node).__name__}", None)
        if fn is not None:
            return fn(node)
        for child in ast.iter_child_nodes(node):
            self._visit(child)
        return None

    def _visit_Assign(self, node: ast.Assign) -> Optional[int]:
        aid = self._add_node("Assign", "Assign", {})
        val_id = self._visit(node.value)
        if val_id is not None:
            self._add_edge(val_id, aid, REL_DATA)

        for t in node.targets:
            if isinstance(t, ast.Name):
                tid = self._add_node("NameStore", t.id, {"name": t.id})
                self.last_def[t.id] = tid
                self._add_edge(aid, tid, REL_DATA)
        return aid

    def _visit_Name(self, node: ast.Name) -> Optional[int]:
        if isinstance(node.ctx, ast.Load):
            nid = self._add_node("NameLoad", node.id, {"name": node.id})
            did = self.last_def.get(node.id)
            if did is not None:
                self._add_edge(did, nid, REL_DATA)
            return nid

        nid = self._add_node("NameStore", node.id, {"name": node.id})
        self.last_def[node.id] = nid
        return nid

    def _visit_Constant(self, node: ast.Constant) -> Optional[int]:
        return self._add_node("Constant", repr(node.value), {"value": node.value})

    def _visit_BinOp(self, node: ast.BinOp) -> Optional[int]:
        bid = self._add_node("BinOp", type(node.op).__name__, {"op": type(node.op).__name__})
        l = self._visit(node.left)
        r = self._visit(node.right)
        if l is not None:
            self._add_edge(l, bid, REL_DATA)
        if r is not None:
            self._add_edge(r, bid, REL_DATA)

        if isinstance(node.op, (ast.Mult, ast.Div, ast.Pow)):
            for child in (node.left, node.right):
                if isinstance(child, ast.Constant) and isinstance(child.value, (int, float)):
                    cid = self._visit_Constant(child)
                    if cid is not None:
                        self._add_edge(self.coeff_role, cid, REL_PARAM)
        return bid

    def _visit_Compare(self, node: ast.Compare) -> Optional[int]:
        cid = self._add_node("Compare", "Compare", {})
        left = self._visit(node.left)
        if left is not None:
            self._add_edge(left, cid, REL_DATA)
        for c in node.comparators:
            rid = self._visit(c)
            if rid is not None:
                self._add_edge(rid, cid, REL_DATA)
        return cid

    def _visit_Call(self, node: ast.Call) -> Optional[int]:
        func_name = self._call_name(node.func)
        call_id = self._add_node("Call", func_name, {"func": func_name})

        for arg in node.args:
            aid = self._visit(arg)
            if aid is not None:
                self._add_edge(aid, call_id, REL_DATA)
                if isinstance(arg, ast.Name):
                    self._add_edge(self.input_role, aid, REL_PARAM)

        for kw in node.keywords:
            if kw.value is not None:
                kid = self._visit(kw.value)
                if kid is not None:
                    self._add_edge(kid, call_id, REL_DATA)
        return call_id

    @staticmethod
    def _call_name(node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return node.attr
        return "unknown"
