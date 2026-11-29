# 通ってしまった指示 (Crypto, 20)

演習中の補給指示システムに、偽の補給指示が1通紛れ込んだ疑いがある。各指示には、発信元が正規であることを示す「確認タグ」が付いている。本番の検証はこの偽造を通してしまった。

正しい規則(タグ全桁の一致)で全レコードを照合すると、記録値と一致しないレコードが複数件あり、そこには通信途上で破損し本番でも拒否された記録(ログに REJECT の例がある)も含まれる。

これらのうち、全桁では不一致なのに本番の検証を通過していた(=実際に受理された)1件が、偽造された補給指示である。本番の検証器が確認タグのどの部分を照合していたかは verify.debug.log から読み取れる。偽造レコードの ref の値を解答せよ。


配布ファイル：
* **orders.jsonl**（補給指示記録 300件）
* **key.hex**（確認タグ生成の共通鍵）
* **spec.md**（検証仕様書。確認タグの定義とログ形式）
* **verify.debug.log**（本番検証器のデバッグ抜粋。短縮MACのbase64とACCEPT/REJECT）


解答形式： ⟦answer:writeups/mod-u25-2026/19-instruction-passed/statement.md#1⟧

（例: ⟦answer:writeups/mod-u25-2026/19-instruction-passed/statement.md#2⟧）


connection_info: None
