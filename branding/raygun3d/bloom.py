"""Glow round the lit parts of a render: python3 bloom.py IN.png OUT.jpg"""
import sys

import cv2
import numpy as np

im = cv2.imread(sys.argv[1])[:, :, :3].astype(np.float32) / 255
w = im.shape[1]
sat = im.max(2) - im.min(2)
src = im ** 2.2 * np.clip((im.max(2) - .62) * 3, 0, 1)[..., None] * np.clip(sat * 2.2, .06, 1)[..., None]
glow = sum(k * cv2.GaussianBlur(src, (0, 0), w * s) for s, k in ((.003, .35), (.011, .32), (.04, .30)))
out = 1 - (1 - np.clip(im ** 2.2, 0, 1)) * (1 - np.clip(glow, 0, 1))
y, x = np.mgrid[-1:1:im.shape[0] * 1j, -1:1:w * 1j]
out = np.clip(out, 0, 1) ** (1 / 2.2) * (1 - .28 * np.clip(x * x * .7 + y * y * .5, 0, 1))[..., None]
cv2.imwrite(sys.argv[2], (np.clip(out, 0, 1) * 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
