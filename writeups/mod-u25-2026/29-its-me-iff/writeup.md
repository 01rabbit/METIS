# おれだよオレオレ（Crypto / 30 点）

> 公式解答例と照合（2026-11-30）: この問題は解答例 p.19–34 を採用した。UserB は囮を「タグが合わない」で判断したと書くが、秘密を知らずに確かめられない。解答例は GCM の検証で決め、格子も LLL だけで解く。解答例は [official/](../official/README.md) にある。

- 解答者: Claude solver（ctf-crypto）→ Daybreak 提出（Codex も並走、途中停止）
- flag: `⟦answer:writeups/mod-u25-2026/29-its-me-iff/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: analysis/（ある場合）

## 解き方（solver）
1. nonce モデル k = A + e、A = SHA512('IFF-NONCE-SALT/v1' || msg) mod n、h = SHA256(msg) mod n、曲線 brainpoolP256r1。e = s⁻¹·r·d + (s⁻¹·h − A) mod n。
2. 署名時間に e のビット長が漏れる。ドリフト補正: track.jsonl から距離を補間し、t_hash − 2R/c の窓中央値が t_sign の窓中央値と相関 0.996（比 約 1.0685）。残差 = t_sign − 1.0685·drift。
3. 残差の小さい 70 サンプルを e < 2^250 と仮定し、HNP 格子（fpylll、LLL + BKZ-20、sandbox 内）で d を復元。d·G == Q で確認。
4. 見えている 4 件の記録はおとり（どの秘密長でもタグが合わず、ident に ⟦answer:writeups/mod-u25-2026/29-its-me-iff/writeup.md#2⟧）。auth_capture.pcap 末尾の zlib（78 9c）を展開すると 5 件目: `cmd=iff_handshake;id=7F3A;role=guest`、タグ、secret_len 20。
5. SHA-256 の長さ拡張攻撃で `;role=master` を付けたタグを偽造。
6. 鍵 = SHA256(d (32B BE) || 偽造タグ)、flag.enc を AES-256-GCM で復号（タグ検証成功）。

## おとり
- ⟦answer:writeups/mod-u25-2026/29-its-me-iff/writeup.md#2⟧

## 提出
- ⟦answer:writeups/mod-u25-2026/29-its-me-iff/writeup.md#1⟧ → correct（10:09）
