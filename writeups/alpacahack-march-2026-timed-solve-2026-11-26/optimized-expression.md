# optimized-expression

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | optimized-expression |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:15 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/optimized-expression.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, compiler-optimization, division |
| 問題URL | https://alpacahack.com/daily/challenges/optimized-expression |
| METIS run | `b2ef487afa8d4dd5bc65734b91882f47` |

## 概要

34文字の flag チェッカーが、各文字 x の x/5 と x%7 をコンパイラ最適化後の乗算とシフトの形で計算して表と比べている。各位置で印字可能文字を総当たりすると候補はちょうど1つずつに決まり、flag が得られた。

## 解析

chal.c の is_correct は strlen == 34 を要求し、各文字 x（uint8）について y = (x*3435973837)>>34 と、t = (x*613566757)>>32、z = x - ((((x-t)>>1)+t)>>2)*7 を計算して table[i] = {y, z} と比べる。3435973837 は ceil(2^34/5) なので y = x/5 になる。z は7除算の定型で、((x-t)>>1)+t)>>2 = x/7 なので z = x%7 になる。x/5 で x は連続する5値に絞られ、連続5値の mod 7 はすべて異なるので x は一意に決まる。

## 解法

式の言い換えで誤らないよう、元の式をそのまま Python で評価し、各位置で印字可能 ASCII の33〜126を総当たりした。34位置すべてで候補はちょうど1つだった。オフラインで確定したので、Daybreak は候補の提出だけを行った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 学び・再利用できる手法

定数除算のマジックナンバー（ceil(2^k/d)）を見たら除算に戻して読む。7のように補正が要る除数では (x-t)>>1)+t の形になる。読み替えに自信がなければ、元の式をそのまま評価して総当たりすれば間違えない。

- **乗算とシフトに最適化された定数除算を読み戻す**（rev）: x*M>>k で M が ceil(2^k/d) に近ければ x/d。2^32 に収まらない除数では t を足して1ビットずらす補正形になる。商と剰余を両方比べているなら、文字ごとに総当たりで一意に戻せる。
  - 適用条件: 文字単位のチェッカーで、比較対象が最適化後の除算・剰余の式になっている場合。式をそのまま評価して総当たりすると言い換えの誤りを避けられる。

## 参考

- https://alpacahack.com/daily/challenges/optimized-expression

## METISの記録

- 期間: 2026-11-26 17:08 JST 〜 2026-11-26 17:15 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×5）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:15 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,658 | `90ac4786dc7121d541a3ac3f5b4c7bee6c16f4c740fcd67edfbd874e959c75ef` |
| 01-00-optimized-expression.tar.gz | 3,402 | `7288cdc536984375e41e9134f32f5fe7742475195cc1fafec771ef7e22767737` |
| .metis-derived/b69e2b1bd0c24032a36b42432304539d.bin | 20,480 | `c63aff836af8d4776741d73ed3b6050d4b63753147bb5bc501e73df4050af324` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
