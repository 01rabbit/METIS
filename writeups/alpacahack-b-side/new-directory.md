# New Directory

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack B-SIDE |
| 問題番号 | new-directory |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-29 09:22 JST） |
| Flag | `⟦answer:alpacahack-b-side/new-directory.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | cgroup, virtual-filesystem, linux |
| 問題URL | https://alpacahack.com/daily-bside/challenges/new-directory |
| METIS run | `690b85a43e944defbf32fc5c056b0878` |

## 概要

os.mkdir で作ったディレクトリに通常ファイルがあればフラグが出る。privileged コンテナなので cgroup v2 の下に作れば、制御ファイルが自動で現れる。

## 解法

パスに /sys/fs/cgroup/x を送った。mkdir した瞬間に cgroup.procs などのファイルが生成され、Unbelievable! とフラグが表示された。

## 学び・再利用できる手法

- **作った瞬間にファイルが入る仮想ファイルシステムのディレクトリ**（misc）: cgroupfs（cgroup v2）では mkdir すると cgroup.procs などの制御ファイルが自動で作られる。sysfs や configfs にも似た挙動がある。
  - 適用条件: 新しいディレクトリが空でないことを求められ、root で書き込める cgroup などの仮想ファイルシステムがある

## 参考

- https://alpacahack.com/daily-bside/challenges/new-directory

## METISの記録

- 期間: 2026-11-29 08:35 JST 〜 2026-11-29 09:22 JST
- 使用アクション数: 4（official_flag_submission_browser ×1, read_only_artifact_analysis ×1, remote_service_solver_pipe ×1, sandboxed_dynamic_execution ×1）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-29 09:22 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 369,870 | `9ab60024f6172154a29024f397ec459728629ea19ace926b72877571b2ea9a79` |
| 01-00-new-directory.tar.gz | 834 | `23b50f19f63ffa27a157f7052f0f3b59c7ff6baaf81cd3b4dfcf607d13e925f8` |
| .metis-remote/6bc182cb36e84210aabd6623649fab50.recv | 78 | `9cbc21066d996c39c0577090b4a4fb122e9bdc466e12a5697bc17501e95f6d50` |

### 接続先

- 34.170.146.252:10329

<sub>METIS writeup — 更新: 2026-11-29 09:23 JST</sub>
