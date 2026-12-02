"""Load the MVTec AD Bottle category for autoencoder training.

Point this module at a dataset root. Either of these layouts works:

    <root>/bottle/train/good/
    <root>/bottle/test/<defect_type>/
    <root>/bottle/ground_truth/<defect_type>/

    <root>/train/good/
    <root>/test/<defect_type>/
    <root>/ground_truth/<defect_type>/

Training and validation use only normal images from train/good.
Defective images are loaded for testing and are never part of training.
"""

from pathlib import Path

import torch
from PIL import Image
from torch.utils.data import Dataset, random_split
from torchvision import transforms
from torchvision.transforms import InterpolationMode

IMAGE_SIZE = 256
DEFAULT_VAL_RATIO = 0.2
DEFAULT_SEED = 42
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}


def resolve_bottle_dir(root):
    """Return the bottle category folder from a configurable root."""
    root = Path(root).expanduser()
    if not root.exists():
        raise FileNotFoundError(
            f"Dataset root does not exist: {root}. "
            "Pass the MVTec folder that contains bottle/, or the bottle/ folder itself."
        )

    if (root / "train" / "good").is_dir():
        return root

    bottle_dir = root / "bottle"
    if (bottle_dir / "train" / "good").is_dir():
        return bottle_dir

    raise FileNotFoundError(
        f"Could not find train/good under {root}. "
        "Expected <root>/bottle/train/good or <root>/train/good."
    )


def list_images(directory):
    """Return sorted image paths in one folder."""
    directory = Path(directory)
    if not directory.is_dir():
        raise FileNotFoundError(f"Image folder does not exist: {directory}")

    paths = [
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]
    if not paths:
        raise FileNotFoundError(f"No images found in {directory}")
    return sorted(paths)


def build_image_transform(image_size):
    """Scale pixel values to 0–1, then resize to a square tensor.

    Resize runs after ToTensor so torchvision honors antialias. On PIL
    images it ignores that flag and always antialiases.
    """
    return transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Resize(
                (image_size, image_size),
                interpolation=InterpolationMode.BILINEAR,
                antialias=True,
            ),
            transforms.Lambda(lambda image: image.clamp(0.0, 1.0)),
        ]
    )


def build_mask_transform(image_size):
    """Resize a mask with nearest-neighbor interpolation so labels stay 0 or 1."""
    return transforms.Compose(
        [
            transforms.ToTensor(),
            transforms.Resize(
                (image_size, image_size),
                interpolation=InterpolationMode.NEAREST,
                antialias=False,
            ),
        ]
    )


class NormalBottleDataset(Dataset):
    """Normal Bottle images from train/good. Each item is a float tensor."""

    def __init__(self, image_paths, transform):
        self.image_paths = [Path(path) for path in image_paths]
        self.transform = transform

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, index):
        image = Image.open(self.image_paths[index]).convert("RGB")
        return self.transform(image)


class BottleTestDataset(Dataset):
    """Bottle test images, including normal and defective samples.

    Each item is (image, mask, is_defect, defect_type):
    - image: float tensor of shape (3, image_size, image_size)
    - mask: float tensor of shape (1, image_size, image_size), values 0 or 1
    - is_defect: 0 for test/good, 1 for any defect folder
    - defect_type: folder name, such as "good" or "broken_large"

    Normal test images have no MVTec mask, so their mask is all zeros.
    """

    def __init__(self, samples, image_transform, mask_transform, image_size):
        self.samples = samples
        self.image_transform = image_transform
        self.mask_transform = mask_transform
        self.image_size = image_size

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        image_path, mask_path, is_defect, defect_type = self.samples[index]
        image = Image.open(image_path).convert("RGB")
        image = self.image_transform(image)

        if mask_path is None:
            mask = torch.zeros(1, self.image_size, self.image_size)
        else:
            mask_image = Image.open(mask_path).convert("L")
            mask = self.mask_transform(mask_image)

        return image, mask, is_defect, defect_type


def collect_test_samples(bottle_dir):
    """Pair every test image with its ground-truth mask, when one exists."""
    test_dir = bottle_dir / "test"
    if not test_dir.is_dir():
        raise FileNotFoundError(f"Missing test folder: {test_dir}")

    defect_dirs = sorted(
        path for path in test_dir.iterdir() if path.is_dir() and not path.name.startswith(".")
    )
    if not defect_dirs:
        raise FileNotFoundError(f"No test category folders found in {test_dir}")

    samples = []
    for defect_dir in defect_dirs:
        defect_type = defect_dir.name
        is_defect = 0 if defect_type == "good" else 1
        for image_path in list_images(defect_dir):
            mask_path = None
            if is_defect:
                mask_path = (
                    bottle_dir
                    / "ground_truth"
                    / defect_type
                    / f"{image_path.stem}_mask.png"
                )
                if not mask_path.is_file():
                    raise FileNotFoundError(
                        f"Missing ground-truth mask for {image_path}. Expected {mask_path}."
                    )
            samples.append((image_path, mask_path, is_defect, defect_type))
    return samples


