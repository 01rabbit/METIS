# ラッキーセブン（Misc. / 10 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.78–87 を採用した。UserA の「seed とラベルの組でだけ出る」は解答例の設計と合わない。UserB は完結した断片を欠けていると見て 4 回誤答した。解答例は [official/](../official/README.md) にある。

- 解答者: 最終的にチームメイトが解答（手法未記録）。Daybreak は途中まで解析し誤答 4 回
- flag: `（チームメイトの正解。値は未記録）`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## Daybreak の解析（未完）
1. `model.safetensors` のヘッダを直接読むと `class_emb.weight` の形状が [11,128]。数字は 0〜9 の 10 クラスのはずなので、**隠しクラス 10** がある。`load_model` はクラス数を重みから取るので、ラベル 10 で生成できる。
2. torch / onnxruntime が無く、パッケージ追加は方針上避けたため、UNet と DDIM を numpy で再実装（analysis/np_gen.py）。0.3 秒/枚。
3. ラベル 10 → 「h1d / d3n」（= h1dd3n）の文字タイル。
4. 数字 7 は約 1 割の確率で「_c1 / s」のタイル（2 行目は中央の s だけ）。他の数字では出ない（0〜9 を各 32 seed で確認）。
5. torch の乱数（mt19937 + 16 個単位の Box-Muller）を numpy で再現（analysis/torchrng.py、seed 0 の先頭 -1.1258… が一致）、ブラウザ版の mulberry32（analysis/jsrng.py）も再現。どちらでも 7 のタイルは同じ。
6. ONNX の初期化子を protobuf 直読みで比較（analysis/onnxw.py）。GroupNorm が Mul/Add に畳み込まれている以外は同一 → Web 版と Python 版でモデル差なし。
7. 途中予測 x0 の推移、SDEdit の繰り返しでも 2 行目の左右の文字は現れなかった。

## 提出（すべて incorrect）
- ⟦answer:writeups/mod-u25-2026/10-lucky-seven/writeup.md#1⟧（10:35）
- ⟦answer:writeups/mod-u25-2026/10-lucky-seven/writeup.md#2⟧（10:36）
- ⟦answer:writeups/mod-u25-2026/10-lucky-seven/writeup.md#3⟧（10:38）
- ⟦answer:writeups/mod-u25-2026/10-lucky-seven/writeup.md#4⟧（10:38）

## 反省
- README の「中括弧内は英小文字・数字で `_` が 1 つ」に合わせて欠けた文字を推測で埋めたが全滅。見えている文字だけで確定できないときは、推測を重ねず別経路（トリガーとなる入力条件の特定）を先に探すべきだった。
- 最終的な正解と手法はチームメイト側で未記録。
