import numpy as np
from overlay_labels import draw_face_labels, overlaps

def test_face_labels_do_not_overlap():
    frame = np.zeros((400, 800, 3), dtype=np.uint8)
    labels = [(1, 150, 200, 320, 390, 'F1 worried_like:0.32 curious_like:0.31'),
              (2, 190, 200, 410, 390, 'F2 worried_like:0.31 curious_like:0.32')]
    areas=draw_face_labels(frame, labels, top_reserved=40)
    assert len(areas) == 2
    assert not overlaps(areas[0], areas[1])
    assert int(frame.sum()) > 0

def test_labels_inside_frame():
    frame = np.zeros((120, 200, 3), dtype=np.uint8)
    areas = draw_face_labels(frame, [(1, 2, 3, 150, 100, 'F1 surprise:0.70')])
    for x1,y1,x2,y2 in areas:
        assert 0 <= x1 < x2 <= 200
        assert 0 <= y1 < y2 <= 120

def test_small_image_graceful():
    frame = np.zeros((20, 35, 3), dtype=np.uint8)
    assert draw_face_labels(frame, [(1, 0, 0, 20, 15, 'F1 smile:1.00')]) == []
