"""Project-wide constants shared by every module."""

CLASS_NAMES = ["Healthy", "Mosaic", "RedRot", "Rust", "Yellow"]
CLASS_NAMES_TR = {
    "Healthy": "Sağlıklı",
    "Mosaic": "Mozaik",
    "RedRot": "Kırmızı çürüklük",
    "Rust": "Pas",
    "Yellow": "Sarı yaprak",
}
NUM_CLASSES = len(CLASS_NAMES)
IMG_SIZE = 224
SEED = 42

# Fraction of folds used for each subset when the data is split into 10 folds.
SPLIT_FOLDS = {"train": 7, "val": 1, "test": 2}

# Longest side of the cached images. Larger than IMG_SIZE so that the final
# resize happens inside the tf.data pipeline from a sharper source.
CACHE_LONG_SIDE = 512
