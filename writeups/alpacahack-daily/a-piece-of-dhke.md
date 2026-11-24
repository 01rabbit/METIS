# A Piece of DHKE

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | a-piece-of-dhke |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:16 JST） |
| Flag | `⟦answer:alpacahack-daily/a-piece-of-dhke.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | diffie-hellman, small-subgroup, aes-cbc |
| 問題URL | https://alpacahack.com/daily/challenges/a-piece-of-dhke |
| METIS run | `276fd3ddc258464f92792624f33f5e93` |

## 概要

DH 鍵交換で ga が出力されない(f-string 忘れ)が、サーバが任意の gb を受け付けるため、位数3の元を gb に送り共有鍵を3候補に絞って総当たりする。

## 解析

p-1 = 2*3*q で g の位数は 3q。gb の検証は 1<gb<p-1 のみで部分群の確認が無い。位数3の元 h を送ると gb^a = h^(a mod 3) ∈ {1,h,h^2} となり、AES鍵 SHA256(long_to_bytes(key)) は3通りしかない。

## 解法

h = pow(2,(p-1)//3,p) を gb として送信。返ってきた flag_enc の IV/暗号文を、key=1,h,h^2 の各 SHA256 で AES-CBC 復号し、unpad が成功し Alpaca{ で始まるものを採用。

## 使用したスクリプト

- [a-piece-of-dhke-solver.py](files/a-piece-of-d/a-piece-of-dhke-solver.py)

## 学び・再利用できる手法

- DH で相手の公開値の部分群所属を検証しないと small-subgroup 攻撃が成立する
- ga が不要でも鍵空間が潰れれば十分
- 出力の f-string 欠落のような見かけの欠陥に惑わされない

- **DH small subgroup confinement**（crypto）: p-1 に小さい因数 r がある時、位数 r の元を公開値として送ると共有鍵が r 通りに限定され、総当たりで鍵を特定できる。
  - 適用条件: サーバが相手の公開値を部分群/位数検証せず、秘密指数で冪乗した結果から鍵を導出する。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:16 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:16 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,125 | `b5ca060f072ece64cb9ebb9b21ffda3da099f71b6d2ce64fcadc0f5bdc937691` |
| 01-00-a-piece-of-dhke.tar.gz | 1,314 | `b7b36f1a344047c3e8e08005ea506feace692336b11fe0cc89b73dd9421463ac` |
| .metis-derived/35c72e667c4e4d7ba6e988388ba3e758.bin | 10,240 | `f4cf903db5fb5b9065fab97dad753cc9632d65dce3efc12eab0486553974925a` |
| .metis-remote/808c1a3dcbab41679f6300b14b3feaf4.recv | 165 | `f02488dfd8e4ac5d755e865184d203a53bc98cd4725ff201cc3055a104bba669` |

### 接続先

- 34.170.146.252:14356

<sub>METIS writeup — 更新: 2026-11-24 12:16 JST</sub>
