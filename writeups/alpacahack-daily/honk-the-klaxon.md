# honk the klaxon

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | honk-the-klaxon |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:18 JST） |
| Flag | `⟦answer:alpacahack-daily/honk-the-klaxon.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | block-cipher, linear, GF(2), affine |
| 問題URL | https://alpacahack.com/daily/challenges/honk-the-klaxon |
| METIS run | `0ed15d780bda49d59cdf53b15873f428` |

## 概要

鍵XORとGF(2)線形なpboxを32ラウンド繰り返す暗号。全体がアフィン写像 E(x)=A x ^ b で、Aは公開のPBOXだけから計算できる。E(0)=bを1回問い合わせるだけで任意の暗号文を復号できる。

## 解析

各ラウンドはバイト単位のXORのみ(ビットレーンごとにGF(2)線形)。pboxの行列Pは可逆で、E(x)=P^32 x ^ b(bは鍵依存の定数)。Aは鍵に依存しない。

## 解法

1) CHALLENGE=E(c)を受信 2) 平文0を1回送りb=E(0)を得る 3) A=P^32をPBOXから構築しGF(2)で逆行列を求め x=A^-1(C^b) を計算 4) guess で x を送信。ローカルでシミュレータを使い一致確認。

## 使用したスクリプト

- [honk-the-klaxon-solver.py](files/honk-the-kla/honk-the-klaxon-solver.py)

## 学び・再利用できる手法

- XORと線形層だけの暗号は鍵に依らない行列+定数のアフィン写像
- E(0)の1クエリで定数項が取れる
- 構造行列のrank確認で可逆性を先に見る

- **Affine cipher break via E(0) and public linear map**（crypto）: 暗号がXORと公開の線形層のみならE(x)=Ax^bとなる。E(0)でbを取り、Aを公開構造から計算して逆変換する。
  - 適用条件: 鍵が加算(XOR)のみで混合され、拡散層がGF(2)線形かつ可逆。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:18 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×5, remote_service_solver_pipe ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:18 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 387,224 | `28798ec578a63425fe9de5744e922a81781884d34f9583ba9ddb539acc83d7e3` |
| 01-00-honk-the-klaxon.tar.gz | 1,101 | `2be1683a8a0a15dde18ddd7edcbaf3847abef89ec4cc4b8035fea12d0b1609e4` |
| .metis-derived/6d282ff533be46d7ae879684e0f5e831.bin | 10,240 | `a9be6a864d9de7e8a0afcad6a6345ce30005f95c4ecf840af17b40849df9aad8` |
| .metis-remote/5ef501d6163544d5a7281dd6e7250e7e.recv | 257 | `e8d30429fa740dd4333a1559afaf3fd95d9d18d8b032531da66a71c637e76281` |

### 接続先

- 34.170.146.252:58285

<sub>METIS writeup — 更新: 2026-11-24 12:18 JST</sub>
