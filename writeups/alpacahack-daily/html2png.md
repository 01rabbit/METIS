# HTML2PNG

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | html2png |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 20:13 JST） |
| Flag | `⟦answer:alpacahack-daily/html2png.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, puppeteer, file-scheme, iframe, screenshot |
| 問題URL | https://alpacahack.com/daily/challenges/html2png |
| METIS run | `7d02c98cf95340d3a50bda5ff49542fb` |

## 概要

HTMLをfile://で開いてスクリーンショットするPuppeteerサービス。ページ内にiframeでfile:///を埋め込むとディレクトリ一覧がPNGに描画され、flagファイル名が分かる。次に同様にflagファイルを埋め込んで内容をPNGから読む。

## 解析

ユーザHTMLがfile://オリジンのChromiumで描画され、レスポンスはスクリーンショットPNG。JSでの読み取りはopaque originで不可だが、iframeによる視覚的な読み取りは可能。flagは/flag-<md5先頭8桁>.txtで推測不能なため一覧表示が必要。

## 解法

1) POST /png html=<iframe src="file:///" style="width:1000px;height:700px"> でルート一覧をPNG化しflag名を確認。2) iframe src=file:///flag-xxxxxxxx.txt で内容を描画して読む。レート制限は1分4回。

## 使用したスクリプト

- [html2png-solver.py](files/html2png/html2png-solver.py)

## 学び・再利用できる手法

- ヘッドレスブラウザのスクリーンショット系はiframeでfile://を描画させれば出力経由で読み出せる
- JSで読めなくても描画結果が返るなら十分

- **Screenshot service local file read via iframe**（web）: スクリーンショットを返すヘッドレスブラウザにfile:// iframeを埋め込み、ディレクトリ一覧やファイル内容を画像として取得する
  - 適用条件: ユーザHTMLがfile://で開かれ、画像が応答として返る

## METISの記録

- 期間: 2026-11-23 19:57 JST 〜 2026-11-23 20:13 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 20:13 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,837 | `c8f661e44225ac0c2c64ec35da2926fd3263ad38ad1c2e65b63c60733e4d127d` |
| 01-00-html2png.tar.gz | 22,107 | `b7624c88fb9ab553fc98b22c9ed34224aef137f51a3f7fdb267880406c1c9486` |

<sub>METIS writeup — 更新: 2026-11-23 20:13 JST</sub>
