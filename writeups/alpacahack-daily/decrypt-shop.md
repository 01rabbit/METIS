# Decrypt Shop

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | decrypt-shop |
| カテゴリ | crypto |
| 配点 | 5 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 09:31 JST） |
| Flag | `⟦answer:alpacahack-daily/decrypt-shop.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rsa, decryption-oracle, homomorphic, blinding, remote |
| 問題URL | https://alpacahack.com/daily/challenges/decrypt-shop |
| METIS run | `38fc89696a464a4bb1a3683be71e80cd` |

## 概要

フラグの暗号文 c そのものだけを拒否する textbook RSA の復号オラクルだった。RSA の乗法的準同型を使って c*2^e mod n を送り、返ってきた 2m mod n に 2 の逆元を掛けてフラグを得た（ライブサーバに対して実行）。

## 解析

サーバは n, e, c を表示し、入力 x が c と等しい場合だけ復号を拒否する。パディングのない RSA では (c*r^e)^d = m*r mod n となるため、ブラインドした暗号文は c と一致せずに復号される。

## 解法

1. サーバから n, e, c を読む。
2. x=c*2^e mod n を送る。
3. 返ってきた値に 2^-1 mod n を掛けて m を得て、bytes に変換する。
```python
x=(c*pow(2,e,n))%n
# 応答 r = 2*m mod n
m=(r*pow(2,-1,n))%n
```
事前に prob.py と同じロジックのローカル再現（ダミーフラグ）で動作を確認してから、本番接続は `metis remote pipe` 経由で1回だけ実行した。

## 使用したスクリプト

- [decrypt-shop-solver.py](files/decrypt-shop/decrypt-shop-solver.py)

## 学び・再利用できる手法

- パディングのない RSA の復号オラクルは、特定の暗号文だけを拒否しても、ブラインディング（c*r^e）で回避できる。
- 本番接続の前にローカル再現でソルバを確認しておくと、接続回数を最小にできる。

- **RSA 乗法準同型を使った復号オラクルのブラインディング回避**（crypto）: textbook RSA の復号オラクルが標的暗号文との完全一致だけを拒否する場合、c*r^e mod n を送って m*r mod n を受け取り、r の逆元を掛けて平文を得る。
  - 適用条件: パディングのない RSA の復号オラクルがあり、拒否条件が暗号文の値の一致だけで、n と e が分かるとき。

## METISの記録

- 期間: 2026-11-23 09:21 JST 〜 2026-11-23 09:31 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×3, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 09:31 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,689 | `d9a094a656ed52840228beae6bfe6d54e329180c141e519f40eb2779c1843c0e` |
| 01-00-decrypt-shop.tar.gz | 870 | `4bd4859fb69a0a5f7ae94f107579e0d38f97858f86b07857e0426d2a47e91ff0` |
| .metis-derived/48d0ff5487dc4993b15f71de816672f4.bin | 10,240 | `0ade3df831f7129ecd77a73536b8c6c75e4f1b69074a15ad606ea8397482062f` |
| .metis-remote/e26e0ffbc51f41cf8d1c36d622b0bef2.recv | 918 | `3a1d42c609070b1f6a1211fcdc7c76f9c2cade92c825fa68b7c822d3f6c6dbde` |

### 接続先

- 34.170.146.252:10976

<sub>METIS writeup — 更新: 2026-11-23 18:33 JST</sub>
