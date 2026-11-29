# 合言葉は、いりません（Pwn / 20 点）

- 解答者: Claude solver（ctf-pwn）が独立に取得。提出時は既にチーム正解
- flag: `⟦answer:writeups/mod-u25-2026/13-no-passphrase-needed/writeup.md#1⟧（小文字 flag{}）`
- 問題文: statement.md / 配布物: files/ / 当方の成果物: artifacts/（ある場合）

## 解き方（solver）
- Ghidra で maint_console を逆コンパイル。メニュー 1 の `self_diagnostic()` が 64 バイトのバッファに `read(0, buf, 0x100)` → スタックバッファオーバーフロー。
- 非 PIE、canary なし。どのメニューからも呼ばれない `enter_maintenance()`（0x40130b）が flag.txt を出力する。
- 送信: `1\n` の後に `'A'*72 + p64(0x40130b)`（ret2win、スタック整列の調整不要）。artifacts/a.json が送信スクリプト。

## 提出
- ⟦answer:writeups/mod-u25-2026/13-no-passphrase-needed/writeup.md#1⟧ → already_solved（10:24）
