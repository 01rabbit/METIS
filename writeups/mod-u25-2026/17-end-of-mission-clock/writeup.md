# ミッション時計の果てに（Forensics / 20 点）

- 解答者: Claude solver（ctf-rev）が独立に取得。提出時は既にチーム正解
- flag: `⟦answer:writeups/mod-u25-2026/17-end-of-mission-clock/writeup.md#1⟧`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: artifacts/（ある場合）

## 解き方（solver、静的解析のみ）
- Ghidra（Windows 版）で main（FUN_1400085c0）: `for(; clock != -1; clock++)` の中で状態を `state = bitperm(state, table) ^ 0x3d61108f81f034e3` と更新し、ループ後に 212 バイトの blob を splitmix 系の鍵ストリームで XOR 復号。
- 初期状態 0x1e30cbb2d857f90b、初期 clock 0x054a2fb1。状態更新は GF(2) 上のアフィン写像なので、2^64−1−clock0 乗を二乗法で計算（artifacts/s17.py）。最終状態 0x7e32aacd8b4db88f。
- 復号結果は日本語の指令文で、末尾に認証符号として flag。実行はしていない。

## 提出
- ⟦answer:writeups/mod-u25-2026/17-end-of-mission-clock/writeup.md#1⟧ → already_solved（10:20）
