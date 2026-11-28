# simple ROP

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | simple-rop |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:39 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/simple-rop.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rop, pie |
| 問題URL | https://alpacahack.com/daily/challenges/simple-rop |
| METIS run | `fc52b6f36a114ea6b275ca9203bb22ce` |

## 概要

gets によるスタックオーバーフロー。PIE だが win のアドレスが表示されるので、pop rdi/rsi/rdx ガジェットで 3 引数を設定して win を呼ぶ。

## 解法

72 バイトの詰め物の後に ret（整列用）, pop rdi, 引数 1, pop rsi, 引数 2, pop rdx, 引数 3, win を並べた。標準ライブラリだけのスクリプトを metis remote pipe で実行した。

## 学び・再利用できる手法

- **リークした関数アドレスから PIE の基点を求めて ROP を組む**（pwn）: 表示された win のアドレスからオフセットを引けば基点が分かり、同じバイナリのガジェットの絶対アドレスが求まる。
  - 適用条件: PIE で関数アドレスが表示され、gets などで戻り先を書き換えられる

## 参考

- https://alpacahack.com/daily/challenges/simple-rop

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 01:39 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:39 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,836 | `4588faf9ec2efbf8c14faf5984b987e62577d818e9ffcf9f7d336dc7df40fcca` |
| 01-00-simple-rop.tar.gz | 3,515 | `611b2d83b517b377b33fe98652cede52af85d0b7aa86645cf5e6912c107b0dbf` |
| .metis-remote/9cd6d8a567bd4469bc294ee941575921.recv | 271 | `f720dd858d4c94c0d751a086d5245cc8d9000d24ff4a421a38839b76f2afbd39` |

### 接続先

- 34.170.146.252:62612

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
