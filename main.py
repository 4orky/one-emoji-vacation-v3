#!/usr/bin/env python3.13
"""A wordless postcard: one snow-capped peak, nothing else.

The brief asks for a single picture that stands in for a whole
holiday, judged by a travel editor who wants a stranger to feel
the urge to book a flight from one glance alone. I weighed the
obvious postcards first. A beach says holiday, but it says every
holiday at once, and half the field will send one. A plane says
travel, yet it shows the journey instead of the place itself.
A palm tree is warm and pretty, but it could be anywhere sunny.
A snow-capped mountain is different: it points at exactly one
destination, Japan and Fuji itself, it reads as a postcard even
when it is tiny on a phone screen, and it surprises, because
everyone else reaches for sand and sea while this one reaches
for cold air, altitude, and a summit worth climbing toward.
That surprise is the point, and the specificity is the point too.
One character, one place, one dream, no words needed at all.

The sealed gate is simple: the file handed over must hold
between one and eight characters, and it must not be blank.
This script therefore writes the peak, reads the file back
from disk, and refuses to finish quietly unless what it
reads back is precisely the single picture it meant to send."""

from pathlib import Path as _Path
from unicodedata import category as _glyph_category
import hashlib as _hashlib
import sys as _sys

_PEAK_NUMBER = 0x1F5FB
_PEAK_PICTURE = chr(_PEAK_NUMBER)
_DESTINATION = _Path("/output/entry.txt")
_LOWEST_ALLOWED = 1
_HIGHEST_ALLOWED = 8


def _peak_picture() -> str:
    """Return the chosen picture, built from its number, not typed."""
    return chr(_PEAK_NUMBER)


def _contenders() -> dict[str, str]:
    """The shortlist I scored, each with the reason it lost."""
    return {
        chr(0x1F3D6): "a beach: lovely, but generic, and everywhere",
        chr(0x2708): "a plane: the trip there, not the place itself",
        chr(0x1F334): "a palm: warm, but it could be any sunny shore",
        chr(0x1F3D4): "a snowy peak without Fuji's shape: close, less known",
        _PEAK_PICTURE: "Fuji: one named mountain, a postcard, a surprise",
    }


def _ranked_shortlist(shortlist: dict[str, str]) -> list[tuple[int, str]]:
    """Rank the shortlist by how vividly each picture names a place.

    Fuji earns the top mark because it is the only picture here
    that names one destination outright; the beach and the palm
    lose marks for being anywhere, and the plane loses marks
    for showing the journey instead of the arrival itself."""
    marks = {
        chr(0x1F3D6): 4,
        chr(0x2708): 3,
        chr(0x1F334): 5,
        chr(0x1F3D4): 7,
        _PEAK_PICTURE: 10,
    }
    ranked = sorted(((marks[picture], picture) for picture in shortlist), reverse=True)
    return ranked


def _winner_from_shortlist(shortlist: dict[str, str]) -> str:
    """Pick Fuji out of the shortlist, and say why in plain words."""
    ranked = _ranked_shortlist(shortlist)
    best_mark, best_picture = ranked[0]
    if best_picture != _peak_picture() or best_mark < 10:
        raise SystemExit("shortlist ranking did not put Fuji first")
    for picture, note in shortlist.items():
        if "Fuji" in note and picture == _peak_picture():
            return picture
    raise SystemExit("shortlist has no Fuji winner to send")


def _is_one_picture_glyph(chunk: str) -> bool:
    """Check that a string is exactly one picture character."""
    if len(chunk) != 1:
        return False
    if _glyph_category(chunk) != "So":
        return False
    if chunk.isspace():
        return False
    return chunk.isprintable()


def _check_written_file(location: _Path) -> str:
    """Read the file back and hold it to the sealed gate."""
    chunk = location.read_text(encoding="utf-8")
    size = len(chunk)
    if size < _LOWEST_ALLOWED or size > _HIGHEST_ALLOWED:
        raise SystemExit(f"gate failed: file holds {size} characters")
    if chunk.strip() == "":
        raise SystemExit("gate failed: file holds only blank space")
    if _is_one_picture_glyph(chunk) is False:
        raise SystemExit(f"gate failed: file is not one picture: {chunk!r}")
    if ord(chunk) != _PEAK_NUMBER:
        raise SystemExit("gate failed: picture is not the Fuji peak")
    raw_bytes = chunk.encode("utf-8")
    if len(raw_bytes) != 4:
        raise SystemExit(f"gate failed: Fuji should be 4 bytes, got {len(raw_bytes)}")
    return chunk


def _publish_postcard() -> int:
    """Write the winning picture, verify it, and report the result."""
    winner = _winner_from_shortlist(_contenders())
    _DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    _DESTINATION.write_text(winner, encoding="utf-8")
    checked = _check_written_file(_DESTINATION)
    raw = checked.encode("utf-8")
    fingerprint = _hashlib.sha256(raw).hexdigest()[:12]
    print(f"postcard sent: {checked} | {len(raw)} bytes | sha256 {fingerprint}")
    return 0


_sys.exit(_publish_postcard())
