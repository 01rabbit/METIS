# Elliptic Equation

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | elliptic-equation |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 12:05 JST） |
| Flag | `⟦answer:alpacahack-daily/elliptic-equation.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | ecdlp, pohlig-hellman, bsgs, smooth-order |
| 問題URL | https://alpacahack.com/daily/challenges/elliptic-equation |
| METIS run | `9b3bc709859941858ba6a38482510475` |

## 概要

64bit素数上の楕円曲線のDLP。曲線位数が滑らか(5*313*1163*6029*9127*121949)だったため、Hasse区間のBSGSで位数を求めPohlig-Hellman+CRTでsecretを復元、sha256鍵のXORを解いた。

## 解析

素数pが小さい(64bit)ためHasse区間幅が約2^33で、BSGSなら約2^17ステップで点Gの位数の倍数が求まる。得られた位数は小さな素因数の積で、最大素因数が約1.2e5と極めて滑らか。Smart攻撃(anomalous)は p*G != O で不成立。

## 解法

1) p+1±2sqrt(p)でBSGSし kG=O となるkを得る。2) kを素因数分解し G の真の位数を算出。3) 各素因数qについて h=n/q, g=hG, t=hQ としてブルートフォースDLP。4) CRTで secret を復元し Q==secret*G を検証。5) key=sha256(str(secret)) をXORしてflag取得。sage不要、純Pythonで十分。

## 学び・再利用できる手法

- 小さい体上の曲線はまず位数(BSGS/Schoof)を求めて素因数分解する
- anomalous(p*G=O)とsmoothの両方を最初にチェックする

- **Hasse区間BSGSで点位数を求めてPohlig-Hellman**（crypto）: 小さい素数体上の曲線で、Hasse区間をBSGSで探索し点の位数の倍数を得て素因数分解、滑らかならPohlig-HellmanでDLPを解く。
  - 適用条件: 体が約64bit以下で位数が小さな素因数の積。sage/PARI無しでも可。

## METISの記録

- 期間: 2026-11-24 11:59 JST 〜 2026-11-24 12:05 JST
- 使用アクション数: 5（official_flag_submission_browser ×1, read_only_artifact_analysis ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 12:05 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 383,365 | `663fb9f0e477f1a1fdab980f631255b8219ea6e643350f845b6b9fb4aecbcbbd` |
| 01-00-elliptic-equation.tar.gz | 912 | `94dbc7ad9161b7bde4a4c7a4a1c0fd6c020a36dd6b80b75875accb034e409e83` |
| .metis-derived/40efe400d7aa41619b4d678d559194ec.bin | 10,240 | `f7bcf93aab8e78f6c1e6e786091ff164acf077cb85f888dd9fa36593915b9392` |

<sub>METIS writeup — 更新: 2026-11-24 12:05 JST</sub>
