"""v8.9: restore original MediaPipe FACE_OVAL; opacity must not alter shape."""
import cv2
import numpy as np
from blob_overlay import paint_blob
from video_rtsp import portrait_with_annotations
from vision_utils import FACE_OVAL
from types import SimpleNamespace


def test_polygon_mask_at_100_matches_v87_exactly():
    image = np.full((200, 240, 3), (20, 40, 60), np.uint8)
    original = image.copy()
    pts = [(100, 35), (160, 80), (120, 155), (60, 105)]
    expected = np.zeros(image.shape[:2], np.uint8)
    cv2.fillPoly(expected, [np.array(pts, np.int32)], 255)
    # This bounding box intentionally extends FAR outside the oval; v8.8
    # erroneously added an ellipse over the whole rect.
    paint_blob(image, pts, (0, 255, 0), 100, (5, 5, 235, 195))
    assert np.array_equal(np.any(image != original, axis=2), expected > 0)
    assert tuple(image[15, 15]) == tuple(original[15, 15])
    assert tuple(image[95, 112]) == (0, 255, 0)


def test_opacity_preserves_mask_area_and_changes_only_color():
    pts = [(45, 20), (90, 55), (65, 110), (25, 75)]
    original = np.full((140, 130, 3), 30, np.uint8)
    masks = []
    for opacity in (1, 27, 50, 100):
        im = original.copy()
        paint_blob(im, pts, (0, 210, 30), opacity)
        masks.append(np.any(im != original, axis=2))
    assert all(np.array_equal(m, masks[0]) for m in masks[1:])
    transparent = original.copy()
    paint_blob(transparent, pts, (0, 210, 30), 0)
    assert np.array_equal(transparent, original)


def test_no_egg_when_landmarks_absent():
    im = np.full((150, 150, 3), 30, np.uint8)
    original = im.copy()
    paint_blob(im, [], (0, 255, 0), 100, (20, 20, 130, 130))
    assert np.array_equal(im, original)


def test_portrait_uses_precise_face_outline():
    src = np.full((480, 640, 3), 30, np.uint8)
    person = {'id': 1, 'box': (.25, .10, .50, .80)}
    face = {'id': 2, 'box': (.35, .20, .25, .32), 'expression': 'smile', 'landmarks': []}
    lm = [SimpleNamespace(x=.47, y=.32) for _ in range(max(FACE_OVAL) + 1)]
    angles = np.linspace(0, 2 * np.pi, len(FACE_OVAL), endpoint=False)
    for i, a in zip(FACE_OVAL, angles):
        lm[i] = SimpleNamespace(x=.47 + .08 * np.cos(a), y=.32 + .11 * np.sin(a))
    face['landmarks'] = lm
    clean = portrait_with_annotations(src, person, face, [], 256, 'head', 360, 640,
                                    {'blob_fill': False}, {})
    opaque = portrait_with_annotations(src, person, face, [], 256, 'head', 360, 640,
                                     {'blob_fill': True, 'blob_opacity': '100'},
                                     {'blob_color': '#18e0a0'})
    assert opaque.shape == (640, 360, 3)
    assert np.any(opaque != clean)
    assert np.array_equal(opaque[0, :], clean[0, :])  # no padded ellipse reaching border
