# Xwitter

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | xwitter |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:25 JST） |
| Flag | `⟦answer:alpacahack-daily/xwitter.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | xss, go, template-literal, uuid, admin-bot |
| 問題URL | https://alpacahack.com/daily/challenges/xwitter |
| METIS run | `12d08d64c7bd426181e0114092b6bf33` |

## 概要

Go の xweet 表示ページで、ID が text/template で JS の template literal にそのまま入る。38文字 UUID 形式で末尾に \ を付けて literal を閉じさせず、本文のバッククォートからスクリプトを注入した。bot の FLAG cookie は外部に送らず、アプリ自身の Like 数にビット単位で書き出して読んだ。

## 解析

view.html は text/template で {{.Content}} を JS の "..." 内に出力。html.EscapeString は < > & ' " のみ変換し、\ と ` は無変換。ただし " を使えず単独では文字列を抜けられない。一方 {{.ID}} は fetch のテンプレートリテラル内に生で出力され、uuid.Parse は長さ 38 のとき先頭 1 文字を捨て末尾も検証しないため /view/{ + uuid + \ が通る。末尾の \ が閉じバッククォートをエスケープし、リテラルが後続スクリプトを飲み込んで Content 内のバッククォートで終了する。Cookie は HttpOnly でなく外部送信不可のため、like カウンタ(公開で読める)を出力チャネルにする。

## 解法

1. /view/%7B<uuid>%5C を使う。uuid.Parse は38文字形式の先頭と末尾を検査しないので有効な ID になり、テンプレートの fetch(`/${action}/{{.ID}}`) で末尾の \ が閉じのバッククォートをエスケープする。
2. 本文は `);}CODE;(function(){// とする。最初のバッククォートで文字列を閉じ、`);}` で fetch 呼び出しと click() 関数を閉じるので、CODE はトップレベルで実行される（最初に click() の中に置いてしまい、実行されなかった）。html.EscapeString が < > & ' " を変換するため、CODE ではこれらを使わない（>> や && も不可。Math.floor(v/2**b)%2 や Math.min を使う）。
3. 外部の受信サーバーは使わず、アプリ自身の Like 数を書き出し先にした。cookie の文字ごとに7個の xweet を用意し、bot がビット b が立っているときだけ /like/<slot> を1回 POST する。bot がページにいるのは5秒だけで、最初の 4ビット×Like 回数の方式では前半20文字しか間に合わなかったので、1ビット1回の方式にして21文字目から取り直した。
4. 公開の /view/<slot> の Likes を読んで文字に戻す。

## 使用したスクリプト

- [xwitter-solver.py](files/xwitter/xwitter-solver.py)

## 学び・再利用できる手法

- uuid.Parse は 38/45 文字形式で区切り文字を検証しない
- エスケープ関数が扱わない文字(\ と `)の組み合わせで複数注入点を連結する
- 外部送信不可の場合、アプリ内の公開カウンタを exfil チャネルにする

- **複数注入点でテンプレートリテラルを跨いで JS 文字列を抜ける**（web）: 一方の注入点で末尾の \ により閉じバッククォートを無効化し、後続コードを飲み込ませて他方の注入点のバッククォートで終了させる。
  - 適用条件: JS 内に生で埋め込まれる 2 つの値があり、片方が \ と ` を通す
- **uuid.Parse の緩い形式を使った任意文字注入**（web）: 長さ 38 の入力は先頭と末尾の 1 文字が検証されず、パスパラメータ経由で任意文字を挿入できる。
  - 適用条件: Go google/uuid で Parse 後も元文字列をそのまま出力に使っている
- **外部受信なしで XSS の結果をアプリ内のカウンタにビット単位で書き出す**（web）: bot の cookie などを外部へ送れない場合、アプリに誰でも増やせて誰でも読めるカウンタ（Like 数など）があれば、それを書き出し先にする。秘密の各ビットに1つずつカウンタを割り当て、ビットが立っているときだけ1回増やす。bot の滞在時間が短いときは、値そのものを回数で表すより送信数が少なく済む。
  - 適用条件: XSS が bot の文脈で動く。外部への送信が禁止または不可能。アプリに公開で読み書きできる状態（カウンタ、投稿など）がある

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 23:25 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 23:25 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,905 | `d7bd6702115353aa065b5bab56d54e6230a33754ac965586685084c477494336` |
| 01-00-xwitter.tar.gz | 25,050 | `201b29196264d18859ac65253fae493b29ef4065f6777feb686d958aef3d5979` |

<sub>METIS writeup — 更新: 2026-11-23 23:25 JST</sub>
