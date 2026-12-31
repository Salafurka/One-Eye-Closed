"""Stable person-to-voice slot allocation for FaceTrack Studio.

Matches camera face rectangles to person rectangles; preserves a 15-slot voice
lease across brief occlusion. Identity is a best-effort *tracking ID*, never
biometric identification. No video data are stored by this module.
"""
from __future__ import annotations
from math import hypot

VOICE_SLOTS = 15


def center(box):
    x, y, w, h = box
    return x + w/2.0, y + h/2.0


def inside_face(facebox, personbox):
    fx, fy = center(facebox)
    px, py, pw, ph = personbox
    margin_x = min(0.025, pw * 0.08)
    margin_y = min(0.03, ph * 0.06)
    return (px-margin_x <= fx <= px+pw+margin_x and
            py-margin_y <= fy <= py+ph*0.76+margin_y)


def build_candidates(faces, persons):
    """Prefer YOLO person IDs, with face-only fallback when no body box matches."""
    candidates = []
    unmatched = set(range(len(faces)))
    # Assign a face at most once even with overlapping body boxes.
    for p in persons:
        best = None
        best_metric = float('inf')
        px, py = center(p['box'])
        for fi in unmatched:
            f = faces[fi]
            if not inside_face(f['box'], p['box']):
                continue
            fx, fy = center(f['box'])
            score = hypot(fx-px, fy-(p['box'][1]+p['box'][3]*.23))
            if score < best_metric:
                best, best_metric = fi, score
        f = faces[best] if best is not None else None
        if best is not None:
            unmatched.remove(best)
        candidates.append({'key': ('person', int(p['id'])), 'person_id': int(p['id']),
                           'face_id': int(f['id']) if f else 0, 'face': f,
                           'person': p, 'box': p['box']})
    for fi in sorted(unmatched):
        f = faces[fi]
        candidates.append({'key': ('face', int(f['id'])), 'person_id': 0,
                           'face_id': int(f['id']), 'face': f, 'person': None,
                           'box': f['box']})
    return candidates


class VoiceAssigner:
    def __init__(self, hold_seconds=2.0, slots=VOICE_SLOTS):
        self.hold_seconds = float(hold_seconds)
        self.slots = int(slots)
        self.leases = {}
        self.next_session = 1

    def reset(self):
        self.leases.clear()

    def _match_score(self, lease, candidate, now):
        # Exact track IDs are preferred. If the YOLO ID changes temporarily,
        # keep the voice when face ID stays the same.
        if candidate['key'] == lease['key']:
            return 0.0
        if lease['face_id'] and candidate['face_id'] == lease['face_id']:
            return .001
        # Re-acquire a briefly lost subject by proximity; don't treat
        # this as robust biometric re-identification.
        if now - lease['last_seen'] > self.hold_seconds:
            return None
        x, y = center(lease['box'])
        a, b = center(candidate['box'])
        distance = hypot(x-a, y-b)
        if distance <= .13:
            return .10 + distance
        return None

    def update(self, faces, persons, now, enabled):
        """Return mapping slot -> assignment (includes absent-but-held leases)."""
        allowed = [i for i in range(1, self.slots+1) if i <= len(enabled) and enabled[i-1]]
        for slot in list(self.leases):
            if slot not in allowed or now - self.leases[slot]['last_seen'] > self.hold_seconds:
                del self.leases[slot]
        candidates = build_candidates(faces, persons)
        matched_slots = set()
        matched_candidates = set()
        edges = []
        for slot, lease in self.leases.items():
            for n, candidate in enumerate(candidates):
                score = self._match_score(lease, candidate, now)
                if score is not None:
                    edges.append((score, slot, n))
        edges.sort()
        for _, slot, n in edges:
            if slot in matched_slots or n in matched_candidates:
                continue
            lease = self.leases[slot]
            candidate = candidates[n]
            lease.update(candidate)
            lease.update(last_seen=now, present=True)
            matched_slots.add(slot)
            matched_candidates.add(n)
        # Silent reserve while temporarily occluded; no narration of stale face.
        for slot, lease in self.leases.items():
            if slot not in matched_slots:
                lease['present'] = False
                lease['face'] = None
                lease['person'] = None
        # New people receive available slots, never steal a held identity.
        for n, candidate in enumerate(candidates):
            if n in matched_candidates:
                continue
            free = next((slot for slot in allowed if slot not in self.leases), None)
            if free is None:
                break
            lease = dict(candidate)
            lease.update(last_seen=now, present=True, session=self.next_session)
            self.next_session += 1
            self.leases[free] = lease
        return {slot: dict(lease, slot=slot,
                           x=center(lease['box'])[0],
                           y=center(lease['box'])[1],
                           assigned=True,
                           face_visible=bool(lease['present'] and lease['face']))
                for slot, lease in sorted(self.leases.items())}
