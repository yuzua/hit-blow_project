# hitNbrow

- documents\interface.md
    - ゲームマスタ、AIプレイヤー間のWebsocket通信スキーマ

- documents\実装範囲\実装範囲_プレイヤー視点.pdf
    - ゲームマスタ、AIプレイヤー間の処理シーケンス

- GameClient
    - GameClient\HitAndBlowClientUI
        - 画面UIでゲームマスタとHitAndBlowを実施できるクライアント。作ったプレイヤーの動作確認時等で利用可
    - GameClient\HitAndBlowAIPlayer
        - JAVAで実装された、プレイヤーのスケルトン。自由に変更等使ってもよい
    - GameClient\package
        - ビルド済みの画面UI、プレイヤーのスケルトン、run.bat、ai_run.batで実行

- GameMaster
    - Pythonで実装された、ゲームマスタ。作ったプレイヤーの動作確認で利用可能
    - GameMaster\README.mdを参照
    - Linux環境などではPythonの仮想環境で実行する、Windowsでは仮想環境でなくてもよい
    - tester\random_tester.html
        - JavaScriptで実装された、プレイヤーのスケルトン。自由に変更等使ってもよい

 - viewer
    - プレイヤー同士の対戦の状況を可視化するビューア。対戦の観戦に使用する
   
- demoAi_ver_0_1
    - Pythonで実装された、プレイヤーのスケルトン。自由に変更等つかってもよい

# アイテム
## Target
* 初手宣言
    * 成功
        該当桁の数字以外排除(504/5040)
    * 失敗
        宣言された数字を含む候補を除外(3024/5040)  
## High or Low  
* 使用する必要なし  
    * H2L2(2400通り)
    * H1L3(1200通り)
    * H3L1(1200通り)
    * H0L4(120通り)
    * H4L0(120通り)
            ※初回使用時想定  
    H2L2にしない理由がない。  
## Shuffle  
* Targetを使用された2ターン後or先行3ターン目or後攻2ターン目
* 対策  
    HitでもBlow扱いして推察する配列を用意  
## Change  
* Shuffleの次のターン  
* 対策  
    今ある候補から変更した桁のHighすべて（またはlow）を候補に追加。候補からHorLの逆の候補は除外。  
## 総括
正しい情報からのみ候補を絞っていく配列、Shuffle対策用にHitをBlow扱いする配列、H2L2であると仮定して絞る配列(指名する4桁はこれに準拠)、Shuffle対策用かつH2L2仮定した配列。これら４つの配列を用意する。  
