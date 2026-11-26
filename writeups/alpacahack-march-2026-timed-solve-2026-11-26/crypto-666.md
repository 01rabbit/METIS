# crypto-666

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack March 2026 timed solve 2026-11-26 |
| 問題番号 | crypto-666 |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-26 17:22 JST） |
| Flag | `⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/crypto-666.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, prime, number-theory |
| 問題URL | https://alpacahack.com/daily/challenges/crypto-666 |
| METIS run | `321473fda81f46978ea1aa8837616ef7` |

## 概要

入力 p が 6 の666連続を含み、int(p) が素数なら flag が出る。6 を666個並べた後に 113 を付けた669桁の数が素数なので、それを1行送って flag を得た。

## 解析

server.py の条件は二つだけで、入力文字列に "6"*666 が含まれることと isPrime(int(p)) が真であること。669桁なら Python の int 変換上限（4300桁）にかからない。素数定理から、末尾に数桁を足して奇数を順に試せば数百回以内に素数に当たる見込みがある。

## 解法

solve.py で int("6"*666)*1000 + k（k は奇数）を順に Miller-Rabin（ランダム底40回）で判定すると、k = 113 で素数になった。正確な値は p.txt に置き、送信用に改行付きの crypto-666.in を作った。問題ページの Spawn Challenge Server でインスタンスを起動し、metis remote grant で接続先を run に許可した。入力は metis remote pipe 経由で sendfile.py に渡し、ファイルの中身をそのまま送って応答を読んだ。p > のプロンプトにこの1行が入ると flag が返った。得た flag はサインイン済みブラウザで問題ページのフォームから1回だけ提出し、モーダルが SOLVED! に変わったことを確かめてから metis web attest で記録した。

## 使用したスクリプト

- [solve.py](files/crypto-666/solve.py)
- [p.txt](files/crypto-666/p.txt)
- [crypto-666.in](files/crypto-666/crypto-666.in)
- [sendfile.py](files/crypto-666/sendfile.py)

## 学び・再利用できる手法

「指定の部分文字列を含む素数」型の条件は、固定の接頭辞に短い接尾辞を付けて素数判定を回せばすぐに満たせる。

- **固定の接頭辞に接尾辞を足して素数を探す**（crypto）: 指定パターンを含む素数が要るときは、パターンに数桁の接尾辞を付け、奇数を順に確率的素数判定にかける。桁数 d の数が素数である確率はおよそ 1/(d·ln10) なので、数百回程度で見つかる。
  - 適用条件: 入力に部分文字列条件と素数条件だけが課され、桁数が言語の整数変換上限に収まる場合。

## 参考

- https://alpacahack.com/daily/challenges/crypto-666

## METISの記録

- 期間: 2026-11-26 17:04 JST 〜 2026-11-26 17:22 JST
- 使用アクション数: 3（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-26 17:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 393,223 | `6bf745788ca0eedd43644d67b10d7864a8bc45c9904c69c66dc9f199fb813e22` |
| 01-00-server.py | 205 | `dea0bfeea9be6465d9292494b8774c30b40dd0fad0411a4593e16eb4f5481d28` |
| .metis-remote/69a9f55034974f69a6df3106eab35d51.recv | 48 | `19049fa81008ec8de1da303db4984f304ffe53f088a163a60bc5be1be4dfb838` |

### 接続先

- 34.170.146.252:9590

<sub>METIS writeup — 更新: 2026-11-26 18:06 JST</sub>
