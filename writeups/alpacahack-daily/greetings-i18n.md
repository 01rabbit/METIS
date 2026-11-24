# Greetings i18n

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | greetings-i18n |
| カテゴリ | web |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 00:44 JST） |
| Flag | `⟦answer:alpacahack-daily/greetings-i18n.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | python, flask, format-string, web |
| 問題URL | https://alpacahack.com/daily/challenges/greetings-i18n |
| METIS run | `eaae895c5a4d44ae9f0bc175593665f2` |

## 概要

Flask アプリが GET の form body の custom-hello / custom-error を str.format のテンプレートとして使う。custom-hello に {x} を入れて KeyError を起こし、except 節の custom-error で例外 err の traceback からモジュールの大域変数 FLAG を読んだ。

## 解析

_() は request.form.get('custom-'+key) を優先し、そのまま .format(username=...) や .format(err=e) に渡す。request.form は GET でも application/x-www-form-urlencoded の body を解析する。format の置換フィールドは属性参照と添字を辿れるので、err.__traceback__.tb_frame.f_globals でビュー関数の大域変数辞書に届く。FLAG はモジュールの大域変数として定義されている。

## 解法

GET /?username=a に Content-Type: application/x-www-form-urlencoded で body `custom-hello={x}&custom-error={err.__traceback__.tb_frame.f_globals[FLAG]}` を送る。1つ目の format で KeyError('x') が起き、500 の本文に FLAG が出る。

```
metis web request RUN 'URL/?username=a' --method GET --header 'Content-Type: application/x-www-form-urlencoded' --data 'custom-hello=%7Bx%7D&custom-error=%7Berr.__traceback__.tb_frame.f_globals%5BFLAG%5D%7D'
```

## 学び・再利用できる手法

- ユーザー入力を format のテンプレートに使うと、渡した引数の属性を辿って任意の大域変数に届く
- 例外オブジェクトは __traceback__ から frame と f_globals に繋がる
- GET でも form body が解析されるフレームワークがある

- **str.format injection で例外の traceback から大域変数を読む**（web）: ユーザーが制御するテンプレートに .format(err=e) のように例外が渡る場合、{err.__traceback__.tb_frame.f_globals[NAME]} で例外が起きたフレームの大域変数を読める。わざと KeyError などを起こして例外処理側のテンプレートに到達させる。
  - 適用条件: ユーザー入力が str.format のテンプレートとして使われ、例外オブジェクトが引数として渡る経路がある

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 00:44 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, scoped_web_requests ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 00:44 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,733 | `fdf5a1a03c2ad3faeb4990e5956b144aa46c55da89d78cd6b3b614523df2877a` |
| 01-00-greetings-i18n.tar.gz | 1,148 | `41a60326275400d259054f85c1e2483ab2cf9fbd6980866106080fc0a60492d5` |
| .metis-derived/0ef8c20f230341f89b655046372be5f1.bin | 10,240 | `e84b04ea3bc3776043c578cafc498e06583bc08970340ebb6525125ad0f24a5d` |
| .metis-web/ecd541e1bc8e4666940b7941fef32632.bin | 44 | `5931cf1f984c5480582afef55213c3af10d753f8f4e337c59f53a9c9fa155c24` |

<sub>METIS writeup — 更新: 2026-11-24 00:44 JST</sub>
