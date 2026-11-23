# duplicate entry

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | duplicate-entry |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:43 JST） |
| Flag | `⟦answer:alpacahack-daily/duplicate-entry.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | zip, duplicate-entry, archive, misc |
| 問題URL | https://alpacahack.com/daily/challenges/duplicate-entry |
| METIS run | `d73de1bc2fb64b619e70a6a08d7a1ad6` |

## 概要

ZIPアーカイブ内に同名の flag.txt が100件含まれ、大半はダミー文字列。通常の展開ツールは同名エントリを上書きするため、本物の値は展開結果に残らない。中央ディレクトリの全エントリを直接読むと正解を取り出せる。

## 解析

make_zip.py は README.txt と、同名 flag.txt を100件書き込む。展開時は後勝ち/先勝ちのどちらかしか残らないため、ダミーの 'No flag here' が見える。ZIPの中央ディレクトリには全エントリが残っているので、zipfile の infolist() で全件を走査し、内容が 'No flag' でないエントリを選べばよい。

## 解法

1. 配布物から flag.zip を取り出す。
2. 展開せず zipfile.ZipFile(path).infolist() を走査する。
3. 同名 flag.txt のうち内容がダミーでないものを read し、フラグ形式の文字列を抽出する。
```python
for info in z.infolist():
    if info.filename != 'flag.txt': continue
    data = z.read(info).decode()
    if 'No flag here' not in data: print(data)
```

## 使用したスクリプト

- [duplicate-entry-solver.py](files/duplicate-en/duplicate-entry-solver.py)

## 学び・再利用できる手法

- 同名エントリを持つZIPは展開せず中央ディレクトリから全件読む
- 展開ツールの挙動（上書き・無視）で結果が変わる点を疑う

- **同名ZIPエントリの全件走査**（misc）: 展開せず zipfile の infolist() で同名エントリを個別に読み、ダミーでない内容を選ぶ。
  - 適用条件: 同名ファイルが多数格納され、展開ツールで一部しか残らないZIP

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:43 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:43 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 383,403 | `9250e0ff022d4ef11a360b8e3290a40e51503cb2548594714b1ba91510f19227` |
| 01-00-duplicate-entry.tar.gz | 1,026 | `01e605491639a8a0005ca4338ed829bcf609f4bf86931e58186da379862b7154` |
| .metis-derived/bba165133f3a4ae6a08310785e93516b.bin | 20,480 | `4977750d9bb89e66a6cde2fffa90f211c3a3ae371122fc2ce148d9c1b97ee4ef` |
| .metis-derived/1c811f4f97624d349ad230737feb7164.zip | 12,036 | `2bd7c93563b2ad37208f5725ffa25e3f4490eee36f4e7efc2a05678bc03cc12e` |

<sub>METIS writeup — 更新: 2026-11-24 00:43 JST</sub>
