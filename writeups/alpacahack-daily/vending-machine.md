# Vending Machine

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | vending-machine |
| カテゴリ | misc |
| 配点 | 2.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:33 JST） |
| Flag | `⟦answer:alpacahack-daily/vending-machine.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, negative-index, logic-bug, find-minus-one |
| 問題URL | https://alpacahack.com/daily/challenges/vending-machine |
| METIS run | `406b758617554ef6ac0c65051bf285c7` |

## 概要

自販機サーバーは在庫文字列から `stock.find(mark)` で位置を取り `pop(loc)` するが、`-1` (見つからない) を検査しない。在庫を使い切った商品を買うと `pop(-1)` が末尾にある購入禁止の flag 商品を取り出す。'a' を在庫数+1 回 (31 回) 買うと flag が出る。

## 解析

server.py の buy() は選択肢を a-e に制限しているが、在庫リストの末尾に 'f' (flag) が 1 個置かれている。`loc = stock.find(mark)` が -1 を返しても `stock.pop(loc)` を実行するので、Python の負インデックスにより末尾要素が取られる。'a' の在庫は 30 個なので、31 回目の購入で 'f' が払い出される。

## 解法

1. `your choice> ` のプロンプトごとに 'a' を返す。
2. 31 回目で `Flag:` 行が出るので抜き出す。
```python
if buf.endswith(PROMPT) and sent < 31:
    os.write(1, b"a\n"); sent += 1
```

## 使用したスクリプト

- [vending-machine-solver.py](files/vending-mach/vending-machine-solver.py)

## 学び・再利用できる手法

- `str.find` / `list.index` 相当の「見つからない = -1」を負インデックスに渡すと末尾要素へのアクセスになる。
- 入力のホワイトリストがあっても、内部状態を変えれば制限外の要素に届く。

- **find() の -1 を負インデックスとして悪用する**（misc）: Python の str.find 等は未検出時に -1 を返す。その値を検査せず pop/添字に使うと末尾要素にアクセスする。対象の在庫や候補を使い切って find を失敗させ、末尾に置かれた本来アクセスできない要素を取り出す。
  - 適用条件: find の戻り値が -1 チェックなしでインデックスに使われ、末尾に価値のある要素があり、入力を繰り返して find を失敗させられること。

## METISの記録

- 期間: 2026-11-23 09:19 JST 〜 2026-11-23 09:33 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:33 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 388,412 | `d709b4404648b2b53adbe1d71fb54392f746f80b27110f4735e9b4b3790526fe` |
| 01-00-server.py | 1,603 | `9b247aed907b5355888260162aea3893b54196d688a10b50f2dd3d4718476735` |
| .metis-remote/b0da79e5bfba4b408db80bf69431888e.recv | 1,654 | `02972c1a7277c27941b062f66d2a5b0cfa310debaa38ab8287b6bb9850cfcd48` |

### 接続先

- 34.170.146.252:34554

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
