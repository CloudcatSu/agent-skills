# agent-skills

[English](README.md)

給 AI agent 用的 skill，採用開放的 `SKILL.md` 格式。

| Skill | 用途 |
|---|---|
| [apple-music-playlist](skills/apple-music-playlist/) | 找出某位歌手、某款遊戲或某部作品的所有音樂，把 Apple Music 歌單缺的歌補齊，再另建一張依發行日排序的歌單 |

## 安裝

**Claude Code**

```
/plugin marketplace add CloudcatSu/agent-skills
/plugin install apple-music-playlist@cloudcat-skills
```

**其他 agent 或手動安裝：** 把 `skills/` 裡的 skill 資料夾，複製到你的 agent 放 skill 的位置。Claude Code 是 `~/.claude/skills/`。

裝好後直接用講的就行，例如：「把這款遊戲缺的歌都加進我的歌單，再依發行日排序。」

## apple-music-playlist

**需要準備**

- Python 3.9 以上
- 要加歌：Apple Music 訂閱，以及能操作「你已登入的瀏覽器」的 agent（例如 Claude in Chrome）
- 要排序：Mac 與內建的「音樂」App

**使用前請知道**

- 在 macOS 的 Claude Code 上實測過。其他 agent 理論上可用，但還沒測過。
- 這不是 Apple 的產品。加歌是靠操作 Apple Music 網頁，Apple 改版後可能會失效。
- 速度是刻意放慢的，因為操作太快會被 Apple 擋下來。
- 排序會另建一張新歌單，不會更動原本的。

## 授權

[MIT](LICENSE)
