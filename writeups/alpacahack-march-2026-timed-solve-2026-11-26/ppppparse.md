# ppppparse

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | ppppparse |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:25 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/ppppparse.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc, json, escape, filter-bypass |
| 問題URL | https://alpacahack.com/daily/challenges/ppppparse |
| METIS run | `01788d1b64ad4101848d06392c29fd67` |

## 概要

index.js は入力にバックスラッシュの2連続があると拒否し、JSON.parse を5回重ねた結果が文字列 "42" なら FLAG を返す。\u005c と \u0022 で多重にエスケープした1行を送り、生の入力にバックスラッシュの2連続を出さずに条件を満たした。

## 解析

検査は生の入力に対する includes で、バックスラッシュ2連続を見るだけ。デコード途中の文字列は検査されない。JSON の \u005c（\）と \u0022（"）を使えば、生入力にバックスラッシュ2連続を出さずに何段でもエンコードを重ねられる。

## 解法

ppppparse_gen.py は、\ を \u005c、" を \u0022 に置き換えて引用符で囲む enc() を '"42"' に4回適用する。5回目の JSON.parse で文字列 42 になる。生成した1行を ppppparse.in に保存した。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。flag が返った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [ppppparse_gen.py](files/ppppparse/ppppparse_gen.py)
- [ppppparse.in](files/ppppparse/ppppparse.in)
- [sendfile.py](files/ppppparse/sendfile.py)

## 学び・再利用できる手法

入力フィルタが生の文字列だけを見てデコード後を見ていなければ、別表現のエスケープ（\uXXXX）で回避できる。

- **JSON の \u エスケープで多重エンコードしつつ禁止文字列を避ける**（misc）: 各段で \ を \u005c、" を \u0022 に置き換えて引用符で囲むと、何回 parse を重ねても生入力にバックスラッシュの連続が現れない。
  - 適用条件: JSON.parse を複数回適用する処理で、生入力に対してだけ文字列の禁止検査を行っている場合。

## 参考

- https://alpacahack.com/daily/challenges/ppppparse

## METISの記録

- 期間: 2026-11-26 17:09 JST 〜 2026-11-26 17:25 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:25 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,892 | `10823643a658d0ca3d66c25f19c871f69f1db4bd6f47e000572b92fe441cdb2a` |
| 01-00-ppppparse.tar.gz | 732 | `b7132dbe71eaf56ad4b1ee344f4d71bfe77d649f8f553f1bc33b30b50392434a` |
| .metis-remote/a92955740f3643fea5a8dc3c95c10948.recv | 45 | `527d4d254a8b728d10a7201ca8995bfd15c36a1a6ac65b29743833dd28dabacd` |

### 接続先

- 34.170.146.252:21459

<sub>METIS writeup — 更新: 2026-11-26 18:07 JST</sub>
