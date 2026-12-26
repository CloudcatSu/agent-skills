# agent-skills

[台灣繁體中文](README.zh-TW.md)

Skills for AI agents, in the open `SKILL.md` format.

| Skill | What it does |
|---|---|
| [apple-music-playlist](skills/apple-music-playlist/) | Finds every release of an artist, game or series, adds what is missing from your Apple Music playlist, and makes a copy sorted by release date |

## Install

**Claude Code**

```
/plugin marketplace add CloudcatSu/agent-skills
/plugin install apple-music-playlist@cloudcat-skills
```

**Other agents, or by hand:** copy the folder of the skill from `skills/` to your agent's skills folder. For Claude Code that is `~/.claude/skills/`.

Then ask in your own words, for example: "Add all missing songs from this game to my playlist, then sort it by release date."

## apple-music-playlist

**You need**

- Python 3.9 or later
- To add songs: an Apple Music subscription, and an agent that can use the browser where you are signed in (for example Claude in Chrome)
- To sort: a Mac with the Music app

**Good to know**

- Tested with Claude Code on macOS. Other agents should work, but have not been tested.
- This is not an Apple product. It clicks through the Apple Music website, so it can stop working when Apple changes the site.
- It works slowly on purpose, because Apple blocks fast bulk edits.
- Sorting creates a new playlist. The original is not changed.

## License

[MIT](LICENSE)
