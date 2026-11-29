## 配布ファイル

同じモデルを、ブラウザ版とPython版の2つの形式で配布する。どちらを使ってもよい。

- ブラウザ版(`web/`)
  - `index.html` — 生成画面(デモ)
  - `sampler.js` — 推論スクリプト
  - `model.onnx` — 学習済みの重み(ONNX形式)
- Python版(`python/`)
  - `model.py` — モデル定義
  - `generate.py` — 推論スクリプト
  - `model.safetensors` — 学習済みの重み

## 実行方法

### ブラウザ版

`web/index.html`をブラウザ(Chrome、Edge等)で開く。モデルファイルの選択を求められたら、同じ`web/`フォルダの`model.onnx`を選択せよ。推論ライブラリ(ONNX Runtime Web)をインターネットから読み込むため、インターネットへの接続が必要である。

### Python版

Python 3.10以上と、`torch`・`safetensors`・`Pillow`・`numpy`が必要である(GPUは不要。CPUのみで動作する)。`torch`はCPU版の配布元から入れると容量を抑えられる。`python/`フォルダに移動してから実行せよ。

```
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install safetensors Pillow numpy
cd python
python generate.py --digit 7 --seed 1 --out seven.png
```

## Flag提出形式

`FLAG{...}` の形式で提出せよ。中括弧の中は英小文字・数字からなり、途中に `_` が1つだけ入る(例: `⟦answer:writeups/mod-u25-2026/10-lucky-seven/files/README.txt#1⟧`)。
