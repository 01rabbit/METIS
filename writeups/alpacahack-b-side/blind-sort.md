# Blind Sort

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily B-SIDE remaining |
| 問題番号 | blind-sort |
| カテゴリ | Pwn |
| 配点 | 1 |
| 状態 | 調査中 |
| Flag | - |
| タグ | pwn, cpp, std-sort, undefined-behavior, rop, handoff |
| 問題URL | https://alpacahack.com/daily-bside/challenges/blind-sort |
| METIS run | `fa2972b34f1c4944a2d6518cd8f0d718` |

## 概要

std::sort の比較器が入力文字ごとに真偽を返し、strict weak ordering を満たさないため、libstdc++ の unguarded partition / heap sort が配列外のスタック領域までバイトを並べ替える。公開済み write-up と配布ソース・ELF を照合し、公式提出用候補を準備したが、ブラウザ制御ホストが利用不能で公式 verdict は未取得。

## 解析

配布物 SHA-256 は 389b6bfdb1d2f6728683556c0171d4bb1b8b57f5158dad01b6ca9e488d0006f2。chall.cpp は 32 バイトを std::array<char,0x20> に読み、比較のたびに cin.get() == 'r' を返す。ELF は x86-64 PIE、NX、GNU_RELRO、stack canary import があり、unguarded_partition と unguarded_linear_insert のシンボルを保持する。長さ 0x20 は libstdc++ の insertion-sort threshold 16 を超えるため introsort に入り、比較応答列で cut/last を配列外へ進めた後、depth limit 到達時の heap sort でスタック上のバイト順列を作れる。公開 write-up の実測では array+0x30、+0x48、+0x98 に libc/stack 関連ポインタがあり、入力側に pop rdi; ret、/bin/sh、system、PIE 内 ret の下位バイトを置いて移動する。ASLR の未制御 12 bit は反復試行で当てる設計。

## 解法

公式ページは browser submission。METIS run fa2972b34f1c4944a2d6518cd8f0d718 で prepare-browser 済み。候補は .metis-state/work/blind-sort.candidate に保存済みなので、サインイン済みブラウザで https://alpacahack.com/daily-bside/challenges/blind-sort の flag フォームへ同ファイルの1行を一度だけ送る。画面の verdict を確認後、正解なら `.venv/bin/metis web attest fa2972b34f1c4944a2d6518cd8f0d718 --verdict correct --evidence '画面に表示された正解文言' --candidate-file .metis-state/work/blind-sort.candidate`、不正解なら verdict を incorrect にして記録する。候補根拠は配布物と一致する公開 write-up の公式成功記録。ローカル exploit を再実行する場合の初期32バイトは 8b 97 c3 2f 54 cf 50 27 b8 18 と 0x61×22、続けて write-up 記載の比較応答列を送り、シェル取得後に `ls . /; cat fl*; cat /fl*; exit` を送る。現行インスタンス endpoint は未払い出しであり、ネットワーク接続は行っていない。

## 学び・再利用できる手法

- **入力制御 comparator による std::sort 範囲外並べ替え**（pwn）: 比較結果を入力で制御し、unguarded partition で処理範囲をスタック上へ拡張して heap sort のバイト移動を ROP 配置に使う。
  - 適用条件: libstdc++ の実装・最適化・配列長・フレーム配置が一致し、比較器が strict weak ordering を満たさない結果を外部入力で選べること。

## METISの記録

- 期間: 2026-11-29 07:47 JST 〜 2026-11-29 07:49 JST
- 使用アクション数: 13（official_flag_submission_browser ×1, read_only_artifact_analysis ×12）

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 07:49 JST | pending | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 370,276 | `d8f4ce7010b950aaa406aba2eaf457bf7b640cddf3c86e41d7e34390532342a0` |
| 01-00-blind-sort.tar.gz | 7,055 | `389b6bfdb1d2f6728683556c0171d4bb1b8b57f5158dad01b6ca9e488d0006f2` |
| .metis-derived/6368402af9394e1c9bca68867f46bed1.bin | 30,720 | `fadec1d105cb0c6bca8ff34f50bc3f09162128f4369ae47f4dfd82393559f25c` |
| .metis-derived/a818732f06be4e1aa74b75b251ef7a01.bin | 25,048 | `ff1da75c63dc3d26f1555060daecb4ecb4d706b0942ee6e87d69ea50268908eb` |

<sub>METIS writeup — 更新: 2026-11-29 07:50 JST</sub>
