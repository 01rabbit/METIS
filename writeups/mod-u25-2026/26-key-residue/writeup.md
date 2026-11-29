# 鍵の残滓（Programming / 30 点）

- 解答者: Codex レーン + Claude solver → Daybreak がエスクロー照会・復号・提出
- flag: `⟦answer:writeups/mod-u25-2026/26-key-residue/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: artifacts/（ある場合）

## 解き方
1. 配布バイナリは `fflush` の直後にそのまま `free` しており、ソースの memset 消去が最適化で消えている（CWE-14）。
2. heapdump.bin: ヒープ基底 0x555555559000 として safe-linking（next ^ (addr>>12)）を解くと tcache の鎖 0x3b0 → 0x380 → 0x350 → 0x320。
3. 0x3b0 の後半 16 バイトが session_log の session 50 の nonce の後半と一致 → 対象は session 50、2 番目に新しい 0x380 が鍵チャンク。前半 16 バイトは tcache の next/key で上書きされているので、生存領域の prefix cache（0x2a0）から補う。
   鍵材料 = 5b775a28c52452ed69c40d3bbbf23f6e5a60b95dba564876e8fccd6b5d960c46
4. エスクロー `POST http://programming-02.ctfd.contest/verify {"key": …}` → `{"status":"OK","session_key":"c8b26a61…4b7b"}`（1 回で成功）。
5. capture.pcap の 1 ストリームを TCP 順に結合: 長さ 0x0c3f + 暗号文+タグ。AES-256-GCM、IV = session 50 の nonce の先頭 12 バイト（04e40b6ecbc7a60498aee14b）でタグ検証が通る。
6. 平文は TLV（種別 1B、可変長整数の長さ）。種別 0x04 が flag。

## おとり
- 種別 0x03 の ⟦answer:writeups/mod-u25-2026/26-key-residue/writeup.md#2⟧（監査メモで未使用とされる種別）。

## 提出
- ⟦answer:writeups/mod-u25-2026/26-key-residue/writeup.md#1⟧ → correct（10:08）
