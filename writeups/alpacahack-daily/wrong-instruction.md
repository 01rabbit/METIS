# wrong instruction

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | wrong-instruction |
| カテゴリ | rev |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-23 22:37 JST） |
| Flag | `⟦answer:alpacahack-daily/wrong-instruction.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | rev, anti-disassembly, x86_64 |
| 問題URL | https://alpacahack.com/daily/challenges/wrong-instruction |
| METIS run | `67bc4668a2d44141b2c0b846a1ffe7f4` |

## 概要

anti-disassembly (jmp into 命令の途中、call rax + 戻りアドレス加算、条件分岐の二重ジャンプ) で隠された単純な検証ループを手で復号し、テーブルから入力を逆算した。

## 解析

チェック関数は ebff で ff d0 (call rax) の中へ飛び、呼び出し先は [rsp]+=5 して ret することで戻り先を 0f 0b(ud2) の後ろにずらす。ループ内の jz/jnz も 48 b9 の途中へ飛ぶ。実際の処理は cl = in[i] + 8*i + 0x37 - table[i]、全バイトのORが0なら正解。長さは60固定。

## 解法

rodata 0x2020 の60バイトを取り出し in[i] = (table[i] - 8*i - 0x37) & 0xff を計算するだけ。ディスアセンブラの出力ではなく生バイトを手で読み直すのが鍵。

## 学び・再利用できる手法

- 逆アセンブラが崩れたら生バイトからジャンプ先を計算し直す
- call/ret で戻りアドレスを書き換えるトリックに注意

- **Anti-disassembly 区間を生バイトから手復号**（rev）: 命令の途中へのジャンプや戻りアドレス加算を相対オフセット計算で追い、実際の処理を再構成して定数テーブルから入力を逆算する。
  - 適用条件: 逆アセンブル結果が不自然で、小さな検証関数と定数テーブルがある。

## METISの記録

- 期間: 2026-11-23 22:32 JST 〜 2026-11-23 22:37 JST
- 使用アクション数: 8（official_flag_submission_browser ×1, read_only_artifact_analysis ×7）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-23 22:37 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 380,795 | `7da8a1dedcb887ab369fb4c51ffd3d2f2b18ecefeaf965abc042d3fd235457eb` |
| 01-00-wrong-instruction | 16,216 | `3a1090341a95e65786c5938710a3f73ab2304b266e844acceaf216eb7e68ccee` |

<sub>METIS writeup — 更新: 2026-11-23 22:37 JST</sub>
