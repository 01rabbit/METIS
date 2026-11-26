# heuristic-ippon

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | heuristic-ippon |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:19 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/heuristic-ippon.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, scoring, unicode |
| 問題URL | https://alpacahack.com/daily/challenges/heuristic-ippon |
| METIS run | `929aac77915e408fbf2966de7cfde7c9` |

## 概要

お題への回答を4項目の加点で採点し、10点で IPPON と flag を出す。CTF 語、嫌な語、文らしい助詞を含み、長さ12〜13文字になる回答を組んで満点を取った。

## 解析

お題は「こんなCTFは嫌だ。どんなCTF？」。score() は CTF_WORDS（"CTF" など）を含むと+3、IYADA_WORDS（"Excel" など）を含むと+3、SENTENCE_WORDS（"が" "で" など）を含むと+2、len(ans) が12〜13なら+2 で、合計10点が満点になる。len は Python の文字数なので日本語1文字も1と数える。

## 解法

回答は「CTFがExcelで出題」の12文字で、CTF(+3)、Excel(+3)、が・で(+2)、長さ12(+2) で10点になる。UTF-8 で1行にした heuristic-ippon.in を用意した。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。IPPON の表示とともに flag が返った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [heuristic-ippon.in](files/heuristic-ip/heuristic-ippon.in)
- [sendfile.py](files/heuristic-ip/sendfile.py)

## 学び・再利用できる手法

採点ロジックが公開されているヒューリスティック判定は、全条件を同時に満たす最短の入力を組めばよい。長さ条件は言語の数え方（バイト数か文字数か）を確かめる。

- **公開された加点式の全条件を同時に満たす入力を組む**（misc）: 採点関数のキーワード群と長さ条件を一覧にし、それぞれから1語ずつ選んで長さの範囲に収まる文を作る。
  - 適用条件: キーワードの包含と長さだけで点数が決まり、ソースが配られている判定。多バイト文字の長さの数え方に注意する。

## 参考

- https://alpacahack.com/daily/challenges/heuristic-ippon

## METISの記録

- 期間: 2026-11-26 17:08 JST 〜 2026-11-26 17:19 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:19 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 395,771 | `99026671bc8692dd469c8887d1b1b42500deb513f37b74f73b70cd561e38f91b` |
| 01-00-server.py | 2,634 | `51b759b2fadbb90d9a2cebb70c0b3eb98cd3ad2b9c55b8bfdb1fcd87f9b462e2` |
| .metis-remote/4f734f6cb4f548268626817ef98da5f7.recv | 146 | `a9eb4136cc98620598a37163fd81d53a4b80b65cbb04c70a5ccfc877d6f7659e` |

### 接続先

- 34.170.146.252:50190

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
