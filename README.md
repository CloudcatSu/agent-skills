# agent-skills

<p>
  <a href="README.zh-TW.md"><img src="https://flagcdn.com/24x18/tw.png" width="24" height="18" alt="Taiwan"> 繁體中文</a> &nbsp;·&nbsp;
  <a href="README.md"><img src="https://flagcdn.com/24x18/us.png" width="24" height="18" alt="United States"> <b>English</b></a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="https://flagcdn.com/24x18/jp.png" width="24" height="18" alt="Japan"> 日本語</a>
</p>

Skills for AI agents, in the open `SKILL.md` format.

| Skill | What it does |
|---|---|
| [apple-music-playlist](skills/apple-music-playlist/) | Finds every release of an artist, game or series, adds what is missing from your Apple Music playlist, and makes a copy sorted by release date |
| [simready-assets](skills/simready-assets/) | Searches about 3,300 free NVIDIA 3D models in English or Chinese, downloads only the one you pick, and converts it to GLB, FBX, OBJ, STL or USDZ |

## Install

**Claude Code**

```
/plugin marketplace add CloudcatSu/agent-skills
/plugin install apple-music-playlist@cloudcat-skills
/plugin install simready-assets@cloudcat-skills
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

## simready-assets

**You need**

- Python 3.9 or later
- To convert: [Blender](https://www.blender.org/download/) 4.2 or later (on a Mac: `brew install --cask blender`). Without Blender you can still search and download the original USD files.

**Good to know**

- The models come from [NVIDIA SimReady Assets](https://huggingface.co/datasets/nvidia/simready-assets) under CC-BY-4.0. You may use them in any project, also commercial, but you must credit NVIDIA.
- The whole dataset is about 500 GB, so the skill downloads one model at a time and skips thumbnails and duplicate textures.
- The catalogue (`data/catalog.csv`) has English and Traditional Chinese names, and aliases in both languages, so you can search for 保桿 or bumper.
- Converted files are static models. Physics and joints stay only in the original USD.
- This is not an NVIDIA product.
- To rebuild the catalogue when NVIDIA adds models, see [maintenance/simready-assets](maintenance/simready-assets/).

## License

[MIT](LICENSE)
