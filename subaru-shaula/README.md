# Subaru x Shaula

A 27.6 s edit, 1920x1080, 60 pictures a second, cut to the beat of the user's song.
All footage and art come from the clip and picture packs the user supplied; they are not in this folder.

- Re:ZERO official stills and poster, light novel art by Shinichirou Otsuka
- moving clips from an edit by @gullijayo (only the parts without text), with in-between pictures made with RIFE 4.7

`edit.py` holds the 17 shots and one camera that runs through all of them (`MOVE`): the old shot speeds up into a cut, the new one brakes.
Fast pictures are exposed several times (`busy`), so the blur fits the speed. The animation kit (`fx.py`, `kit.py`) is in `../starsign`.
`AS=PICTURES FD=FONTS python edit.py OUT 0 1655 1` (`U=.5` for a half-size preview).
