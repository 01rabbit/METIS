# Alpaca Rangers 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | alpaca-rangers-2 |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 10:00 JST） |
| Flag | `⟦answer:alpacahack-daily/alpaca-rangers-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, path-traversal, flask, filter-bypass |
| 問題URL | https://alpacahack.com/daily/challenges/alpaca-rangers-2 |
| METIS run | `b7bbe32bb99740609957302fe4873f6c` |

## 概要

Flask アプリの /member エンドポイントが画像パスを受け取り "./images/"+path を開く。"../" を str.replace で1回だけ除去する不完全なサニタイズを "....//" で回避し、/flag.txt を読み出した。

## 解析

app.py の /member は img パラメータから "../" を replace で1パス除去してから "./images/" と連結して open する。replace は再帰的でないため "....//" は除去後に "../" へ戻る。Dockerfile では WORKDIR /app、flag は /flag.txt に配置。レスポンスは image/png として返るが本文にファイル内容がそのまま入る。

## 解法

GET /member?img=....//....//flag.txt を1回送るだけ。除去後のパスは ./images/../../flag.txt となり /flag.txt に解決される。

```python
print(urllib.request.urlopen(b+"/member?img=....//....//flag.txt").read().decode())
```

## 使用したスクリプト

- [alpaca-rangers-2-solver.py](files/alpaca-range/alpaca-rangers-2-solver.py)

## 学び・再利用できる手法

- 1回だけの文字列置換によるパストラバーサル対策は "....//" のような重ね書きで破れる。
- Content-Type が画像でも本文を生で確認する。

- **非再帰的な "../" 除去フィルタの重ね書きによる回避**（web）: "../" を一度だけ置換除去するフィルタに対し "....//" を送ると、除去後に "../" が再生成されディレクトリトラバーサルが成立する。
  - 適用条件: パス文字列から "../" を str.replace などで1パスだけ除去し、その後ベースディレクトリと連結してファイルを開く実装。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 10:00 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 10:00 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,009 | `e7cd7788d971cc9f4cf8b3eb864d04d3cf4d278718cd4e15534bdae06d833bdc` |
| 01-00-alpaca-rangers-2.tar.gz | 2,519,206 | `09a6d5a6a8e61dd43ce7e6c6268d89a437e081e1d379759bcdd6a5c0d6619bbd` |
| .metis-web/1cf8e4641eb144fabfdbff39521e3a11.bin | 39 | `1205cc756bc41262ac5dd7b807f7df42cca9b65a7c7d9319598f9bd9e60372ed` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
