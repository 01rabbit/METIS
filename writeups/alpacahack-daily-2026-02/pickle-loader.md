# Pickle Loader

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 2026-02 |
| 問題番号 | pickle-loader |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 01:07 JST） |
| Flag | `⟦answer:alpacahack-daily-2026-02/pickle-loader.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | pickle, deserialization |
| 問題URL | https://alpacahack.com/daily/challenges/pickle-loader |
| METIS run | `c91cea9881f34a7a991dcf8da13f1cc9` |

## 概要

入力の hex をそのまま pickle.loads する。__reduce__ で os.system を呼ぶ pickle を送ればコマンドが動く。

## 解法

os.system('cat /flag-*.txt') を呼ぶ pickle（プロトコル 2）を hex で送った。フラグのファイル名はハッシュ付きなのでワイルドカードで読んだ。

## 学び・再利用できる手法

- **pickle.loads への入力で __reduce__ によるコマンド実行を行う**（misc）: GLOBAL posix.system と REDUCE を含む pickle は loads の時点でコマンドを実行する。
  - 適用条件: 信頼できない入力をそのまま pickle.loads している

## 参考

- https://alpacahack.com/daily/challenges/pickle-loader

## METISの記録

- 期間: 2026-11-29 00:43 JST 〜 2026-11-29 01:07 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_exchange ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 01:07 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 390,660 | `f0d3763ee2d0b1655f02a2b6a26166c936665bc0aaf3b1901ffead6c000b2f0b` |
| 01-00-pickle-loader.tar.gz | 583 | `27ad4db511fc6e1d6dc20d5cd8527994e493918c9f8641b3564d866404131bc6` |
| .metis-remote/5db0e1049ffe4e48ad730e34de23d711.recv | 33 | `14efa2bc5a0d68d17d166f61ccda843647195546c933237b1ad5cdfffb6a40c7` |
| .metis-remote/6b02c01cfa3e4b9da84523f5fddb52d3.json | 340 | `04866ce96180ac2e7a700f6911c09f4404584ab012138525394193f76a0e7d49` |

### 接続先

- 34.170.146.252:43946

<sub>METIS writeup — 更新: 2026-11-29 07:52 JST</sub>
