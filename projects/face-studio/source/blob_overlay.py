"""MediaPipe face-oval fill with independently adjustable opacity.

Preserves the original v8.7 FACE_OVAL outline exactly; no enlarged hull,
ellipse, or rectangle is added. Shared by the main view and /personN RTSP.
"""
from __future__ import annotations

import cv2
import numpy as np


def clamp_opacity(value, default=27):
    try:
        opacity = float(value)
    except (TypeError, ValueError):
        opacity = float(default)
    return max(0.0, min(100.0, opacity)) / 100.0


def paint_blob(frame, outline_points, color, opacity=27, face_rect=None):
    """Fill the ordered MediaPipe FACE_OVAL polygon using its original shape.

    `outline_points`: pixel coordinates in the destination frame, **in the
    ordered FACE_OVAL sequence** from vision_utils. `face_rect` remains in the
    signature for compatibility but is deliberately NOT used to draw an ellipse.

    If landmarks are unavailable, nothing is drawn; this avoids masking areas
    not actually established by the face contour. This is a cosmetic overlay,
    not a guaranteed privacy/anonymization solution.
    """
    alpha = clamp_opacity(opacity)
    if alpha == 0:
        return frame

    if outline_points is None:
        return frame
    points = np.asarray(outline_points, dtype=np.float32)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 3:
        return frame
    if not np.isfinite(points).all():
        return frame

    # This is the SAME ordered face oval that v8.7 passed to cv2.fillPoly.
    polygon = np.rint(points).astype(np.int32)
    mask = np.zeros(frame.shape[:2], dtype=np.uint8)
    cv2.fillPoly(mask, [polygon], 255)
    selected = mask != 0
    if not np.any(selected):
        return frame

    bgr = np.asarray(color, dtype=np.uint8).reshape(3)
    if alpha >= 1.0:
        frame[selected] = bgr
    else:
        frame[selected] = np.clip(
            frame[selected].astype(np.float32) * (1.0 - alpha)
            + bgr.astype(np.float32) * alpha,
            0, 255,
        ).astype(np.uint8)
    return frame
