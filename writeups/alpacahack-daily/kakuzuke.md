# Kakuzuke

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | kakuzuke |
| カテゴリ | web |
| 配点 | 5.5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:54 JST） |
| Flag | `⟦answer:alpacahack-daily/kakuzuke.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | web, express, type-confusion, path-traversal, parameter-pollution |
| 問題URL | https://alpacahack.com/daily/challenges/kakuzuke |
| METIS run | `4a564d47ff244094bc74d68d1e83f524` |

## 概要

Express アプリが POST の choice を長さ5以下に制限し choices/${choice} を sendFile する。urlencoded パーサで同名キーを重ねると配列になり、length 判定が要素数に変わる。テンプレート文字列での配列連結 "x,/../../../flag.txt" を path.join が正規化し /flag.txt を読み出した。

## 解析

index.js は choice.length > 5 を拒否した後 path.join(__dirname, `choices/${choice}`) を sendFile する。body parser は urlencoded (extended:false) で、同じキーを複数回送ると配列になる。配列の length は要素数なので2要素なら検査を通過し、テンプレート文字列化で "," 連結される。app は /app、flag は /flag.txt。

## 解法

POST / に choice=x&choice=/../../../flag.txt を送る。文字列化は choices/x,/../../../flag.txt となり path.join で /flag.txt に正規化される。

```python
d=b"choice=x&choice=/../../../flag.txt"
print(urllib.request.urlopen(urllib.request.Request(b+"/",data=d)).read().decode())
```

## 使用したスクリプト

- [kakuzuke-solver.py](files/kakuzuke/kakuzuke-solver.py)

## 学び・再利用できる手法

- Express のクエリ/フォームは同名キーで配列になり、型を仮定した length 検査が崩れる。
- path.join は字句的に .. を正規化するので連結後の文字列全体で評価される。

- **同名パラメータ配列化による length 検査の型混乱回避**（web）: Express の urlencoded/qs パーサで同じキーを複数回送ると値が配列になる。文字列長を想定した length 検査が要素数比較となり、長い値を素通しできる。
  - 適用条件: 入力の型を検証せず .length などで文字列長制限をかけている Node.js/Express アプリ。
- **配列のテンプレート文字列化と path.join 正規化によるパストラバーサル**（web）: 配列はテンプレート文字列内で "," 連結される。要素に "/../.." を含めると path.join が字句的に正規化し、ベースディレクトリ外のファイルを指すパスになる。
  - 適用条件: ユーザ入力を path.join/テンプレート文字列でパスに組み込み、sendFile などでファイルを返す実装。

## METISの記録

- 期間: 2026-11-23 09:20 JST 〜 2026-11-23 09:54 JST
- 使用アクション数: 9（official_flag_submission_browser ×1, read_only_artifact_analysis ×7, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:54 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 389,921 | `5b8cae94b96e69d55ee9d9e167e388471eb66f30b5ab27c79dea0d951704e8e9` |
| 01-00-kakuzuke.tar.gz | 8,577 | `5d068451e91da25997972e387cfb4dc7af19f77e4004344cb08fab63c09233a8` |
| .metis-derived/2ce30faa9b3b4a0abafcdf9d4e116411.bin | 40,960 | `0961b24cce14b0a192335c0d30505dd63692e48a50e3a5f53b49ca4bffa060b7` |
| .metis-web/b89aaff209bd45efa3569f92918959cc.bin | 33 | `7bfd98d897a91b48fa37b6ca407a339a7e2eb0abb5db2696cf39d633b367072e` |

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
