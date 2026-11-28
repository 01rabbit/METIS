# Broken ARES

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE 2026-11 |
| 問題番号 | broken-ares |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 00:54 JST） |
| Flag | `⟦answer:alpacahack-daily-b-side-2026-11/broken-ares.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | crypto, rsa, aes-cbc, franklin-reiter, bit-flip |
| 問題URL | https://alpacahack.com/daily-bside/challenges/broken-ares |
| METIS run | `c6d8b144da804a3fa347870165a3f884` |

## 概要

AES-CBC で復号した平文を公開指数 65537 で RSA 暗号化して返すオラクル。n は非公開。同じ暗号文ブロックの繰り返しで n を gcd で求め、IV のビット反転で差が既知の二つの平文を作り、Franklin-Reiter 関連メッセージ攻撃でフラグを復元した。

## 解析

サーバは enc_flag（AES-CBC、フラグを 16 の倍数に乱数で詰めたもの）を示し、選択 2 で任意の IV と任意長の暗号文を受けて int(CBC_dec(c))^e mod n を返す。IV は先頭平文ブロックへの XOR として働く。

## 解法

n の復元: フラグの一つのブロック C について IV=C、C を r 個並べた暗号文を送ると各平文ブロックは同じ Y になり、P_r=Y・(2^{128r}-1)/(2^{128}-1)。よって m_r - m_1・R_r^e は n の倍数で、r=2,3,4 の差の gcd から n（1024 ビット）が出る。フラグの復元: enc_flag そのものと、IV 先頭バイトの最下位ビットを反転したものを復号させる。先頭が 'A'(0x41) なので F'=F-2^{8(L-1)} と差が既知。(x+a)^e-c1 と x^e-c2 の gcd を NTL の ZZ_pX（half-gcd）で取ると一次式になり、根が F'。7 秒ほどで終わり、問い合わせは 6 回。

## 使用したスクリプト

- [solver.py](files/broken-ares/solver.py)
- [fr.py](files/broken-ares/fr.py)
- [sim_server.py](files/broken-ares/sim_server.py)

## 学び・再利用できる手法

- sage の Zmod(n)[x] では次数 65537 の多項式 gcd が NotImplementedError になる。sage.all.ntl.ZZ_pX の half-gcd を使う。
- n が隠されていても、乗法的な関係を持つ平文を作れれば gcd で n を取り出せる。

- **CBC 復号後に RSA をかけるオラクルでの n 復元と Franklin-Reiter**（crypto）: 同じ暗号文ブロックを IV=そのブロックで繰り返すと平文が繰り返しになり、出力が乗法的に関係するので gcd で隠された n が分かる。IV のビット反転で既知の差を持つ二平文を作れば、Franklin-Reiter（多項式 gcd）で平文が戻る。
  - 適用条件: IV と暗号文長を自由に選べる復号オラクルで、復号結果に公開指数の RSA がかかること。平文の先頭バイト（フラグ形式）が分かっていること。e=65537 なら half-gcd 実装が必要。

## METISの記録

- 期間: 2026-11-29 00:42 JST 〜 2026-11-29 00:54 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×3, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 00:54 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,791 | `0181612d043d56573b9b638ee238d71bee9d3dfc8529d907a0282db4e31499eb` |
| 01-00-broken-ares.tar.gz | 1,282 | `be43924d80d655b70d0d45368456194f5603fb3fdfd281e4007822caae517146` |
| .metis-remote/3d772183df364417aabbb28749513043.recv | 2,118 | `cf907ab7f663fd8ead76ada14d344e7307cfaf33e982aa92a648ca15bc2a0df4` |

### 接続先

- 34.170.146.252:59912

<sub>METIS writeup — 更新: 2026-11-29 00:55 JST</sub>
