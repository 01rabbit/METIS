# hit-and-hit

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily 未解答 (2026-12-01) |
| 問題番号 | hit-and-hit |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-12-01 15:46 JST） |
| Flag | `⟦answer:alpacahack-daily-未解答-2026-12-01/hit-and-hit.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | misc |
| 問題URL | https://alpacahack.com/daily/challenges/hit-and-hit |
| METIS run | `3680ce6d4d204e78a58c1a3facfd2cf0` |

## 概要

利用者の正規表現で re.match(pattern, FLAG) を行い、結果に関係なく Hit!!! と返す問題。信号は照合にかかる時間だけ。前回の METIS の試行は時間差が揺らぎに埋もれて失敗していた。

## 解法

先読み (?=.{p}[C]) で文字クラス C に当たるときだけ指数的な後戻り (?:\w?){N}! が走るようにし、約 1 秒と 0.2 秒の差で 1 文字ずつ二分探索した。最初に開いた門と閉じた門の時間を測って N を決め、閾値の近くでは 3 回の多数決をとった。

## 使用したスクリプト

- [solve.py](files/hit-and-hit/solve.py)

## 学び・再利用できる手法

- **先読みで門を作り、当たりのときだけ ReDoS を起こす**（misc）: 照合時間しか分からない正規表現オラクルでは、(?=.{p}[C]) の先読みの後に指数的な後戻りを置く。文字が C に入るときだけ時間がかかるので、文字クラスの二分探索で 1 文字ずつ求まる。網の揺らぎより十分大きい差（1 秒程度）になるよう N を較正し、閾値の近くでは多数決をとる。
  - 適用条件: 任意の正規表現を秘密文字列に対して実行させられ、結果は返らないが応答時間は観測できる

## METISの記録

- 期間: 2026-12-01 15:15 JST 〜 2026-12-01 15:46 JST
- 使用アクション数: 7（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×4）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-12-01 15:46 JST | correct | 1 |

### 仮説の変遷

| 時刻 | 状態 | 仮説 | 根拠 |
| --- | --- | --- | --- |
| 2026-12-01 15:28 JST | supported | app.py ignores re.match result and prints Hit!!! always; oracle is match time only. Gated exponential backtrack per FLAG position with binary search over char codepoints recovers the flag in one TCP connection. | Sandbox calib: gate open ~0.9-1.1s at N=26, closed ~0s; e2e fake flag 19 inner chars recovered exactly in 69 s with local pipe |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 391,941 | `3766dc31733fca33da6927ee3a52da355199667992e13379ecd0295c07c7e54d` |
| 01-00-hit-and-hit.tar.gz | 599 | `898b593ea4fc7f5f99cdec387839780cf456016fbce93877707ffe607790bca9` |
| .metis-added/app.py | 193 | `edc546fc1ffacf5c5442ae19075bd09ecaccadef1d7d62b69deedd146a5e23e4` |
| .metis-added/solve.py | 2,115 | `a1c5202257b23a8be64a958ce82402edc92f83eff5b146d351f80d3f263ec3d3` |
| .metis-added/driver.py | 549 | `83c00f1f369fc62fee51123a93fa2b53a5938eefa7919f4c46fe6e5d06a9f56d` |
| .metis-added/calib.py | 297 | `d92d8b6241ede58e8c3ff02cb5d308bd9d6f51f337fdc98ac64c7a6573e456d9` |
| .metis-added/calib-2.py | 396 | `b26261595013d71c8ccf3f756041fd2d2fc5f54bf5aee65156d0fe6185b49cfc` |
| .metis-added/calib.sh | 38 | `b19b38eb20e79b5dd96fb83f24b9aae2d227ca4de91a7c56c262f981c7c10a0a` |
| .metis-added/e2e.py | 3,146 | `ca07faa0fccc95e512c72cdc02fedad8bcb95e9084fb6d089f509b9a9d41e1d6` |
| .metis-added/e2e2.py | 3,338 | `b4cba626ad153cea532844079a45ab0719f6a8a7e9455c2fe7d7cd507ae38b73` |
| .metis-remote/6baed797afcb451caa3d319a3ec26cb0.recv | 1,393 | `5420936df9334e345857aaf6a432ada6e128b58ca908f7e5b4f520e5ad036c71` |

### 接続先

- 34.170.146.252:49860

<sub>METIS writeup — 更新: 2026-12-01 15:48 JST</sub>
