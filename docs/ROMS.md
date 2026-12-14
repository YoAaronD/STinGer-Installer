# ROMs for STinGer's games

STinGer's full install brings exactly the ROM zips its games use, pointing at the same files
Update All's Arcade ROMs (zakk4223/ArcadeROMsDB_MiSTer) and Ongo use: about 2.2 GB, or 1.3 GB
without the CV1000 games. This is how far that gets you, game by game; the `roms_from` column
says which source each game's ROMs come from. Opt out with `!stgroms` in STinGer's filter line.
Full list: [`roms.csv`](roms.csv). Regenerated with every database build.

| Status | Games | Meaning |
| --- | --- | --- |
| covered | 389 | Everything it needs comes with STinGer's ROM list |
| parent only | 119 | Only the parent set is there (typical for Japanese versions). Works: the zips are merged sets, so the clone's files are inside (tested with 1941 Japan) |
| partial | 46 | Some files are there, but not the game's own zip |
| missing | 6 | Neither source has it: supply the zips yourself |
| no zip listed | 10 | The MRA names no zip (homebrew or built-in) |

Covered games by where their ROMs come from: Arcade ROMs DB 244, Ongo 134, decoryah 9, both 2.

## By source

| Source | covered | parent only | partial | missing | no zip listed |
| --- | --- | --- | --- | --- | --- |
| blackwine | 2 | 0 | 0 | 0 | 0 |
| coinop | 9 | 2 | 3 | 0 | 0 |
| decoryah | 9 | 4 | 1 | 0 | 0 |
| distribution | 207 | 51 | 19 | 6 | 10 |
| jlrh | 6 | 0 | 0 | 0 | 0 |
| jotego | 27 | 23 | 15 | 0 | 0 |
| kuze | 3 | 5 | 0 | 0 | 0 |
| ongo | 113 | 26 | 7 | 0 | 0 |
| shmupfan | 10 | 6 | 1 | 0 | 0 |
| slopcore | 3 | 2 | 0 | 0 | 0 |

## Zips to supply yourself

For games marked partial or missing. Put them in `games/mame/` on the SD card.
The number is how many STinGer games use that zip.

- `jtbeta.zip` (2)
- `ktiger.zip` (2)
- `rayforce.zip` (2)
- `/hbmame/dkong.zip` (1)
- `/sound/carnival.zip` (1)
- `/sound/journey.zip` (1)
- `/sound/pulsar.zip` (1)
- `arkanoidj.zip` (1)
- `arkatayt.zip` (1)
- `bnjm.zip` (1)
- `bronx.zip` (1)
- `buraiken.zip` (1)
- `cfishing.zip` (1)
- `chamburger.zip` (1)
- `crazycop.zip` (1)
- `csweetht.zip` (1)
- `daisenpu.zip` (1)
- `ddonpachj.zip` (1)
- `ddpdojb.zip` (1)
- `ddpdojblk.zip` (1)
- `detatwin.zip` (1)
- `devilfsg.zip` (1)
- `dfeveron.zip` (1)
- `excthour.zip` (1)
- `flkatcka.zip` (1)
- `froggers2.zip` (1)
- `futari10.zip` (1)
- `futariblj.zip` (1)
- `gangonta.zip` (1)
- `garuka.zip` (1)
- `gmahou.zip` (1)
- `gunball.zip` (1)
- `hishouza.zip` (1)
- `hoccer.zip` (1)
- `hopprobo.zip` (1)
- `karatedo.zip` (1)
- `karatevs.zip` (1)
- `labyrunr.zip` (1)
- `makyosen.zip` (1)
- `moegonta.zip` (1)
- `popflamn.zip` (1)
- `ringking.zip` (1)
- `rushcrsh.zip` (1)
- `samesame2.zip` (1)
- `sbagman2.zip` (1)
- `scrambles.zip` (1)
- `sncwgltd.zip` (1)
- `sngkace.zip` (1)
- `springer.zip` (1)
- `trigon.zip` (1)
- `wanted.zip` (1)
