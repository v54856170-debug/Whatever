# Subaru x Shaula

A 27.6 s edit, 1920x1080, 60 pictures a second, cut to the beat of the user's song.
All footage and art come from the clip and picture packs the user supplied; they are not in this folder.

- Re:ZERO official stills and poster, light novel art by Shinichirou Otsuka
- moving clips from an edit by @gullijayo (only the parts without text), with in-between pictures made with RIFE 4.7

`edit.py` holds the 17 shots and one camera that runs through all of them (`MOVE`): the old shot speeds up into a cut, the new one brakes.
Fast pictures are exposed several times (`busy`), so the blur fits the speed. The animation kit (`fx.py`, `kit.py`) is in `../starsign`.

`look.py` turns the still pictures into shots:

- `lids`, `eyes`: blinks. Only the upper lid moves; it falls faster and faster and opens softly. The lid takes its colour from the skin around the eye.
- `deep`, `lit`, `fig`: light. A depth picture gives every figure a shaded side and a bright edge on the side of the light.
- `Rig3.near`, `focus`: depth. Near parts follow the camera more, and only one distance is sharp.
- `impact`: black and white, negative, white, seven pictures in all, once, on the hit at 21.43 s.
- `grade`, `haze`: each scene has its own colours (`LOOK` in `edit.py`), and they flow into each other.
- `Leaves`, `bokeh`: petals close to the lens and lights far behind.

What the techniques follow (guides for edits from still pictures, "seishiga MAD"): blinks, drawn shadows, impact frames and camera finishing from zuariya.com;
layers in depth, camera, focus and a light glow over everything from sanze-echo.com (lessons 008, 011, 012, 106); splitting a picture into parts from creator-blog.jp.

`AS=PICTURES FD=FONTS python edit.py OUT 0 1655 1` (`U=.5` for a half-size preview).
