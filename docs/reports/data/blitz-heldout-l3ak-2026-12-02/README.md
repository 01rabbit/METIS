# blitz held-out 計測データ（L3akCTF 2026、2026-12-02）

`docs/reports/blitz-heldout-l3ak-2026-12-02.md` の各実行の report.json。解答の文字列は含まず、ホームのパスは `~` に置き換えてある。

| ファイル | 内容 | 扱い |
| --- | --- | --- |
| h1-l3ak-opus-60.json | 60 秒、v16 と同じ設定 | 無効（06-bosh が基盤の不備で解けた。報告書を参照） |
| h2-l3ak-opus-60.json | 60 秒、bosh を直した後 | 参考（他の 6 問のサーバーに h1 の状態が残っていた） |
| h4-l3ak-opus-60-s2-900.json | 二段構え、900 秒 | 繰り返しの試行（同じ 10 問の 4 回目）。サーバーは作り直したが、solver の一時領域とサーバーの外部通信の隔離は修正前 |

- 問題集の識別子（suite_digest）は 3 回とも同じで、問題文と配布物は変えていない。変えたのは問題サーバーの構成だけである。
- `revision.src_dirty` が true なのは、計測時点で `src/metis/evaluation/blitz.py` の変更（L3AK の接頭辞、ループバックの直接接続、中継の案内文）がコミット前だったため。変更は同じ PR に含めた。
- h3（二段構えの 1 回目）は、サーバーに前の実行の状態が残っていると気づいて 1〜2 分で止めた。報告は作られていない。見積もり費用は 0.79 ドル。
- 照合データ、問題集、問題サーバーの構成は、リポジトリの外（`~/.local/share/metis/blitz/`）に `scripts/blitz_l3ak_suite.py` で作る。修正後の版は、上流のコミット、ファイルのハッシュ、実効設定、イメージ ID、隔離試験の結果を `infra/l3akctf-2026-heldout/manifest.json` に残す。h1〜h4 の時点ではこの manifest は無かった。
- `infra-manifest-after-fix.json`：修正後の構成で問題サーバーを作り直したときの manifest（隔離試験 42 項目すべて通過）。この構成での計測はまだ無い。
