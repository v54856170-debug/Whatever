# Mizar & Alcor

A 27.6 s edit, 1920x1080, 30 pictures a second, cut to the beat of the song.
Mizar and Alcor are original characters, named after the double star in the handle of the Plough.

- `chars.js`  draws both characters as vector layers (`node chars.js OUTDIR`)
- `actor.py`  the puppets: head turn by sliding layers, eyes, blinking, hair and cloth on joints
- `fx.py`, `kit.py`  curves, warps, lines that draw themselves, particles, light, transitions
- `edit.py`  the 17 shots: `AS=OUTDIR FD=FONTDIR python edit.py PICTURES 0 827 1` (`U=.5` for a half-size preview)

Fonts (from @fontsource): Mrs Saint Delafield, Cormorant Garamond, Italiana.
