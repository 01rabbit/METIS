# ラッキーセブン (Misc., 10)

ある開発者が、手書き数字(0〜9)の画像を生成するAIモデルを公開し、ブラウザ上で試せるデモ(web/index.html)も併せて公開した

ところが利用者から、ごくまれに数字ではない画像が出てくるという報告が寄せられている。開発者は「0〜9の10種類の数字だけを学習させたので、数字しか描けないはずだ」と言っているが、このモデルには何かが仕込まれているらしい。デモを調査し、隠された情報を取り出せ。なお、調査の対象は、本問題の配布ファイル(モデルとデモ)に限る。

デモ(web/index.html)は、ブラウザで開くだけで動く(推論ライブラリ(ONNX Runtime Web)をインターネットから読み込むため、インターネットへの接続が必要である)。同じモデルをコマンドラインで動かすPython版(python/)も同梱している(Python 3.10以上と、torch・safetensors・Pillow・numpyが必要。GPUは不要。CPUのみで動作する)。どちらを使ってもよい。

Python版の実行にはPython 3.10以上と、torch・safetensors・Pillow・numpyが必要である(GPUは不要。CPUのみで動作する)。Pythonの環境がない場合は、ブラウザ版(web/index.html)を使え。推論ライブラリ(ONNX Runtime Web)をインターネットから読み込むため、インターネットへの接続が必要である。


配布ファイル: 
* **README.txt**
* **web.zip**
	* **web/index.html**
	* **web/model.onnx**
	* **web/sampler.js**
* **python.zip**
	* **python/generate.py**
	* **python/model.py**
	* **python/model.safetensors**

解答形式: FLAG{...}

(例: ⟦answer:writeups/mod-u25-2026/10-lucky-seven/statement.md#1⟧)


connection_info: None
