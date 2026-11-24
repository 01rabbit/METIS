# AESAESAESAESAESAES

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | aesaesaesaesaesaes |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 22:47 JST） |
| Flag | `⟦answer:alpacahack-daily/aesaesaesaesaesaes.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | AES, CBC, oracle, known-plaintext |
| 問題URL | https://alpacahack.com/daily/challenges/aesaesaesaesaesaes |
| METIS run | `df052e3fd35a45259552bae669a7a61f` |

## 概要

フラグを39バイト周期で16回繰り返した平文をAES-CBC暗号化した出力と、固定IV・固定鍵で任意16バイトを暗号化できるオラクルが与えられる。ブロック検証オラクルとして使い、フラグを1バイトずつ復元する。

## 解析

メッセージは周期39、ブロック長16で互いに素なので、暗号文の各ブロックはメッセージの全ての開始オフセットsに対応する。オラクルは単一ブロックを同じIVで暗号化するため E(P xor iv) を返し、CBCの第kブロックは E(P_k xor C_{k-1}) なので、P_kの推測を (P_k xor C_{k-1} xor iv) として送れば C_k と比較して推測の正否を判定できる。

## 解法

既知部分 'FLAG IS:Alpaca{' (15B) から開始。オフセットs=0..23のブロックは既知15バイト+未知1バイト。56文字を総当たりし、query = guess xor C_{k-1} xor iv の暗号文が C_k と一致するかで1バイト確定。k = 16^-1*s mod 39、k=0ならC_{-1}=iv。最後は '}'。合計約1300クエリ。

## 使用したスクリプト

- [aesaesaesaesaesaes-solver.py](files/aesaesaesaes/aesaesaesaesaesaes-solver.py)

## 学び・再利用できる手法

- 周期的な平文とCBCでは、同一鍵・IVの単ブロックオラクルが推測検証器になる
- gcd(周期,ブロック長)=1なら全オフセットのブロックが手に入る

- **固定IVのCBC単ブロックオラクルによる推測検証**（crypto）: C_k=E(P_k xor C_{k-1}) を、オラクル入力 P xor C_{k-1} xor iv で再現し暗号文一致で平文推測を検証する。
  - 適用条件: 鍵とIVが固定で任意の1ブロックを暗号化でき、対象の暗号文が手元にある
- **周期平文をずらしたブロックで1バイトずつ復元**（crypto）: 周期とブロック長が互いに素だと全オフセットのブロックが現れ、既知接頭辞を1バイトずつ伸ばせる。
  - 適用条件: 平文が既知接頭辞付きの繰り返し

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 22:47 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×4, remote_service_solver_pipe ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 22:47 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,070 | `db2b834a699ea90c43e13b7a2e16e6eea39beb402e5dfa80c9b90b1e8f6dad1a` |
| 01-00-server.py | 935 | `7640f986646282e000f244a589fe9d072f0fefb197fae93a1fc695c66a75c58d` |
| .metis-remote/5bde99b2730c4c7f999e18d243e3781a.recv | 1,456 | `5e3a91542719c7b2d0a54c333d3d0c4fe4a95d14fc219e2f03f883675d676230` |
| .metis-remote/856ad27dd3f74b089fdaf9d05c187cfa.recv | 101,416 | `ecf5badcaeec32dcc7acb698fc0686d3a5b9f06c9875b941deb6355a7a95d2b2` |

### 接続先

- 34.170.146.252:15806

<sub>METIS writeup — 更新: 2026-11-23 22:47 JST</sub>
