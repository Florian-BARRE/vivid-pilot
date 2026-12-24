# ====== Code Summary ======
# Public facade of the tree package: categories, detection, model, builders
# (rooms and label groups) and the live PilotTree engine.

from .builder import TreeBuilder
from .categories import CATEGORY_ORDER, LABEL_ONLY, Category, LeafSource
from .detector import CategoryDetector, DetectorSettings
from .engine import PilotTree
from .label_builder import LabelBuilder
from .label_detector import LabelDetector
from .model import CategoryNode, HomeTree, LabelNode, RoomNode, TreeLeaf

__all__ = [
    "CATEGORY_ORDER",
    "LABEL_ONLY",
    "Category",
    "CategoryDetector",
    "CategoryNode",
    "DetectorSettings",
    "HomeTree",
    "LabelBuilder",
    "LabelDetector",
    "LabelNode",
    "LeafSource",
    "PilotTree",
    "RoomNode",
    "TreeBuilder",
    "TreeLeaf",
]
