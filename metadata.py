"""
metadata.py
------------

Provide functions for extracting metadata from audio files using the
`mutagen` library.  Metadata includes common tags such as title, artist,
album and track length.  The library supports a variety of file formats
including MP3, OGG, FLAC, WAV and more.

If metadata is missing for a field, sensible defaults are returned (e.g.,
the file name for the title).  The length is returned in seconds as a
floating point number.
"""

from __future__ import annotations

import os
from typing import Dict, Any

from mutagen import File


def extract_metadata(file_path: str) -> Dict[str, Any]:
    """Extract and normalise metadata fields from an audio file.

    Parameters
    ----------
    file_path : str
        Path to the audio file from which metadata should be read.

    Returns
    -------
    Dict[str, Any]
        A dictionary with keys `'title'`, `'artist'`, `'album'` and `'length'`.  If the
        corresponding tag is not present in the file, a reasonable default is used
        (e.g., the base file name for the title).  The length value is the
        approximate duration in seconds, or 0.0 if it cannot be determined.
    """
    # Attempt to load the file using Mutagen.  For unknown formats or corrupted
    # files, `mutagen.File` returns None.
    audio = File(file_path)
    metadata: Dict[str, Any] = {}

    # Default values
    metadata['title'] = os.path.splitext(os.path.basename(file_path))[0]
    metadata['artist'] = ''
    metadata['album'] = ''
    metadata['length'] = 0.0

    if audio is None:
        return metadata

    # Length: available on the info object
    try:
        metadata['length'] = float(getattr(audio.info, 'length', 0.0))
    except Exception:
        metadata['length'] = 0.0

    # Extract tags if present.  Tag names differ between formats (MP3 ID3 vs AAC vs FLAC vs OGG),
    # so we check multiple possibilities for each field.
    tags = getattr(audio, 'tags', None)
    if tags:
        # Mutagen sometimes stores keys as bytes or as TagKeys; normalise to strings
        def _get_tag(possible_keys):
            for key in possible_keys:
                if key in tags:
                    value = tags[key]
                    # A tag's value can be a list or a mutagen text object; we cast to string
                    if isinstance(value, list):
                        return str(value[0]) if value else ''
                    return str(value)
            return ''

        # Title
        title_keys = ['TIT2', 'title', '\xa9nam', 'NAME']
        title = _get_tag(title_keys)
        if title:
            metadata['title'] = title
        # Artist
        artist_keys = ['TPE1', 'artist', '\xa9ART', 'ARTIST']
        artist = _get_tag(artist_keys)
        if artist:
            metadata['artist'] = artist
        # Album
        album_keys = ['TALB', 'album', '\xa9alb', 'ALBUM']
        album = _get_tag(album_keys)
        if album:
            metadata['album'] = album

    return metadata