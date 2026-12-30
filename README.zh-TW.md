# agent-skills

<p>
  <a href="README.zh-TW.md"><img src="https://flagcdn.com/24x18/tw.png" width="24" height="18" alt="Taiwan"> <b>繁體中文</b></a> &nbsp;·&nbsp;
  <a href="README.md"><img src="https://flagcdn.com/24x18/us.png" width="24" height="18" alt="United States"> English</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="https://flagcdn.com/24x18/jp.png" width="24" height="18" alt="Japan"> 日本語</a>
</p>

給 AI agent 用的 skill，採用開放的 `SKILL.md` 格式。

| Skill | 用途 |
|---|---|
| [apple-music-playlist](skills/apple-music-playlist/) | 找出某位歌手、某款遊戲或某部作品的所有音樂，把 Apple Music 歌單缺的歌補齊，再另建一張依發行日排序的歌單 |
| [simready-assets](skills/simready-assets/) | 用中文或英文搜尋 NVIDIA 約 3,300 個免費 3D 模型，只下載你選的那個，並轉成 GLB、FBX、OBJ、STL 或 USDZ |

## 安裝

**Claude Code**

```
/plugin marketplace add CloudcatSu/agent-skills
/plugin install apple-music-playlist@cloudcat-skills
/plugin install simready-assets@cloudcat-skills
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

## simready-assets

**需要準備**

- Python 3.9 以上
- 要轉檔：[Blender](https://www.blender.org/download/) 4.2 以上（Mac 可用 `brew install --cask blender` 安裝）。沒有 Blender 也能搜尋，並下載原始的 USD 檔。

**使用前請知道**

- 模型來自 [NVIDIA SimReady Assets](https://huggingface.co/datasets/nvidia/simready-assets)，授權是 CC-BY-4.0：任何專案都能用，商用也可以，但要標註出處是 NVIDIA。
- 整個資料集約 500 GB，所以一次只下載一個模型，並跳過縮圖和重複的貼圖。
- 清單（`data/catalog.csv`）有英文和繁體中文名稱，以及中英文別名，搜「保桿」或「bumper」都找得到。
- 轉出來的是靜態模型。物理和關節設定只保留在原始 USD 檔裡。
- 這不是 NVIDIA 的產品。
- NVIDIA 加了新模型時要重建清單，作法見 [maintenance/simready-assets](maintenance/simready-assets/)（英文）。

## 授權

[MIT](LICENSE)
