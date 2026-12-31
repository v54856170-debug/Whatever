# Alice as Furina

A Minecraft remake of the Furina dance video: Alice dances in Furina's clothes, and mini, octo, lumpain and starsee36 watch in the hall and dance behind her in the close shots. Result: `../alice-furina.mp4` (1920x1080, 60 pictures a second, 34.25 s, the song of the original video).

| file | what it does |
|---|---|
| `skins.py` | paints the skins: Alice's clothes (her own face and hair stay) and starsee36 as a Minecraft skin made from the Roblox avatar |
| `paint.py` | paints the textures of the set: gate with crystal glass, floor, walls, star, sea and sky, curtain |
| `dance.py` | the dance: poses measured in the original picture by picture, played back with springs, so the body swings through and settles; arms turn around the joint |
| `rig.py` | Blender: blocky elbows and knees, feet that stay on the floor, hat, glasses, bow, coat tails that swing |
| `render.py` | Alice alone (close shot); fast pictures are drawn at several moments, which gives motion blur |
| `hall.py` | the hall with everybody in it, and the friends for the close shot |
| `film.py` | puts everything together: star wall with the camera drift of the original, light, glow, motes, opening bars, sound |

The original is one round of 4.28 s (close shot + hall) played eight times, so one round is drawn and used eight times; the friends change: one more joins behind Alice in each of the first four rounds, and in the hall they take turns between two dances.

    python skins.py; python paint.py                          # needs numpy, opencv, pillow
    python render.py alice A OUT/A 0 118 1 1920 1080 9        # needs bpy (Blender as a Python module)
    python hall.py OUT/octoxxxy octoxxxy 0 118 1 1920 1080 8  # and the other three friends
    python hall.py OUT/B0 0 0 140 1 1920 1080 6               # and OUT/B1 1
    python film.py OUT ../alice-furina.mp4 song.m4a
