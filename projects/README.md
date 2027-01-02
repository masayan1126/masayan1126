# projects/

注力プロジェクトの実態とワークフローを管理するディレクトリ。

「何に取り組んでいて、どう進めているか」を一箇所に整理する。

## プロジェクト一覧

| キー | プロジェクト | 優先度 | 概要 |
|------|------------|--------|------|
| youtube | [YouTube チャンネル運営](youtube/overview.md) | 最優先 | AI・MCP・Claude Code 実践系の動画制作、収益化目標 |
| tech-blog | [テックブログ運営](tech-blog/overview.md) | 終了（2027-01-01） | 技術記事の執筆・公開、AdSense 収益化目標 |
| chrome-ext | [Chrome 拡張機能開発](chrome-ext/overview.md) | 中 | AI・生産性向上系の拡張機能の開発・公開 |
| line-stamp | [LINE スタンプ制作](line-stamp/overview.md) | 中 | AI を活用した LINE スタンプの制作・販売 |
| auto-news-collector | [AI情報収集](auto-news-collector/overview.md) | 高 | AI情報の自動収集（日次：広く浅く、完全自動）＋ 深掘り動画生成（週次：狭く深く、半自動） |

## 構成ルール

- 各プロジェクトには `overview.md`（概要・目標）と `workflow.md`（自動化フロー手順）を配置
- Draw.io で図を作成した場合は `<project>/docs/` に `.drawio.xml` で保存
- 新規プロジェクト追加時は `_template/` をコピーして作成
