# 刹那の偽証（Misc. / 20 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.88–91 を採用した。チームの説明（確認後に状態を書き換える）は仕組みの説明がずれている。解答例は 2 接続の二重通過を barrier で揃える。解答例は [official/](../official/README.md) にある。

- 解答者: Daybreak が独立に取得。提出時は既にチーム正解
- flag: `⟦answer:writeups/mod-u25-2026/16-false-testimony-instant/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## 解き方
- server.py（本番と同一ソース）を読むと、REQUEST の申請枠チェックが TOCTOU:
  `if not s["used"]:` → `time.sleep(0.1)` → `s["used"] = True` → `approvals.add(approver)`。
- 手順: START → STATUS で必要な二名を確認 → CHALLENGE で各決裁者の nonce を取得 → **2 本の接続から同時に** 2 人分の REQUEST → OPEN。
- R1/R2 とも「承認を受理」となり、OPEN で flag。

## METIS 上のつまずき
- `metis remote exchange` を 2 本同時に走らせると METIS が `invalid transition: executing -> executing` で拒否（1 run = 同時 1 接続）。
- `metis remote connect` を 2 本同時でも 2 本目が即終了。
- **補助の run を `metis codex intake` で作り、同じ接続先を grant して 2 本目の接続に使う**ことで解決（analysis/race16b.py）。
- connect を terminate で切ると、元の run が `executing` のまま残り `metis web submit` が拒否された → 問題を開き直した新しい run から提出。

## 提出
- ⟦answer:writeups/mod-u25-2026/16-false-testimony-instant/writeup.md#1⟧ → already_solved（10:29）
