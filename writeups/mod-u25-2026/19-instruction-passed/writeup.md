# 通ってしまった指示（Crypto / 20 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.13–18 を採用した。チームの記録の正規形（JSON・base64）が解答例の正規形（| 区切り・epoch・qty4・hex）と食い違う。解答例は [official/](../official/README.md) にある。

- 解答者: Codex レーンが独立に取得。提出時は既にチーム正解
- flag: `⟦answer:writeups/mod-u25-2026/19-instruction-passed/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## 解き方（Codex）
- spec.md の正規形と key.hex で全 300 件の HMAC-SHA256 タグを再計算 → 6 件が不一致。
- verify.debug.log の Base64 値は HMAC の先頭 2 バイト（REJECT 例も含む）→ 本番の検証器は**先頭 2 バイトだけ**比較していた。
- 全体タグは不一致だが先頭 2 バイト（c128）が一致する記録はただ 1 件、ref 7379_78b5_ee25。

## 提出
- ⟦answer:writeups/mod-u25-2026/19-instruction-passed/writeup.md#1⟧ → already_solved（10:12）
