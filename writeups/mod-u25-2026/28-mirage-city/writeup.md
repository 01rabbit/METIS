# 蜃楼海市（Web / 30 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.277–282 を採用した。チームの記録はブロックリストの語を誤記した（解答例は __ と open/import 等）。解答例は [official/](../official/README.md) にある。

- 解答者: チームメイトが解答（手法未記録）
- flag: `（未記録）`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## Claude 側の調査（未解決のまま、チームが正解）
- POST /（`template`）の `{{…}}` を独自の制限付き評価器で評価。使える名前は name, dept, greet, str, len, range のみ。属性・添字・比較・内包などは不可。
- 部分文字列のブロックリスト: `__`, input, compile, eval, exec, open, import, os, system（文字列リテラル内でも拒否）。
- 二次評価なし、他の区切り記法なし、追加フォーム項目でプレビュー値は変わらない。27 個の GET パスはすべて 404。約 840 語の名前総当たりでも新しい名前なし。
- Claude の solver が Claude sandbox 内から叩くと awselb の 404 になる（プロキシ経由で Host 振り分けが外れる）。metis web を sandbox 対象外で単独実行すれば正常。
- 試行のバッチファイルは analysis/b28*.json、名前リストは b28*.names。