def split_train_val(dataset, val_ratio, seed):
    """Hold out a fixed fraction of normal images for validation."""
    if not 0 < val_ratio < 1:
        raise ValueError("val_ratio must be between 0 and 1.")

    total = len(dataset)
    if total < 2:
        raise ValueError(
            f"Need at least 2 normal training images to make a validation split, found {total}."
        )

    val_size = int(round(total * val_ratio))
    val_size = min(max(val_size, 1), total - 1)
    train_size = total - val_size
    generator = torch.Generator().manual_seed(seed)
    return random_split(dataset, [train_size, val_size], generator=generator)


def load_bottle_datasets(
    root,
    image_size=IMAGE_SIZE,
    val_ratio=DEFAULT_VAL_RATIO,
    seed=DEFAULT_SEED,
):
    """Load train, validation, and test sets for the Bottle category.

    root is the MVTec dataset directory or the bottle category directory.
    The same seed always produces the same validation split.
    """
    bottle_dir = resolve_bottle_dir(root)
    image_transform = build_image_transform(image_size)
    mask_transform = build_mask_transform(image_size)

    normal_images = NormalBottleDataset(
        list_images(bottle_dir / "train" / "good"),
        image_transform,
    )
    train_set, val_set = split_train_val(normal_images, val_ratio, seed)
    test_set = BottleTestDataset(
        collect_test_samples(bottle_dir),
        image_transform,
        mask_transform,
        image_size,
    )
    return train_set, val_set, test_set


def subset_paths(subset):
    """File paths behind a random_split subset of NormalBottleDataset."""
    return [subset.dataset.image_paths[index] for index in subset.indices]


def check_bottle_datasets(train_set, val_set, test_set, image_size=IMAGE_SIZE):
    """Raise ValueError if the splits are not safe for autoencoder training."""
    if len(train_set) == 0 or len(val_set) == 0:
        raise ValueError("Training and validation splits must both contain images.")
    if len(test_set) == 0:
        raise ValueError("The test set is empty.")

    train_paths = subset_paths(train_set)
    val_paths = subset_paths(val_set)
    overlap = set(train_paths) & set(val_paths)
    if overlap:
        raise ValueError(f"Train and validation share {len(overlap)} images.")

    for path in train_paths + val_paths:
        if path.parent.name != "good" or path.parent.parent.name != "train":
            raise ValueError(f"Normal split contains an image outside train/good: {path}")

    train_image = train_set[0]
    val_image = val_set[0]
    for name, image in ("train", train_image), ("validation", val_image):
        if tuple(image.shape) != (3, image_size, image_size):
            raise ValueError(f"{name} image shape is {tuple(image.shape)}, expected (3, {image_size}, {image_size}).")
        if image.dtype != torch.float32:
            raise ValueError(f"{name} image dtype is {image.dtype}, expected float32.")
        if image.min() < 0 or image.max() > 1:
            raise ValueError(f"{name} image values are outside 0–1.")

    good_count = 0
    defect_count = 0
    for image, mask, is_defect, defect_type in test_set:
        if tuple(image.shape) != (3, image_size, image_size):
            raise ValueError(f"Test image shape is {tuple(image.shape)} for {defect_type}.")
        if tuple(mask.shape) != (1, image_size, image_size):
            raise ValueError(f"Mask shape is {tuple(mask.shape)} for {defect_type}.")
        allowed = torch.tensor([0.0, 1.0])
        if not torch.isin(torch.unique(mask), allowed).all():
            raise ValueError(
                f"Mask for {defect_type} has values other than 0 and 1. "
                "Masks must be resized with nearest-neighbor interpolation."
            )
        if is_defect == 0:
            good_count += 1
            if defect_type != "good":
                raise ValueError(f"Normal test image has defect type {defect_type}.")
            if torch.any(mask != 0):
                raise ValueError("A normal test image has a non-zero mask.")
        elif is_defect == 1:
            defect_count += 1
            if defect_type == "good":
                raise ValueError("A defective test image was labeled good.")
            if not torch.any(mask > 0):
                raise ValueError(f"Defect mask for {defect_type} is empty.")
        else:
            raise ValueError(f"Unexpected is_defect value: {is_defect}")

    if good_count == 0 or defect_count == 0:
        raise ValueError(
            f"Test set needs both normal and defective images. Found {good_count} normal and {defect_count} defective."
        )

    return {
        "train_images": len(train_set),
        "val_images": len(val_set),
        "test_images": len(test_set),
        "test_good": good_count,
        "test_defect": defect_count,
        "image_shape": (3, image_size, image_size),
        "mask_shape": (1, image_size, image_size),
    }
