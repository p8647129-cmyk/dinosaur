# WIKIDINO — 恐竜Wikipedia全自動サイト（ワンクリック公開）

**あなたがやることは、GitHubにこのフォルダをアップするだけ。**  
GitHub Actions が自動で Wikipedia から恐竜記事を収集→静的ページ生成→**GitHub Pages**に公開します。

## 手順（超かんたん）
1. GitHubでリポジトリを新規作成（Public推奨）
2. この一式をアップロード（またはZIP解凍→`git push`）
3. リポジトリの **Settings → Pages → Build and deployment** で「**GitHub Actions**」を選択
4. Actionsタブで `Build & Deploy WIKIDINO` が走るのを確認 → 1～2分で公開URLが出ます 🎉

## 仕組み
- `.github/workflows/build.yml` がトリガーされ、`build.py` を実行
- 収集対象：`config.json` の `seed_categories` から MediaWiki API で**恐竜カテゴリ**をクロール（最大 `max_pages`）
- 収集したページタイトルをもとに本文HTMLを取得し、**CC BY-SA 4.0 準拠の帰属情報**を自動挿入
- `pages/` にHTMLを書き出し、トップ (`index.html`) と `attribution.html` から一覧表示
- `search_index.json` を生成し、クライアントサイド検索に対応

## 重要（ライセンス）
- 本文は **Wikipedia（CC BY-SA 4.0）** からの再配布です。
- **画像はページごとにライセンスが異なります。** 自動ダウンロードは無効。掲載する場合は**各画像の作者・ライセンス・リンク**を明記してください。
- 改変を行った場合はページ下部の「改変：あり」に変更されます。

## 設定変更
- `config.json` を編集：
  - `language`: `"ja"` または `"en"`
  - `seed_categories`: クロール起点カテゴリ（Wikipediaの**カテゴリ名**）
  - `max_depth`: カテゴリの再帰深さ
  - `max_pages`: 上限ページ数
  - `blacklist_prefixes`: 除外する接頭辞（"Category:", "Template:" など）

## 画像を自動で扱いたい場合（上級者向け）
- `build.py` 内の `DOWNLOAD_IMAGES` を `true` にすると試験的にローカル保存します（**各ファイルのライセンス遵守が必要**）。
- 自動クレジット組み込みを追加したい場合は相談してください（Commons APIで作者・ライセンスを取得し、キャプション下に明記します）。
