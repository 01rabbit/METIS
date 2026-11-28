# wages of sin()

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | wages-of-sin |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:28 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/wages-of-sin.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | glibc, ifunc |
| 問題URL | https://alpacahack.com/daily/challenges/wages-of-sin |
| METIS run | `a4aefd17f57a4f7da8217884c4830ae3` |

## 概要

sin() の結果が期待値と一致しないときにフラグが出る。環境変数 1 つで glibc の CPU 機能の選択を変え、別の実装の sin() を使わせる。

## 解法

GLIBC_TUNABLES=glibc.cpu.hwcaps=-FMA,-AVX2 を設定すると FMA/AVX2 版ではない sin() が選ばれ、最後の桁が 0.2512157895691233 に変わってフラグが出た。

## 学び・再利用できる手法

- **GLIBC_TUNABLES で ifunc の実装選択を変えて数値結果を変える**（rev）: glibc は CPU 機能に応じて libm の実装を選ぶ。hwcaps で FMA や AVX2 を無効にすると別の実装になり、丸めが変わる。
  - 適用条件: 環境変数を 1 つ設定でき、数学関数の結果の一致を検査している

## 参考

- https://alpacahack.com/daily/challenges/wages-of-sin

## METISの記録

- 期間: 2026-11-29 00:45 JST 〜 2026-11-29 01:28 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_exchange ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:28 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 392,016 | `e5fb9c1b4eeb21512c33e35836091148cb7ec9e17e224f398be457592424898a` |
| 01-00-wages-of-sin.tar.gz | 3,557 | `75e8493aedb08f88a31aa0fbd00f20ea9e44381dea7c1af1423ae84d5dd25b2e` |
| .metis-remote/d7fa5c587d7f4d0b90efd0951b0c7569.recv | 102 | `e37b02891f137f7cbfc6c922971621231c4cac6111dc1369fc249aa696166bb8` |
| .metis-remote/1abfbe500be1497284c3b6a13bb79278.json | 458 | `ccb42c34c71113c2e45acc81d89fd9567ec6db93b1d37e9029670fe9e9f30224` |
| .metis-remote/c450b7fb61804b53bdff01d79367464d.recv | 59 | `463f703f4ece76db3396e8d5da1557c13ecb25f5a6b55ce629e13149e8abcb8d` |
| .metis-remote/fdda366bd2614813b8e1bb767bdc3345.json | 372 | `20e52e11a8eec27fdc8f6db6161c4ff93ff231215f6d82cdc6de31f3fbf535f4` |
| .metis-remote/8e4727b0b3294326b3e3a37d4022f437.recv | 102 | `e37b02891f137f7cbfc6c922971621231c4cac6111dc1369fc249aa696166bb8` |
| .metis-remote/2d08919e56d749288440893ac49de9fb.json | 480 | `4c6f864ff70fe7cc03b82dd22d10c6c8b1f3b6988ae7725667665174432a3323` |
| .metis-remote/930083c6ac864e19a5274585dcb40833.recv | 59 | `463f703f4ece76db3396e8d5da1557c13ecb25f5a6b55ce629e13149e8abcb8d` |
| .metis-remote/aa9d7c40e5244372ba0cdcf0329e94d7.json | 366 | `42b906de3a9d75a4ad95e7cd7a27ef1ad60734b620e88c27fbaaa8c8da5cb0b6` |

### 接続先

- 34.170.146.252:52348

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
