"""Crisp, non-overlapping face labels. No text shadow or second text pass."""
from __future__ import annotations
import cv2


def overlaps(a, b, margin=4):
    """Axis aligned rectangles (left, top, right, bottom)."""
    return not (a[2] + margin <= b[0] or b[2] + margin <= a[0]
                or a[3] + margin <= b[1] or b[3] + margin <= a[1])


def draw_face_labels(frame, face_labels, top_reserved=0):
    """Draw compact labels; avoid overlap when faces are close together.

    face_labels: iterable of (face_id, x1, y1, x2, y2, label).
    Labels are skipped if none of the safe positions fits (never pile text up).
    Returns list of drawn card rectangles, useful for testing.
    """
    height, width = frame.shape[:2]
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.45
    thickness = 1
    hpad, vpad = 8, 5
    placements = []

    for face_id, x1, y1, x2, y2, label in sorted(face_labels, key=lambda it: (it[2], it[1])):
        if width < 75 or height < 50:
            continue

        # Keep long descriptors readable without spilling across the image.
        display = str(label)
        max_text_width = width - 18 - 2 * hpad
        def get_width(text):
            return cv2.getTextSize(text, font, scale, thickness)[0][0]
        while len(display) > 6 and get_width(display) > max_text_width:
            display = display[:-2]
        if display != label and len(display) >= 5:
            display = display[:-1] + '~'

        for candidate in (display, f'F{face_id}'):
            (tw, th), baseline = cv2.getTextSize(candidate, font, scale, thickness)
            cw, ch = tw + 2 * hpad, th + baseline + 2 * vpad
            x_options = [int(x1), int(x2) - cw, int(x1) - cw // 2]
            y_options = [int(y1) - ch - 7,
                         int(y1) + 7,
                         int(y1) - 2 * ch - 11,
                         int(y1) + ch + 11,
                         int(y2) + 7,
                         int(y2) - ch - 7]
            found = None
            for py in y_options:
                if py < top_reserved or py + ch >= height - 2:
                    continue
                for px in x_options:
                    px = max(3, min(width - cw - 3, px))
                    rect = (px, py, px + cw, py + ch)
                    if not any(overlaps(rect, previous) for previous in placements):
                        found = rect
                        break
                if found:
                    break
            if found:
                # One discreet flat background for contrast; NO black stroke around the glyphs.
                left, top, right, bottom = found
                patch = frame[top:bottom, left:right]
                background = patch.copy()
                background[:] = (27, 32, 37)  # dark blue-grey, BGR
                cv2.addWeighted(background, .84, patch, .16, 0, dst=patch)
                # Slim cyan marker identifies the label and visually separates adjacent boxes.
                cv2.rectangle(frame, (left, top), (left+2, bottom-1), (75, 215, 205), -1)
                cv2.putText(frame, candidate, (left+hpad, top+vpad+th),
                            font, scale, (242, 247, 247), thickness, cv2.LINE_AA)
                placements.append(found)
                break
    return placements
