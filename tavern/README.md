# The dance in a Minecraft hall

The same dance poses, camera and cuts as `../furina`, moved to a Minecraft place: a big hall whose gate opens to a village. The gate is as large and as far away as in the clip. She leaves in real hops: between two deep drops of the dance she pushes off, flies on in an arc and lands in the next drop, and every hop is longer than the one before (`way` in `draw.py`). The friends stand at the sides, turned towards her, and their heads follow her. Everybody has the face of their own skin (painted eyes, nothing added), Alice wears her usual skin. Result: `../alice-tavern.mp4` (1920x1080, 60 pictures a second, 34.25 s).

| file | what it does |
|---|---|
| `cast.py` | the players with their own skins; paints starsee36 (a Roblox avatar) as a Minecraft skin with the avatar's eyes and glasses |
| `place.py` | the place, built from blocks: hall, gate, wall of the close shot, meadow, trees, village houses, sky |
| `draw.py` | draws Alice in the close shot, what is behind her, and the hall; the way she leaves and the friends are here too |
| `movie.py` | puts everything together with the song |

The block textures are Minecraft's own and belong to Mojang, so they are not in this repository. They come from the npm package `minecraft-assets` 1.19.0 (version 1.21.11); `MC` has to point to its folder `data/1.21.11`.

    python cast.py
    python draw.py back OUT/K 0 117 1 1280 720 6
    python draw.py alice OUT/A 0 117 1 1920 1080 7
    python draw.py hall OUT/B 0 139 1 1920 1080 6
    python movie.py OUT ../alice-tavern.mp4 song.m4a
