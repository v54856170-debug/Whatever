# Alice as Furina

A Minecraft remake of the Furina dance video: Alice dances in Furina's clothes, and mini, octo, lumpain and starsee36 stand in the hall and watch, where the clip has its watchers. Nothing is added to what the clip shows. Result: `../alice-furina.mp4` (1920x1080, 60 pictures a second, 34.25 s, the song of the original video).

| file | what it does |
|---|---|
| `skins.py` | paints the skins: Alice's clothes (her own face and hair stay) and starsee36 as a Minecraft skin made from the Roblox avatar |
| `paint.py` | paints the textures of the set: gate with crystal glass, floor, walls, star, sea and sky |
| `dance.py` | the dance: hips, belt, head, shoulders, elbows, hands, knees and feet read off the original picture by picture; Alice is fitted to it so that her head and hips are in the same place, and between the pictures there are only smooth in-betweens |
| `rig.py` | Blender: blocky elbows and knees, feet that stay on the floor, hat, glasses, bow, coat tails that swing |
| `render.py` | Alice alone (close shot); fast pictures are drawn at several moments, which gives motion blur |
| `hall.py` | the hall with everybody in it, and the figure with the robe in front |
| `film.py` | puts everything together: star wall with the camera drift of the original, light, glow, motes, opening bars, sound |

The original is one round of 4.28 s (close shot + hall) played eight times, so one round is drawn and used eight times here as well.

    python skins.py; python paint.py                          # needs numpy, opencv, pillow
    python render.py alice A OUT/A 0 117 1 1920 1080 7        # needs bpy (Blender as a Python module)
    python hall.py OUT/B 0 139 1 1920 1080 6
    python film.py OUT ../alice-furina.mp4 song.m4a
