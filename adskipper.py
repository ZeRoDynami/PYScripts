"""Click visible screen templates from a local desktop automation script."""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--template-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="directory containing t1.png through t4.png",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.85,
        help="minimum normalized template-match score (0 through 1)",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        help="seconds between screen checks",
    )
    args = parser.parse_args()
    if not 0 <= args.threshold <= 1:
        parser.error("--threshold must be between 0 and 1")
    if args.interval <= 0:
        parser.error("--interval must be greater than 0")
    return args


def load_templates(template_dir: Path) -> list[tuple[str, Any]]:
    import cv2

    templates = []
    for name in ("t1.png", "t2.png", "t3.png", "t4.png"):
        path = template_dir / name
        image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise FileNotFoundError(f"Could not load template image: {path}")
        templates.append((name, image))
    return templates


def find_match(
    screen: Any,
    templates: list[tuple[str, Any]],
    threshold: float,
) -> tuple[str, int, int, float] | None:
    import cv2

    best_match = None
    screen_height, screen_width = screen.shape

    for name, template in templates:
        template_height, template_width = template.shape
        if template_height > screen_height or template_width > screen_width:
            continue

        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        _, score, _, location = cv2.minMaxLoc(result)
        if score >= threshold and (best_match is None or score > best_match[3]):
            center_x = location[0] + template_width // 2
            center_y = location[1] + template_height // 2
            best_match = (name, center_x, center_y, score)

    return best_match


def main() -> None:
    args = parse_args()
    import numpy as np
    import pyautogui

    templates = load_templates(args.template_dir)
    pyautogui.FAILSAFE = True

    print("Watching the screen. Move the pointer to the upper-left corner to stop.")
    while True:
        time.sleep(args.interval)
        screenshot = pyautogui.screenshot().convert("L")
        screen = np.asarray(screenshot)
        match = find_match(screen, templates, args.threshold)
        if match is not None:
            name, x, y, score = match
            print(f"Matched {name} ({score:.3f}); clicking its center.")
            pyautogui.click(x, y)


if __name__ == "__main__":
    main()
