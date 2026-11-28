# Disappeared

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | disappeared |
| カテゴリ | pwn |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:29 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/disappeared.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | ndebug, oob-write |
| 問題URL | https://alpacahack.com/daily/challenges/disappeared |
| METIS run | `58ed87841de646399ac8fef1ceb8ff18` |

## 概要

NDEBUG で assert(pos < 100) が消えているため、num[pos] への 4 バイト書き込みが無制限になる。

## 解法

pos=106（戻り先アドレスの位置）に win（0x4011b6 = 4198838）を書き、カナリアには触れずに win へ戻してシェルを得た。

## 学び・再利用できる手法

- **NDEBUG で消えた assert の範囲外書き込みで戻り先を書き換える**（pwn）: -DNDEBUG では assert が何もしない。添字の上限がなければ、配列からの距離を計算して戻り先だけを書き換えられる。
  - 適用条件: assert だけで添字を検査し、NDEBUG でビルドされている

## 参考

- https://alpacahack.com/daily/challenges/disappeared

## METISの記録

- 期間: 2026-11-29 00:50 JST 〜 2026-11-29 01:29 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_exchange ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:29 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,629 | `d5cefc81836a7e27a3ceed3ffe9b43eb8273ac8134f164b6f75863b19aee2d87` |
| 01-00-disappeared.tar.gz | 3,754 | `301ea6259122fd1cafbacbb9f5324dbb5d0612b81183800e6d2c6a8fb3b4fa19` |
| .metis-remote/dd79f0ed94874ed8b23c0219674ae670.recv | 77 | `b81a347303f20c4a8707fda2b15a98324c30354668ab8d07b3ca56137b35a2c7` |
| .metis-remote/41678e45768f4aee9a3b2d57018f5e3b.json | 374 | `9a8ae7763a0b3394e79f4721a6e483410e4171ed8192da5546c2e397417ed774` |

### 接続先

- 34.170.146.252:45869

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
