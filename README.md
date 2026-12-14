# music-vibes

Small macOS scripts that sort an Apple Music library into "vibe" and tempo-based playlists (Upbeat, Chill, Walking Pad, Running, Wind Down, ...).

Tempo and audio-feature data comes from:

- **[GetSongBPM](https://getsongbpm.com)**: BPM, danceability and acousticness via the [GetSongBPM API](https://getsongbpm.com/api).
- **[Deezer API](https://developers.deezer.com/)**: BPM and loudness (gain).

## How it works

1. `scripts/export_library.js` exports track metadata from the Music app (JXA).
2. `scripts/deezer_bpm.py` and `scripts/getsongbpm_bpm.py` look up each song by artist and title.
3. `scripts/assign_vibes.py` maps artists to vibes; `scripts/tempo_rules.py` refines the playlists by tempo and energy.
4. `scripts/apply_to_music.js` writes BPM values and builds playlists in a "Vibes" folder.

Tracks are addressed by their persistent Music `id` (never by list position, which shifts while iCloud syncs).

Run JXA scripts with `osascript -l JavaScript <script>` from the folder holding the JSON data files.
