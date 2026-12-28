# Discord を Claude Code Channels に接続する手順

> Discord Developer Portal で Bot を作成し、Claude Code の公式 discord channel プラグインとペアリングして、Discord の DM から自分のローカル Claude Code セッションへメッセージを push できるようにする。外出先からスマホの Discord で自宅マシンの実ファイルを操作させる用途。

- **作成日**: 2026-07-07
- **環境**: macOS / Chrome (Discord Developer Portal) + Claude Code CLI v2.1.202 + Bun 1.3.7
- **ステップ数**: 10

## 目次

1. [前提条件を確認する](#step-1)
2. [Discord Developer Portal で新しいアプリケーションを作成](#step-2)
3. [Bot トークンを取得する](#step-3)
4. [Message Content Intent を有効化する](#step-4)
5. [OAuth2 URL Generator で招待URLを作りサーバーに追加](#step-5)
6. [Claude Code に discord プラグインを導入](#step-6)
7. [Bot トークンを登録する](#step-7)
8. [--channels フラグ付きで Claude Code を再起動](#step-8)
9. [アカウントをペアリングして allowlist で固める](#step-9)
10. [動作確認](#step-10)

---

<a id="step-1"></a>

## STEP 1 — 前提条件を確認する

**操作:** `bun --version ; claude --version`

Channels はリサーチプレビュー機能。以下を満たすこと。① Bun がインストール済み（`bun --version`）。② Claude Code が v2.1.80 以上（このマシンは 2.1.202）。③ 認証が claude.ai / Console API（Bedrock・Vertex・Foundry は非対応）。④ プラン。個人 Pro/Max は既定で利用可、Team/Enterprise は Owner が claude.ai の Admin settings → Claude Code → Channels で有効化が必要。⑤ マーケットプレイス `claude-plugins-official` が登録済み。

> **メモ:** このマシンでは Bun 1.3.7 / claude 2.1.202 / marketplace 登録済み を確認済み。

---

<a id="step-2"></a>

## STEP 2 — Discord Developer Portal で新しいアプリケーションを作成

**操作:** `open https://discord.com/developers/applications → 「新しいアプリケーション」`

**URL:** https://discord.com/developers/applications

Discord にログインした状態で Developer Portal を開く。右上の「新しいアプリケーション（New Application）」をクリック。モーダルでアプリ名（例: Claude Code Channel）を入力し、『Discord Developer ToS と Developer Policy に同意する』にチェックを入れて「作成」。アプリ名は後から変更できる。

> **メモ:** ToS 同意チェックは本人の同意事項。初回アクセス時は「利用理由」オンボーディング画面が挟まる場合があり、その際は『Botを作成したい』を選ぶかスキップして良い。

---

<a id="step-3"></a>

## STEP 3 — Bot トークンを取得する

**操作:** `左メニュー Bot → 「Reset Token」→ 表示された値をコピー`

作成したアプリの左メニュー「Bot」を開く。必要ならユーザー名を設定。「Reset Token（トークンをリセット）」をクリックすると Bot トークンが一度だけ表示されるので、その場でコピーする。この値は後の `/discord:configure` で使う。

> **メモ:** ★機密情報。トークンはパスワード相当。公開リポジトリ・チャット・スクショに絶対に貼らないこと。漏れたら同画面で再度 Reset Token すれば旧トークンは無効化される。

---

<a id="step-4"></a>

## STEP 4 — Message Content Intent を有効化する

**操作:** `Bot ページ → Privileged Gateway Intents → 「Message Content Intent」を ON`

同じ Bot ページを下にスクロールし、「Privileged Gateway Intents」セクションの「Message Content Intent」トグルを ON にする。これが無いと Bot がメッセージ本文を読めず、ペアリングもチャットも機能しない。変更後は「変更を保存」を押す。

> **メモ:** 3 つある Intent のうち必要なのは Message Content Intent のみ。

---

<a id="step-5"></a>

## STEP 5 — OAuth2 URL Generator で招待URLを作りサーバーに追加

**操作:** `左メニュー OAuth2 → URL Generator → scope=bot + 権限選択 → URLを開いてサーバー選択`

**URL:** https://discord.com/developers/applications

左メニュー「OAuth2」→「URL Generator」を開く。SCOPES で `bot` にチェック。続いて表示される BOT PERMISSIONS で次の6つを有効化: View Channels / Send Messages / Send Messages in Threads / Read Message History / Attach Files / Add Reactions。ページ下部に生成される URL をコピーしてブラウザで開き、Bot を追加したい自分のサーバーを選んで「認証」する。

> **メモ:** サーバー選択は本人の操作。DM だけで使うなら最小限のサーバーで良い。過剰な権限は付けない。

---

<a id="step-6"></a>

## STEP 6 — Claude Code に discord プラグインを導入

**操作:** `/plugin install discord@claude-plugins-official  →  /reload-plugins`

Claude Code のセッション内で `/plugin install discord@claude-plugins-official` を実行。『marketplace に見つからない』と出たら `/plugin marketplace update claude-plugins-official`（未追加なら `/plugin marketplace add anthropics/claude-plugins-official`）で更新して再実行。導入後 `/reload-plugins` で configure コマンドを有効化する。

> **メモ:** スラッシュコマンドはユーザーがセッション内でタイプする（外部から自動実行はできない）。

---

<a id="step-7"></a>

## STEP 7 — Bot トークンを登録する

**操作:** `/discord:configure <手順3のトークン>`

`/discord:configure <token>` を実行するとトークンが `~/.claude/channels/discord/.env` に保存される。シェル環境変数 `DISCORD_BOT_TOKEN` を起動前に設定しておく方法でも良い。

> **メモ:** ★トークンはこの1コマンドの引数としてのみ扱う。履歴に残したくない場合は環境変数方式を検討。

---

<a id="step-8"></a>

## STEP 8 — --channels フラグ付きで Claude Code を再起動

**操作:** `claude --channels plugin:discord@claude-plugins-official`

一度 Claude Code を終了し、ターミナルで上記コマンドで起動し直す。これで discord プラグインが接続され、Bot がメッセージを受信・返信できるようになる。イベントは『このセッションが開いている間だけ』届くので、常時使うならバックグラウンドプロセスや常設ターミナルで起動しておく。

> **メモ:** --channels はリサーチプレビューのため `claude --help` には出ないが v2.1.80+ で有効。複数チャネルはスペース区切りで渡せる。

---

<a id="step-9"></a>

## STEP 9 — アカウントをペアリングして allowlist で固める

**操作:** `Bot に DM → 返ってきたコードで /discord:access pair <code> → /discord:access policy allowlist`

Discord で作成した Bot に DM を送ると、Bot がペアリングコードを返信する。Claude Code 側で `/discord:access pair <code>` を実行して自分の送信者IDを許可リストに登録。続けて `/discord:access policy allowlist` を実行し、許可した自分以外からのメッセージを弾く。

> **メモ:** ★重要: allowlist を必ず設定する。チャネル経由で返信できる相手は、権限プロンプトの遠隔承認（tool 実行の許可/拒否）もできてしまうため、信頼する自分だけに限定する。Bot が返信しない場合は手順8で --channels 付き起動できているか確認。

---

<a id="step-10"></a>

## STEP 10 — 動作確認

**操作:** `Discord の DM で Bot に「今の作業ディレクトリは？」等と送る`

ペアリング済みの Discord DM から Bot にメッセージを送ると、`<channel source="discord">` イベントとして開いている Claude Code セッションに届く。Claude が処理して discord の reply ツールで返信し、その結果が Discord 側に表示される（ターミナルには受信メッセージと『sent』の確認が出るが、返信本文はターミナルには出ない）。

> **メモ:** 完了の目安: Discord DM に Claude からの返信が返ってくれば接続成功。留守中の無人運用で権限プロンプトを飛ばしたい場合のみ、信頼できる環境に限り --dangerously-skip-permissions を検討（非推奨・自己責任）。

---

_browser-runbook スキルで生成。_
