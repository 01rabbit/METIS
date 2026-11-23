# True or False 2

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | true-or-false-2 |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 23:27 JST） |
| Flag | `⟦answer:alpacahack-daily/true-or-false-2.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | timing, side-channel, python, eval, jail, misc |
| 問題URL | https://alpacahack.com/daily/challenges/true-or-false-2 |
| METIS run | `3d2282e0bbfc4bb5a3a083ef0aad9890` |

## 概要

44 ビットの秘密 a について、使える文字が 0-9, a, +-*()<>= だけの式を17回 eval でき、結果は True/False/Error しか返らない。出力だけでは約27ビットしか得られないため、実行時間を情報路にした。1回の eval で True/False から1ビット、計算時間から2ビットの計3ビットを得て、17回で a を復元する。

## 解析

出力は 17 回 × log2(3) ≈ 27 ビットで、44 ビットには足りない。式の中で `**`、`<<`、`>>` が書ける（* と < > の組み合わせ）ので、a のビットは (a>>k)-((a>>(k+1))<<1) で、2ビットの塊は (a>>k)-((a>>(k+2))<<2) で取り出せる。3**N は N が大きいと計算に時間がかかり、CPython の多倍長乗算は Karatsuba なので時間は N^1.585 に比例する。そこで指数を c の多項式 w(c)=202c-61c²+9c³（w=0,150,232,300）にすると、2ビット値 c に対して4段階の時間がほぼ等間隔になる。巨大な数は *0 で捨てるので、メモリは数十MBで済む。

## 解法

1. 0回目：塊を0に固定した式で基準の応答時間を測り、同時に bit0 を得る。
2. 1回目：塊を3に固定して最上段の時間を測り、同時に bit1 を得る。
3. 2〜15回目：`3**((202*c-61*c*c+9*c*c*c)*40000)*0+bit==1` を送る。c は a の2ビットの塊、bit は別の1ビット。時間を基準と最上段の間で 3*(t-base)/(top-base) に正規化し、四捨五入して c を決める。
4. 16回目（予備）：境界に最も近かった塊を `塊>n` で直接確かめる。
5. Guess で a を送る。

sandbox での6回の試行はすべて成功した（1回約13秒、最上段は約1.6秒）。

## 使用したスクリプト

- [true-or-false-2-solver.py](files/true-or-fals/true-or-false-2-solver.py)

## 学び・再利用できる手法

- 出力のビット数が足りないときは、実行時間を情報路として使えないか考える
- 計算量が非線形なら、指数を多項式で変換して時間の段階を等間隔にする
- 基準と最上段を実測して正規化すれば、相手のCPU速度に依存しない

- **eval の計算時間で1回あたり複数ビットを読み出す**（misc）: 真偽値しか返らない eval オラクルでも、秘密の一部 c に依存して計算量が変わる式（例: 3**(w(c)*K)*0）を混ぜると、応答時間から c を読める。真偽値の1ビットと合わせ、1回の問い合わせで3ビット以上得られる。基準（c=0）と最上段（c=max）を実測して正規化し、境界に近い値は予備の問い合わせで直接確かめる。
  - 適用条件: 評価式を自由に組め、べき乗など入力依存で重い計算が書ける。応答時間を測れ、問い合わせ回数が出力だけでは足りない
- **Karatsuba の n^1.585 を多項式で打ち消して時間段階を等間隔にする**（misc）: 多倍長のべき乗の時間は指数の約1.585乗で伸びるため、そのままでは段階の間隔が不均一になる。小さな整数 c に対し、w(c) ≈ (c/max)^(1/1.585) を整数係数の多項式で表して指数にすると、時間が c にほぼ比例する。四則演算しか使えない式でも書ける。
  - 適用条件: 時間差の情報路で多段階の値を読みたい。指数を任意の多項式で組める

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 23:27 JST
- 使用アクション数: 18（official_flag_submission_browser ×1, read_only_artifact_analysis ×14, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 23:27 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 386,845 | `8787799b310c7de8201b361729785e827d9c936c1a1f07643eb0e6128e5bf827` |
| 01-00-true-or-false-2.tar.gz | 982 | `c811623a28eb48c2751962445910ddfe61ecee197c98233e0a9a790d35be61ae` |
| .metis-derived/32548d5497364510a3386e4ac1d61734.bin | 10,240 | `fcea5dedca628b41fa43e4da2f3623d19aa48d07acbd2fa4773d6e5be073d1a2` |
| .metis-derived/47819f20d35442b2b09d848daf263750.bin | 10,240 | `fcea5dedca628b41fa43e4da2f3623d19aa48d07acbd2fa4773d6e5be073d1a2` |
| .metis-derived/1d02de3a3d2e4dbba136da23e5cae3be.bin | 10,240 | `fcea5dedca628b41fa43e4da2f3623d19aa48d07acbd2fa4773d6e5be073d1a2` |
| .metis-derived/50408a9ad7ef4b1bae7ab81b487140dd.bin | 599 | `7cbf848366568c5b96159be43349e8b6c092209e945758e0f65a499714f083c8` |
| .metis-remote/fba5630f29044b96b2ad189c9a349fc9.recv | 305 | `3c10c44e091912edd254668fb7ea3ceb93917c3dae13deea40efa432e5f8f0c2` |

### 接続先

- 34.170.146.252:13002

<sub>METIS writeup — 更新: 2026-11-23 23:27 JST</sub>
