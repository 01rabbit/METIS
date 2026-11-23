# jinjail

| 項目 | 内容 |
| --- | --- |
| 大会 | AlpacaHack Daily |
| 問題番号 | jinjail |
| カテゴリ | misc |
| 配点 | 1 |
| 状態 | 解決済み（公式判定で正解: 2026-11-24 07:27 JST） |
| Flag | `⟦answer:alpacahack-daily/jinjail.md#flag⟧` |
| Flag照合 | 公式判定で正解した文字列と一致 |
| タグ | jinja2, ssti, sandbox, python, jail |
| 問題URL | https://alpacahack.com/daily/challenges/jinjail |
| METIS run | `61a0b5ab5a1d4214a90ed3b6c04af3f4` |

## 概要

Jinja2 3.1.6 の SandboxedEnvironment に、__str__ で空白を落とす str サブクラス（strip/lstrip/rstrip）が filter として登録されている。sandbox の getitem は属性名の安全確認を元の引数で行い、実際の getattr には str(argument) を使うため、" __globals__"|lstrip で先頭 _ の検査をすり抜けられる。

## 解析

SandboxedEnvironment.getitem(obj, argument) は obj[argument] が失敗すると、argument が str なら attr = str(argument) で getattr し、is_safe_attribute(obj, argument, value) で検査する。検査に渡るのは元の argument なので、先頭に空白を付けた " __globals__" は startswith('_') にも UNSAFE_FUNCTION_ATTRIBUTES にも当たらない。一方 lstrip サブクラスの __str__ は空白を除いた "__globals__" を返し、getattr は本物の dunder を取る。関数オブジェクトは添字アクセスできず TypeError になるので、必ずこの fallback 経路に入る。

## 解法

{{ lipsum[" __globals__"|lstrip]["os"].popen("cat /flag-*.txt").read() }} を 1 行送る。lipsum は jinja2.utils.generate_lorem_ipsum で、その __globals__ に os がある。popen は unsafe_callable 印が無いので sandbox の call 検査も通る。

## 使用したスクリプト

- [jinjail-solver.py](files/jinjail/jinjail-solver.py)

## 学び・再利用できる手法

- sandbox が検査に使う値と実際のアクセスに使う値が別の変換を経ていないかを見る（検査時と使用時の不一致）
- ユーザー定義の str サブクラスの __str__ は、str(x) を挟む全ての経路で値を書き換えられる
- Jinja2 の getitem は文字列キーで属性へ fallback する

- **Jinja2 sandbox getitem: str subclass __str__ mismatch bypasses underscore check**（misc）: SandboxedEnvironment.getitem は安全確認を元の引数で、getattr を str(引数) で行う。__str__ を上書きした str サブクラスを属性名に使うと、検査は通る別名が実際には dunder 属性として解決される。
  - 適用条件: Jinja2 SandboxedEnvironment で、テンプレートから __str__ を上書きした str サブクラスを作れる（filter や global として登録されたクラスなど）。

## METISの記録

- 期間: 2026-11-23 23:52 JST 〜 2026-11-24 07:27 JST
- 使用アクション数: 21（official_flag_submission_browser ×1, read_only_artifact_analysis ×15, remote_service_solver_pipe ×2, sandboxed_dynamic_execution ×3）
- 判定方式: official_browser_observed

### 提出履歴

| 時刻 | 判定 | 回数 |
| --- | --- | --- |
| 2026-11-24 07:27 JST | correct | 1 |

### 配布ファイル・取得データ

| ファイル | サイズ | SHA-256 |
| --- | --- | --- |
| 00-problem.html | 385,782 | `471250ce3c7a98da396ecfa4662b79c4d6ab30bb9f24f29517080e6b30ee25a7` |
| 01-00-jinjail.tar.gz | 744 | `0875fd3965676286447dd77bbeae4b412d9d24bfc1057d032a6edb1451247522` |
| .metis-derived/71ab3fdf0e71486a88f20fd803850e6b.bin | 10,240 | `74a4f47991d9ea11e75245d8f4c2c6a055727343ba072892409aa88ba9dee86e` |
| .metis-derived/a7a322cefd4a41e4808221646fdf9507.bin | 451 | `7c04f9e78efe35abc85a99b9323aa5995305f79295b2320cf5295d95f93f2b3a` |
| .metis-derived/dddea9c75d5b46cb865370021498bbbf.bin | 10,240 | `74a4f47991d9ea11e75245d8f4c2c6a055727343ba072892409aa88ba9dee86e` |
| .metis-remote/544b684cf4634f25a24b9248873d9068.recv | 53 | `e7bc2a099559e0ba9580ec5dd8b6a8fc5af64de0e7d9b4a42d1e0c7582b1337d` |

### 接続先

- 34.170.146.252:31519

<sub>METIS writeup — 更新: 2026-11-24 07:28 JST</sub>
