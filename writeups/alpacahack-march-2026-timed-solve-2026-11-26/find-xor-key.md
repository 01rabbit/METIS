# find-xor-key

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | find-xor-key |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:15 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/find-xor-key.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, xor, known-plaintext |
| 問題URL | https://alpacahack.com/daily/challenges/find-xor-key |
| METIS run | `8b41df49b9184ff89c8487916458e1af` |

## 概要

英字7文字の繰り返し鍵で flag を XOR している。flag の先頭が既知の Alpaca{ で鍵長と同じ7バイトなので、鍵全体を復元して全文を復号した。

## 解析

prob.py は string.ascii_letters から7文字の鍵を作り、cycle(key) で flag と XOR した hex を output.txt に書く。暗号文は39バイト。assert により flag は b'Alpaca{' で始まる。

## 解法

暗号文の先頭7バイトと b'⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/find-xor-key.md:solution#1⟧ で終わる可読な flag になった（fxk-solver/solve.py）。オフラインで完結したので、Daybreak は候補の提出だけを行った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve.py](files/find-xor-key/solve.py)

## 学び・再利用できる手法

繰り返し鍵の XOR で、既知の平文接頭辞が鍵長以上あれば鍵をそのまま復元できる。復元した鍵が生成条件（文字種）を満たすかで検算できる。

- **既知の flag 接頭辞から繰り返し XOR 鍵を復元する**（crypto）: 暗号文の先頭と既知の平文接頭辞を XOR すると鍵の先頭が出る。接頭辞が鍵長以上なら鍵全体が決まり、残りを復号できる。
  - 適用条件: 短い鍵を繰り返す XOR で、flag 形式などから平文の先頭が分かり、その長さが鍵長以上の場合。

## 参考

- https://alpacahack.com/daily/challenges/find-xor-key

## METISの記録

- 期間: 2026-11-26 17:05 JST 〜 2026-11-26 17:15 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:15 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,236 | `3d2744610d41192496cb8a49ed6583b9affb3c40d1103b57725825b11d9b96ab` |
| 01-00-find-xor-key.tar.gz | 508 | `f5ac9f41b91190c61c0c965719bad1499c58dec1bb764a67ff917a0aa3151a82` |

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
