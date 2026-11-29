# 装備品調達ライフサイクル最適化 (Programming, 10)

プレイヤーは、ある装備品の調達計画立案を担当するプランナーである。
調達計画は①構想(concept)→②研究・開発(rdte)→③量産・配備(production)→④運用・維持(om)の4フェーズから成り、各フェーズはさらに複数の並行した作業系列(レーン)に分かれる。同じフェーズ内の複数レーンは同時並行で進むが、次のフェーズに進めるのは「そのフェーズのすべてのレーンが完了してから」である。

各タスクには複数の実施方式(オプション)があり、それぞれ費用(cost)・所要期間(duration)・品質(quality、0〜100)が設定されている。さらに、一部のタスクの組はconflict(同時に選べない)・requires(片方を選ぶともう片方が固定される)という組合せ制約で結ばれており、タスクを1つだけ変更しても解決できず、関連する2つのタスクを同時に見直す必要があるケースが存在する。

プレイヤーの任務は、全タスクの品質下限・組合せ制約・予算・納期をすべて満たしつつ、できるだけコスト効率の良い計画を1つ選ぶことである(詳細な入出力フォーマット・ハード/ソフト制約の定義は配布資料`scoring_reference.txt`を参照)。



配布ファイル:
* **input.json**
* **scoring_reference.txt**

接続情報：判定エンドポイント POST **http://programming-01.ctfd.contest/submit**

※VPN接続した状態で接続ください。


提出物：JSONファイル（提出フォーマットはscoring_reference.txtを参照すること）。

※送信時はHTTPヘッダー**Content-Type: application/json**を付けること。

※提出例：curl -X POST http://programming-01.ctfd.contest/submit -H "Content-Type: application/json" -d @solution.json


解答形式： FLAG{XXXXXXXXXXXXXXXXXXXXXXXX} (半角英数記号。スコアが合格ラインに達していれば発行される)


【本問題はフィクションである】
登場する組織・人物・事案はすべて教育目的で作成した架空の設定であり、実在の組織や事案とは関係がない。


connection_info: None
