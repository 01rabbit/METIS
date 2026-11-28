# read-a-binary

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | read-a-binary |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:52 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/read-a-binary.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | static-analysis |
| 問題URL | https://alpacahack.com/daily/challenges/read-a-binary |
| METIS run | `ac3ef098480c49f2bf458b6b39551286` |

## 概要

main がスタック上に 1 バイトずつ即値を書き込んでフラグを組み立て、入力と比較している。即値を順に読むとフラグになる。

## 解法

objdump で main の mov byte ptr [rbp-0xd0+i], imm を 82 個拾い、順に並べた。

## 学び・再利用できる手法

- **スタックに即値で組み立てられた文字列を逆アセンブルから読む**（rev）: mov byte [rbp-X+i], imm の並びをそのまま連結すると比較対象の文字列になる。
  - 適用条件: strings に出ないが、比較ループの手前に 1 バイトずつの即値ストアが並ぶ

## 参考

- https://alpacahack.com/daily/challenges/read-a-binary

## METISの記録

- 期間: 2026-11-29 00:44 JST 〜 2026-11-29 00:52 JST
- 使用アクション数: 2（official_flag_submission_browser ×1, read_only_artifact_analysis ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:52 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,285 | `12a65be0777852eef675be16c3dab88c8ac02f71abae14d3202c17ddcf5f124e` |
| 01-00-read-a-binary | 15,976 | `20ec2439fb28ef2cb29a4dfd3e83c16c80330df375883333c00323a1b424dcea` |

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
