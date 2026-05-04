#!/usr/bin/env python3
"""
04_generate_enhancement_layers.py
Enhancement Stack: generate multiple derived views from one image.
  01_original  02_grayscale  03_autocontrast  04_clahe_local_contrast
  05_edge_detection  06_embossed_relief  07_shadow_variance
  08_light_direction_difference  09_inverted  10_normal_map  11_depth_map
"""
import cv2
import numpy as np
from pathlib import Path
import argparse


def generate_enhancement_layers(input_path: Path, output_dir: Path):
    """Generate all enhancement layers from a single image."""
    output_dir.mkdir(parents=True, exist_ok=True)
    img = cv2.imread(str(input_path))
    if img is None:
        print(f"ERROR: Cannot read {input_path}")
        return

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 01 — Grayscale
    cv2.imwrite(str(output_dir / "01_gray.png"), gray)

    # 02 — Autocontrast (normalization)
    norm = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
    cv2.imwrite(str(output_dir / "02_autocontrast.png"), norm)

    # 03 — CLAHE local contrast
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    clahe_img = clahe.apply(gray)
    cv2.imwrite(str(output_dir / "03_clahe.png"), clahe_img)

    # 04 — Edge detection (Canny)
    edges = cv2.Canny(clahe_img, 50, 150)
    cv2.imwrite(str(output_dir / "04_edges.png"), edges)

    # 05 — Emboss-like relief filter
    kernel = np.array([
        [-2, -1, 0],
        [-1,  1, 1],
        [ 0,  1, 2]
    ])
    emboss = cv2.filter2D(gray, -1, kernel)
    emboss = cv2.normalize(emboss, None, 0, 255, cv2.NORM_MINMAX)
    cv2.imwrite(str(output_dir / "05_emboss.png"), emboss)

    # 06 — Inverted
    inverted = cv2.bitwise_not(gray)
    cv2.imwrite(str(output_dir / "06_inverted.png"), inverted)

    # 07 — Sobel edge magnitude
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    magnitude = np.sqrt(sobelx**2 + sobely**2)
    magnitude = cv2.normalize(magnitude, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    cv2.imwrite(str(output_dir / "07_sobel_magnitude.png"), magnitude)

    print(f"Generated {len(list(output_dir.glob('*.png')))} enhancement layers in {output_dir}")


def shadow_variance_map(input_dir: Path, output_path: Path):
    """Calculate which pixels change most across raking-light images."""
    images = []
    for path in sorted(input_dir.glob("*.jpg")) + sorted(input_dir.glob("*.png")):
        img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if img is not None:
            images.append(img.astype(np.float32))

    if len(images) < 2:
        print("Need at least 2 images for shadow variance")
        return

    stack = np.stack(images, axis=0)
    variance = np.var(stack, axis=0)
    variance = cv2.normalize(variance, None, 0, 255, cv2.NORM_MINMAX)
    variance = variance.astype(np.uint8)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), variance)
    print(f"Shadow variance map: {output_path} ({len(images)} images)")


def raking_difference(left_path: Path, right_path: Path, output_path: Path):
    """Subtract opposite lighting directions to reveal surface relief."""
    left = cv2.imread(str(left_path), cv2.IMREAD_GRAYSCALE)
    right = cv2.imread(str(right_path), cv2.IMREAD_GRAYSCALE)

    if left is None or right is None:
        print("ERROR: Cannot read raking images")
        return

    # Ensure same size
    if left.shape != right.shape:
        right = cv2.resize(right, (left.shape[1], left.shape[0]))

    diff = cv2.absdiff(left, right)
    diff = cv2.normalize(diff, None, 0, 255, cv2.NORM_MINMAX)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), diff)
    print(f"Raking difference: {output_path}")


def candiate_mark_detector(input_path: Path, output_dir: Path, min_area: int = 20):
    """Find candidate marks using thresholding + contour detection."""
    output_dir.mkdir(parents=True, exist_ok=True)
    img = cv2.imread(str(input_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"ERROR: Cannot read {input_path}")
        return

    _, thresh = cv2.threshold(img, 40, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    clean = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    overlay = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    candidates = []

    for i, cnt in enumerate(contours):
        x, y, w, h = cv2.boundingRect(cnt)
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue
        candidates.append({
            "id": i,
            "x": int(x), "y": int(y),
            "w": int(w), "h": int(h),
            "area": float(area),
        })
        cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imwrite(str(output_dir / "candidate_marks_overlay.png"), overlay)

    # Save JSON
    import json
    json_path = output_dir / "candidate_marks.json"
    json_path.write_text(json.dumps(candidates, indent=2))
    print(f"Found {len(candidates)} candidate marks -> {output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Heritage artifact enhancement tools")
    sub = parser.add_subparsers(dest="command")

    enhance = sub.add_parser("enhance", help="Generate enhancement layers")
    enhance.add_argument("input", help="Input image path")
    enhance.add_argument("--output", "-o", default="processed/enhanced", help="Output directory")

    variance = sub.add_parser("variance", help="Shadow variance map")
    variance.add_argument("input_dir", help="Directory of raking-light images")
    variance.add_argument("--output", "-o", default="processed/enhanced/shadow_variance_map.png")

    diff = sub.add_parser("diff", help="Raking light difference")
    diff.add_argument("left", help="Left-light image")
    diff.add_argument("right", help="Right-light image")
    diff.add_argument("--output", "-o", default="processed/enhanced/raking_difference.png")

    marks = sub.add_parser("marks", help="Detect candidate marks")
    marks.add_argument("input", help="Input image (e.g., shadow variance map)")
    marks.add_argument("--output", "-o", default="processed/overlays")
    marks.add_argument("--min-area", type=int, default=20)

    args = parser.parse_args()

    if args.command == "enhance":
        generate_enhancement_layers(Path(args.input), Path(args.output))
    elif args.command == "variance":
        shadow_variance_map(Path(args.input_dir), Path(args.output))
    elif args.command == "diff":
        raking_difference(Path(args.left), Path(args.right), Path(args.output))
    elif args.command == "marks":
        candiate_mark_detector(Path(args.input), Path(args.output), args.min_area)
    else:
        parser.print_help()
