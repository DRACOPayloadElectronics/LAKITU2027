"""
lab_color_threshold.py

Builds an a/b 2D histogram of your object (and of the background), picks
inRange thresholds from it, and tests them on photos it has never seen.

Folder layout (masks: white = object, black = everything else):
    data/train/photo01.jpg   data/train/photo01_mask.png   <- used to build the histogram
    data/test/photo07.jpg    data/test/photo07_mask.png    <- held back for step 9

Usage:
    python lab_color_threshold.py selftest          # compare calcHist with a hand count
    python lab_color_threshold.py mask data/train   # make masks: drag a box, grabCut fills in the object
    python lab_color_threshold.py mask data/test
    python lab_color_threshold.py                   # run steps 3-9

Take the photos with the SAME camera and settings you will fly with,
in sun, cloud and shade (step 1). Put ~20% of them in data/test.
"""
import glob
import os
import sys

import cv2
import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------------- settings
BIN_WIDTH = 4                  # step 4: each bin covers 4 values ...
N_BINS = 256 // BIN_WIDTH      # ... so 256 / 4 = 64 bins per axis
WORK_WIDTH = 640               # shrink photos to roughly what the payload will process
BLUR = (7, 7)                  # Gaussian blur window (step 3)
LOW_PCT, HIGH_PCT = 1, 99      # step 8: keep the middle 98% of object pixels


# ---------------------------------------------------------------- helpers
def mask_path_for(img_path):
    return img_path.rsplit(".", 1)[0] + "_mask.png"


def load_pair(img_path):
    """Load a photo and its mask, both shrunk to WORK_WIDTH."""
    img = cv2.imread(img_path)
    mask = cv2.imread(mask_path_for(img_path), cv2.IMREAD_GRAYSCALE)
    if img is None or mask is None:
        raise FileNotFoundError(f"missing photo or mask for {img_path}")
    scale = WORK_WIDTH / img.shape[1]
    size = (WORK_WIDTH, round(img.shape[0] * scale))           # (width, height)
    img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    mask = cv2.resize(mask, size, interpolation=cv2.INTER_NEAREST)
    mask = np.where(mask > 127, 255, 0).astype(np.uint8)       # strictly 0 or 255
    return img, mask


def to_lab(img):
    """Step 3: blur to smooth sensor noise, then BGR -> Lab (8-bit: 128 = neutral gray)."""
    blurred = cv2.GaussianBlur(img, BLUR, 0)
    return cv2.cvtColor(blurred, cv2.COLOR_BGR2Lab)


def ab_histogram(lab, mask, hist=None):
    """Steps 4-5: for every pixel where mask is 255, add 1 to cell [a // BIN_WIDTH, b // BIN_WIDTH].

    Channels [1, 2] = a and b (channel 0 = L is ignored on purpose).
    Result: N_BINS x N_BINS float array, rows = a, columns = b.
    Pass an existing hist to keep adding to it across many photos.
    """
    return cv2.calcHist([lab], [1, 2], mask, [N_BINS, N_BINS], [0, 256, 0, 256],
                        hist=hist, accumulate=hist is not None)


def percentile(sorted_vals, p):
    """The value below which p% of the pixels fall: the (p/100 * N)-th smallest one."""
    i = int(round(p / 100 * (len(sorted_vals) - 1)))
    return int(sorted_vals[i])


