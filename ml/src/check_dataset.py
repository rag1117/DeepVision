"""Check the Bottle loader and show a few images with masks.

From the ml/ directory:

    python -m src.check_dataset --root /path/to/mvtec

Add --save preview.png when you want a file instead of an on-screen figure.
"""

import argparse

import matplotlib.pyplot as plt

from src.dataset import (
    DEFAULT_SEED,
    DEFAULT_VAL_RATIO,
    IMAGE_SIZE,
    check_bottle_datasets,
    load_bottle_datasets,
)


def parse_args():
    parser = argparse.ArgumentParser(description="Check the MVTec Bottle data loader.")
    parser.add_argument(
        "--root",
        required=True,
        help="MVTec dataset folder, or the bottle category folder.",
    )
    parser.add_argument("--image-size", type=int, default=IMAGE_SIZE)
    parser.add_argument("--val-ratio", type=float, default=DEFAULT_VAL_RATIO)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--save",
        default=None,
        help="Optional path for the sample figure. If omitted, the figure is shown.",
    )
    return parser.parse_args()


def preview_indices(test_set, limit=4):
    """Pick one normal test image and up to three defect types."""
    chosen = []
    seen_types = set()
    for want_defect in (0, 1):
        for index, sample in enumerate(test_set.samples):
            _, _, is_defect, defect_type = sample
            if is_defect != want_defect or defect_type in seen_types:
                continue
            seen_types.add(defect_type)
            chosen.append(index)
            if len(chosen) == limit:
                return chosen
    return chosen


def show_samples(train_set, test_set, save_path):
    test_indices = preview_indices(test_set)
    columns = max(len(test_indices), min(4, len(train_set)))
    figure, axes = plt.subplots(3, columns, figsize=(3 * columns, 8))
    if columns == 1:
        axes = axes.reshape(3, 1)

    for column in range(columns):
        for row in range(3):
            axes[row, column].axis("off")

        if column < len(train_set):
            image = train_set[column].permute(1, 2, 0).numpy()
            axes[0, column].imshow(image)
            axes[0, column].set_title("train good")

        if column < len(test_indices):
            image, mask, _, defect_type = test_set[test_indices[column]]
            axes[1, column].imshow(image.permute(1, 2, 0).numpy())
            axes[1, column].set_title(f"test {defect_type}")
            axes[2, column].imshow(mask.squeeze(0).numpy(), cmap="gray", vmin=0, vmax=1)
            axes[2, column].set_title("mask")

    figure.tight_layout()
    if save_path:
        figure.savefig(save_path, dpi=120)
        print(f"Saved sample figure to {save_path}")
    else:
        plt.show()
    plt.close(figure)


def main():
    args = parse_args()
    train_set, val_set, test_set = load_bottle_datasets(
        args.root,
        image_size=args.image_size,
        val_ratio=args.val_ratio,
        seed=args.seed,
    )
    summary = check_bottle_datasets(
        train_set,
        val_set,
        test_set,
        image_size=args.image_size,
    )

    print("Bottle dataset check passed.")
    print(f"Train images (normal only): {summary['train_images']}")
    print(f"Validation images (normal only): {summary['val_images']}")
    print(f"Test images: {summary['test_images']}")
    print(f"  normal: {summary['test_good']}")
    print(f"  defective: {summary['test_defect']}")
    print(f"Image tensor shape: {summary['image_shape']}")
    print(f"Mask tensor shape: {summary['mask_shape']}")
    print(f"Validation seed: {args.seed}")
    show_samples(train_set, test_set, args.save)


if __name__ == "__main__":
    main()
