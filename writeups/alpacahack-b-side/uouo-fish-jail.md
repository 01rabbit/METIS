# UOUO FISH JAIL

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | uouo-fish-jail |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/uouo-fish-jail.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | shell-quoting, fish, injection |
| 問題URL | https://alpacahack.com/daily-bside/challenges/uouo-fish-jail |
| METIS run | `cc9f93f1c36d407d8bc05b96cecbe784` |

## 概要

入力を Python の shlex.quote で囲んで fish -c に渡す。fish は単一引用符の中の \' をエスケープとして扱うので、引用から抜け出せる。

## 解法

入力 \'";cat /flag-*;# を送った。fish では \' が引用を閉じず、続く " の後の ; がコマンドの区切りになり、cat が実行された。

## 使用したスクリプト

- [solver.py](files/uouo-fish-ja/solver.py)

## 学び・再利用できる手法

- **シェルごとの引用規則の違いで shlex.quote を抜ける**（misc）: shlex.quote は POSIX sh の規則で引用する。fish は単一引用符内の \' と \\ をエスケープとして解釈するので、同じ文字列でも引用の終わる位置がずれる。
  - 適用条件: POSIX 向けにエスケープした文字列を、fish など規則の違うシェルに渡している

## 参考

- https://alpacahack.com/daily-bside/challenges/uouo-fish-jail

## METISの記録

- 期間: 2026-11-29 08:31 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 6（official_flag_submission_browser ×1, read_only_artifact_analysis ×2, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×2）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,784 | `f9d7872213eedc92d69aadf6dabe4aac9625c5adffa4d26c11826f04ade06834` |
| 01-00-uouo-fish-jail.tar.gz | 621 | `91b5e4ef7dab5617586f4d920e81adcb5aeaaf402c509e19a0b0afda2b1787d9` |
| .metis-remote/a12767fc1ddf4d568b9037fdfb3f0b58.recv | 34 | `3a84291ff2e41f5de01f7fe7101752e1cdc9e073275a318c43586e8f70f8234f` |

### 接続先

- 34.170.146.252:22134

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
