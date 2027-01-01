# Alice in the Minecraft village

A short film (10 seconds, 1920x1080, 60 a second): Alice dances and hops through a village (in the close shots the camera goes along in front of her) in which everybody else is just walking. mini carries an open chest full of honey bottles down the street the whole time. Alice bumps into octo in the middle of a hop and dances on as if nothing had happened; octo comes up behind her with a diamond sword, and the film stops in the middle of the strike.

The dance and the players are those of `../furina` and `../tavern` (unchanged).

| file | what it does |
| --- | --- |
| `story.py` | what happens and when: the hops, the bump on the beat, who walks where, octo and the sword |
| `village.py` | the village from blocks: houses, church tower, well, wheat field, trees; villagers, iron golem, chest with honey bottles, diamond sword |
| `draw.py` | draws the pictures with Blender (`alice`, `back`, `street`, `plate`) |
| `cut.py` | puts pictures and song together |

The textures of the game belong to Mojang and are not in this repository. Take them from the npm package `minecraft-assets` (1.19.0) and link `minecraft-assets/data/1.21.11` as `mc` in this folder, or set `MC`.
