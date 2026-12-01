# here-is-os-system

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | here-is-os-system |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 未着手 |
| Flag | - |
| タグ | blocked |
| 問題URL | https://alpacahack.com/daily/challenges/here-is-os-system |
| METIS run | `abf82cffe57242acb4c9e62a94f02112` |

## 概要

eval(code, {'__builtins__': {}}, {'system': os.system}) で、. _ { } 以外の記号が使えない Python jail。呼び出しに必要な ( [ @ がすべて禁止され、system を呼ぶ経路が見つからなかった。2026-12-01 時点で公開 writeup はない。

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:19 JST
- 使用アクション数: 1（read_only_artifact_analysis ×1）

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:25 JST | proposed | Filter bans all ASCII punctuation except . _ { }, so parens, brackets, quotes, colon, comma, @ are unavailable; eval has empty builtins and only system in locals. No call route found yet. | jail.py: assert on set(string.punctuation)-{'.','_','{','}'}; eval(code,{'__builtins__':{}},{'system':os.system}). Cards 4204bf10445a needs [ (banned); 50cf376b6f21 and ac23c497dc58 need call parens; not applicable as-is. |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,374 | `cf312ffce5331c0f091610efa34d20009f2cedef4794e1129ee06baf68e9dd54` |
| 01-00-here-is-os-system.tar.gz | 669 | `74cf4d53f43e2ff49c9180e4204e911158799b1b3609600e154a6f61465e38b6` |

<sub>METIS writeup — 更新: 2026-12-01 16:03 JST</sub>
