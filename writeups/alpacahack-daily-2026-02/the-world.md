# The World

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | the-world |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:55 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/the-world.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | bash, arithmetic-injection |
| 問題URL | https://alpacahack.com/daily/challenges/the-world |
| METIS run | `1624b0cc6e1847d4ba211210225b0f12` |

## 概要

bash の算術展開 $(( )) に入力を渡しているため、配列の添字にコマンド置換を書くとコマンドが実行される。

## 解析

1 段目は現在時刻（秒）を ±100 秒で答えればよい。2 段目でナノ秒を当てるのは不可能だが、入力が算術評価される。

## 解法

1 行目に現在の UNIX 秒、2 行目に d1[$(echo "$FLAG" >&2; echo 0)] を送り、標準エラーに出たフラグを読んだ。

## 学び・再利用できる手法

- **bash の算術展開に渡る入力で配列添字のコマンド置換を使う**（misc）: $(( x )) の中の a[$(cmd)] は cmd を実行する。set -u では既存の変数名を添字の土台に使う。
  - 適用条件: read した値を $(( )) で計算している

## 参考

- https://alpacahack.com/daily/challenges/the-world

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 00:55 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, remote_service_exchange ×1, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:55 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,733 | `20901b8cd061bb9e6e2161e3e4f5094bc1edfa36c75a8c1fa575ed4b451a3f67` |
| 01-00-the-world.tar.gz | 690 | `80f9c34ed66101401d5fdf6afd221846066dff68e072eba48f1c7c26994509f6` |
| .metis-remote/04fd239c498646f89113c8cdc6595204.recv | 132 | `9b4a8d3fc7cba3ae3f285047b52a5a773cc5936720ce8e95165b133af35b0600` |
| .metis-remote/68f301cb346941a4b7eba56c9c7f5b85.json | 518 | `8dd87d2db42afa504efd75d41f5261945c7a8d2c4207a7b140dda3d5dfac0a7c` |

### 接続先

- 34.170.146.252:52353

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
