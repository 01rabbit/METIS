# nc magic

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | nc-magic |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:45 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/nc-magic.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | tcp-half-close |
| 問題URL | https://alpacahack.com/daily/challenges/nc-magic |
| METIS run | `038441a9d5274111a0765f00097dca96` |

## 概要

サーバーは readline() の結果を改行なしの秘密の値と比較する。改行を送らずに送信側だけを閉じ（半閉じ）、EOF で readline を返させる。

## 解法

最初のメッセージの 32 桁の値を改行なしで送り、標準出力を閉じて半閉じした。Claude のサンドボックスのプロキシは半閉じで接続ごと切るため、利用者の許可を得て直接接続で実行した。

## 学び・再利用できる手法

Claude のサンドボックスのプロキシは TCP の半閉じを接続の終了として扱う。半閉じが必要な問題は直接接続が要る。

- **TCP の半閉じで改行なしの入力を readline に渡す**（misc）: 送信側だけを閉じると相手の readline は改行なしで返る。応答は受信側で受け取れる。
  - 適用条件: readline の結果を改行なしの値と比較している

## 参考

- https://alpacahack.com/daily/challenges/nc-magic

## METISの記録

- 期間: 2026-11-29 01:26 JST 〜 2026-11-29 01:45 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:45 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,328 | `a184a8370d4d10963b56dc445fdbcff2de8b96bc12d3fad014ffcf07e2898fa1` |
| 01-00-nc-magic.tar.gz | 597 | `e418c6af5af0bd41fec880ad42558e44421db7525a52397230cee603ed62e2fa` |
| .metis-remote/def4650a465a44e698e7aeb1e6faa428.recv | 65 | `96dbd2458e6212607f50986073636e2f45eba48fbc2d8c9bef8cfdaf3ca017db` |
| .metis-remote/dbfc12e9e8ab4f949329c4a3e9753ef5.recv | 65 | `241aebdd1e8826661942d721edcb15888218273e35b40af4a9f67be0d63bd936` |
| .metis-remote/1ae1904779fc46dc92e7f39e16369b46.recv | 108 | `5629de66fb8b9f6ff67b52bfb17c7589342509e145fdeabf7d99ecc526111d36` |

### 接続先

- 34.170.146.252:60448
- 34.170.146.252:44844

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
