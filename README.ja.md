# agent-skills

<p>
  <a href="README.zh-TW.md"><img src="https://flagcdn.com/24x18/tw.png" width="24" height="18" alt="Taiwan"> 繁體中文</a> &nbsp;·&nbsp;
  <a href="README.md"><img src="https://flagcdn.com/24x18/us.png" width="24" height="18" alt="United States"> English</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="https://flagcdn.com/24x18/jp.png" width="24" height="18" alt="Japan"> <b>日本語</b></a>
</p>

AI エージェント向けのスキル集です。オープンな `SKILL.md` 形式で書かれています。

| スキル | できること |
|---|---|
| [apple-music-playlist](skills/apple-music-playlist/) | アーティスト、ゲーム、作品の楽曲をすべて探し、Apple Music のプレイリストに足りない曲を追加して、発売日順に並べたコピーを作ります |
| [simready-assets](skills/simready-assets/) | NVIDIA の無料 3D モデル約 3,300 点を英語か中国語で検索し、選んだモデルだけをダウンロードして、GLB、FBX、OBJ、STL、USDZ に変換します |

## インストール

**Claude Code**

```
/plugin marketplace add CloudcatSu/agent-skills
/plugin install apple-music-playlist@cloudcat-skills
/plugin install simready-assets@cloudcat-skills
```

**ほかのエージェント、または手動で：** `skills/` にあるスキルのフォルダーを、エージェントのスキル用フォルダーにコピーしてください。Claude Code の場合は `~/.claude/skills/` です。

あとは普段の言葉で頼むだけです。例：「このゲームの曲で足りないものを全部プレイリストに追加して、発売日順に並べて。」

## apple-music-playlist

**必要なもの**

- Python 3.9 以降
- 曲の追加：Apple Music のサブスクリプションと、サインイン済みのブラウザーを操作できるエージェント（例：Claude in Chrome）
- 並べ替え：「ミュージック」アプリが入った Mac

**ご注意**

- macOS 上の Claude Code で動作を確認しています。ほかのエージェントでも動くはずですが、未確認です。
- Apple の製品ではありません。Apple Music のウェブサイトを操作して動くため、サイトが変わると動かなくなることがあります。
- Apple が短時間の大量編集をブロックするため、わざとゆっくり動きます。
- 並べ替えは新しいプレイリストを作ります。元のプレイリストは変更しません。

## simready-assets

**必要なもの**

- Python 3.9 以降
- 変換：[Blender](https://www.blender.org/download/) 4.2 以降（Mac では `brew install --cask blender`）。Blender がなくても、検索と元の USD ファイルのダウンロードはできます。

**ご注意**

- モデルは [NVIDIA SimReady Assets](https://huggingface.co/datasets/nvidia/simready-assets) のもので、ライセンスは CC-BY-4.0 です。商用を含むどんなプロジェクトにも使えますが、NVIDIA のクレジット表記が必要です。
- データセット全体は約 500 GB あるため、モデルは 1 点ずつダウンロードし、サムネイルと重複したテクスチャは省きます。
- カタログ（`data/catalog.csv`）には英語と繁体字中国語の名前と別名があります。日本語の名前はまだないため、英語で検索してください（「wrench」「traffic cone」など）。
- 変換したファイルは動かない静的なモデルです。物理演算やジョイントの設定は元の USD にだけ残ります。
- NVIDIA の製品ではありません。
- NVIDIA がモデルを追加したときのカタログの更新方法は [maintenance/simready-assets](maintenance/simready-assets/)（英語）にあります。

## ライセンス

[MIT](LICENSE)
