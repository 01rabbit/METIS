# misdirection

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | misdirection |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:52 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/misdirection.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | direction-flag, decoy |
| 問題URL | https://alpacahack.com/daily/challenges/misdirection |
| METIS run | `5392e0ef8e534f9f9cd485123215a3d8` |

## 概要

入力の長さを 60 に制限し、関数 some_proc が std（方向フラグを立てる）で戻るため、後の rep cmpsb が逆方向に比較される。表向きの文字列はおとり。

## 解析

rodata には逆順のフラグとおとりの文字列が並ぶ。some_proc は std; ret で終わり、cld は比較の後にある。

## 解法

比較の開始アドレスから逆方向に 60 文字読み直してフラグを得た。

## 学び・再利用できる手法

- **方向フラグ（DF）で逆向きになった文字列比較を読み解く**（rev）: std の後の rep cmpsb はアドレスの降順に比較する。比較対象を逆から読むと本当の入力が分かる。
  - 適用条件: 逆コンパイラが示すフラグが不正解で、比較の前の関数が std で終わる

## 参考

- https://alpacahack.com/daily/challenges/misdirection

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 00:52 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:52 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,353 | `50d11a25cc2810749290f81ec31e472cfe37d40e530f2de1cbb008c38a7ce56a` |
| 01-00-misdirection | 16,160 | `5d1095cd09dc7c1cf72803673ec4016054a555f623c83e6c5ed177494280a4f1` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