# ---------------------------------------------------------------- selftest
def selftest():
    """Build a tiny image with known colors and check calcHist against a hand-written loop."""
    img = np.zeros((10, 10, 3), np.uint8)
    img[:6] = (150, 60, 170)   # BGR: a dark pink, top 6 rows  -> 60 pixels
    img[6:] = (60, 140, 70)    # BGR: a green, bottom 4 rows   -> 40 pixels
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2Lab)   # no blur here, so every pixel is exact
    mask = np.full((10, 10), 255, np.uint8)      # count everything

    # The 2D histogram by hand: one loop, one += per pixel
    hand = np.zeros((N_BINS, N_BINS), np.float32)
    for y in range(10):
        for x in range(10):
            a, b = int(lab[y, x, 1]), int(lab[y, x, 2])
            hand[a // BIN_WIDTH, b // BIN_WIDTH] += 1

    opencv = ab_histogram(lab, mask)

    for name, (y, x) in (("pink ", (0, 0)), ("green", (9, 9))):
        a, b = int(lab[y, x, 1]), int(lab[y, x, 2])
        cell = (a // BIN_WIDTH, b // BIN_WIDTH)
        print(f"{name}: a={a:3d} b={b:3d} -> cell {cell}, "
              f"hand count {int(hand[cell])}, calcHist count {int(opencv[cell])}")

    assert np.array_equal(hand, opencv), "calcHist and the hand count disagree!"
    print("OK: calcHist gives exactly the same histogram as the hand-written loop")


# ---------------------------------------------------------------- step 2 helper
def make_masks(folder):
    """Step 2: for each photo without a mask, drag a box around the object;
    grabCut then separates the object from the background inside that box."""
    for img_path in sorted(glob.glob(os.path.join(folder, "*.jpg"))):
        if os.path.exists(mask_path_for(img_path)):
            continue
        img = cv2.imread(img_path)
        scale = min(1.0, 1200 / img.shape[1])                  # fit on screen
        small = cv2.resize(img, None, fx=scale, fy=scale)

        x, y, w, h = cv2.selectROI("Drag a box around the object, ENTER = accept, c = skip", small)
        cv2.destroyAllWindows()
        if w == 0 or h == 0:
            continue

        gc = np.zeros(small.shape[:2], np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        cv2.grabCut(small, gc, (x, y, w, h), bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        obj = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        obj = cv2.resize(obj, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)

        preview = img.copy()
        preview[obj == 0] //= 3                                # darken what is NOT the object
        cv2.imshow("Mask preview: any key = save, ESC = discard",
                   cv2.resize(preview, None, fx=scale, fy=scale))
        key = cv2.waitKey(0)
        cv2.destroyAllWindows()
        if key != 27:
            cv2.imwrite(mask_path_for(img_path), obj)
            print("saved", mask_path_for(img_path))


# ---------------------------------------------------------------- steps 3-9
def draw(ax, hist, title, cmap):
    """Step 6: color each cell by log(1 + count). Transposed so x = a and y = b."""
    ax.imshow(np.log1p(hist).T, origin="lower", extent=[0, 256, 0, 256], cmap=cmap)
    ax.axvline(128, color="white", lw=0.5)                     # the two lines cross
    ax.axhline(128, color="white", lw=0.5)                     # at the gray point
    ax.set_xlabel("a   (green  <-  128  ->  magenta/red)")
    ax.set_ylabel("b   (blue  <-  128  ->  yellow)")
    ax.set_title(title)


def main():
    train = sorted(glob.glob("data/train/*.jpg"))
    if not train:
        sys.exit("No photos in data/train/ (see the top of this file)")

    # Steps 3-5 and 7: one histogram for the object, one for the background
    obj_hist = bg_hist = None
    obj_a, obj_b = [], []
    for path in train:
        img, mask = load_pair(path)
        lab = to_lab(img)
        bg_mask = cv2.bitwise_not(mask)                        # step 7: everything else
        obj_hist = ab_histogram(lab, mask, obj_hist)
        bg_hist = ab_histogram(lab, bg_mask, bg_hist)
        obj_a.append(lab[:, :, 1][mask > 0])                   # raw values, for step 8
        obj_b.append(lab[:, :, 2][mask > 0])

    obj_a = np.sort(np.concatenate(obj_a))
    obj_b = np.sort(np.concatenate(obj_b))
    print(f"{len(obj_a)} object pixels from {len(train)} photos")

    # Step 8: the range that holds the middle 98% of object pixels, per channel
    a_lo, a_hi = percentile(obj_a, LOW_PCT), percentile(obj_a, HIGH_PCT)
    b_lo, b_hi = percentile(obj_b, LOW_PCT), percentile(obj_b, HIGH_PCT)
    print(f"Thresholds:  a in [{a_lo}, {a_hi}]   b in [{b_lo}, {b_hi}]   (L: any)")
    print(f"  Python:  cv2.inRange(lab, ({0}, {a_lo}, {b_lo}), ({255}, {a_hi}, {b_hi}))")
    print(f"  C++:     cv::inRange(lab, cv::Scalar(0, {a_lo}, {b_lo}), cv::Scalar(255, {a_hi}, {b_hi}), mask);")

    # Step 6 (and the check from step 7): look at the clouds
    fig, axes = plt.subplots(1, 3, figsize=(17, 5.5))
    draw(axes[0], obj_hist, "Object pixels", "magma")
    draw(axes[1], bg_hist, "Background pixels", "gray")
    draw(axes[2], bg_hist, "Overlay: object outline + threshold box", "gray")
    centers = np.arange(N_BINS) * BIN_WIDTH + BIN_WIDTH / 2    # value at the middle of each cell
    axes[2].contour(centers, centers, np.log1p(obj_hist).T, levels=5, cmap="spring")
    axes[2].add_patch(plt.Rectangle((a_lo, b_lo), a_hi - a_lo, b_hi - b_lo,
                                    fill=False, edgecolor="cyan", lw=1.5))
    plt.tight_layout()
    plt.savefig("ab_histogram.png", dpi=120)
    print("Saved the plot to ab_histogram.png")
    plt.show()

    # Step 9: try the thresholds on photos that were NOT used to build them
    test = sorted(glob.glob("data/test/*.jpg"))
    if not test:
        print("No photos in data/test/, skipping step 9")
        return
    lower = np.array([0, a_lo, b_lo], np.uint8)
    upper = np.array([255, a_hi, b_hi], np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    print("\nTest photos:")
    for path in test:
        img, truth = load_pair(path)
        pred = cv2.inRange(to_lab(img), lower, upper)
        pred = cv2.morphologyEx(pred, cv2.MORPH_OPEN, kernel)    # remove specks
        pred = cv2.morphologyEx(pred, cv2.MORPH_CLOSE, kernel)   # fill small holes

        obj_px = cv2.countNonZero(truth)
        bg_px = truth.size - obj_px
        found = cv2.countNonZero(cv2.bitwise_and(pred, truth))
        wrong = cv2.countNonZero(cv2.bitwise_and(pred, cv2.bitwise_not(truth)))
        found_pct = 100 * found / obj_px if obj_px else float("nan")
        wrong_pct = 100 * wrong / bg_px if bg_px else float("nan")
        print(f"  {os.path.basename(path):24s} found {found_pct:5.1f}% of the object, "
              f"wrongly marked {wrong_pct:5.2f}% of the background")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        selftest()
    elif len(sys.argv) > 2 and sys.argv[1] == "mask":
        make_masks(sys.argv[2])
    else:
        main()
