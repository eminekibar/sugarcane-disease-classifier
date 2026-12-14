import sugarcane
from sugarcane.config import CLASS_NAMES, NUM_CLASSES


def test_package_imports():
    assert sugarcane.__version__


def test_class_order_is_fixed():
    assert CLASS_NAMES == ["Healthy", "Mosaic", "RedRot", "Rust", "Yellow"]
    assert NUM_CLASSES == 5
