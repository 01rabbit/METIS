# Hennessy

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | hennessy |
| カテゴリ | crypto |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/hennessy.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | aes, sbox-collision, key-schedule |
| 問題URL | https://alpacahack.com/daily-bside/challenges/hennessy |
| METIS run | `08fe11783a744181a1dd4b3766de9fd3` |

## 概要

逆 S-box をランダムな写像に差し替えた AES の復号オラクルから、衝突の等値類を手掛かりに最終ラウンド鍵を 1 バイトずつ復元する。

## 解析

復号の最初の InvSubBytes の入力は、暗号文バイト x と最終ラウンド鍵バイト k の XOR になる。公開された inv_Sbox は衝突を持つので、x を 0〜255 で動かしたときの応答の等値類は inv_Sbox[x^k] の等値類と一致する。

## 解法

16 バイトそれぞれについて 256 通りの暗号文を 1 回の書き込みでまとめて送り（計 4096 問い合わせ）、応答の等値類と k=0..255 の候補を照合して鍵バイトを一意に決めた。鍵スケジュールを逆算してマスター鍵を求め、TESTER を暗号化した値を check に送るとフラグが返った。

## 使用したスクリプト

- [solve_pipe.py](files/hennessy/solve_pipe.py)

## 学び・再利用できる手法

metis remote pipe の solver は stdout がサーバーへの送信になる。答えは stderr に出す。

- **S-box の衝突による等値類で AES のラウンド鍵バイトを特定する**（crypto）: S-box が全単射でないと、入力 x^k が衝突する 2 つの x は同じ出力になる。応答の等値類を公開写像の等値類と比べれば k が決まる。
  - 適用条件: S-box（または逆 S-box）が公開されたランダム写像で、1 バイトだけ変えた問い合わせを何度も送れる

## 参考

- https://alpacahack.com/daily-bside/challenges/hennessy

## METISの記録

- 期間: 2026-11-29 08:27 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,753 | `89dbab9a5b38a9821d637ad273876b243673bc917fcd134cf53640979836b6fb` |
| 01-00-hennessy.tar.gz | 4,056 | `83c5db963c48271c74fb4e96d9f1ad531a9060506ff4857db476ccb89a92ad71` |
| .metis-remote/33f6df18e3f148399d022af9edfacc33.recv | 201,992 | `c3798be15954a6340396ca853bb2fa0e20648469b692a03034639f54dbdb2075` |

### 接続先

- 34.170.146.252:25424

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
