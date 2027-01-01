# Alice in the Minecraft village

A short film (10 seconds, 1920x1080, 60 a second): Alice dances, hops down the street of a village while mini comes along with an open chest full of honey bottles, hops right into octo who was just walking by, octo draws a diamond sword, and the film stops in the middle of the strike.

The dance, the close shot and the players are those of `../furina` and `../tavern` (unchanged).

| file | what it does |
| --- | --- |
| `story.py` | what happens and when: the hops, the bump on the beat, who walks where, every pose after the bump |
| `village.py` | the village from blocks: houses, church tower, well, wheat field, trees; villagers, iron golem, chest with honey bottles, diamond sword |
| `draw.py` | draws the pictures with Blender (`alice`, `back`, `street`, `plate`) |
| `cut.py` | puts pictures and song together |

The textures of the game belong to Mojang and are not in this repository. Take them from the npm package `minecraft-assets` (1.19.0) and link `minecraft-assets/data/1.21.11` as `mc` in this folder, or set `MC`.
