# fivem-mlo-workflow

MLO interiors for FiveM / GTA V Enhanced from code: the ytyp / ybn / placement ymap / _manifest.ymf set with every flag named, rooms, portals, entity sets, collision, cutting doors and windows into vanilla facades, an offline checker, Polymorph driven from scripts to view a resource in its street, an MLO's collision per room and a textured room-by-room walkthrough ([references/polymorph.md](references/polymorph.md)), and a symptom table.

It is packaged as a [Claude Code](https://claude.com/claude-code) skill: [SKILL.md](SKILL.md) is the full manual, and
it reads fine as a plain guide too.

## Install

```bash
git clone https://github.com/cuppacodes/fivem-mlo-workflow ~/.claude/skills/fivem-mlo-workflow
```

The skill folder must be named `fivem-mlo-workflow`.

## Companion skills

These skills point at each other by name; install the ones you need:

- [blender](https://github.com/cuppacodes/blender-skill)
- [fivem-prop-workflow](https://github.com/cuppacodes/fivem-prop-workflow)
- [fivem-vehicle-workflow](https://github.com/cuppacodes/fivem-vehicle-workflow)

Rockstar's way is the default: check a vanilla asset instead of guessing. Keep game dumps out of repos (they are
Rockstar's data).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
