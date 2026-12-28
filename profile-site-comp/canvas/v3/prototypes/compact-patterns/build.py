# -*- coding: utf-8 -*-
"""Build three private, text-led homepage studies and one comparison HTML.

The production export and the existing pricing simulator are not modified.
"""
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
OUT = PROJECT / 'output/compact-patterns'
LOCAL = 'http://127.0.0.1:8777'


def url(path):
    return LOCAL + path


def button(label, path, secondary=False):
    cls = 'button secondary' if secondary else 'button'
    return f'<a class="{cls}" href="{url(path)}">{label}<span class="arrow" aria-hidden="true">↗</span></a>'


def plain(label, path):
    return f'<a class="plain-link" href="{url(path)}">{label}<span class="arrow" aria-hidden="true">↗</span></a>'


def footer():
    return '''<footer class="foot"><p>© Masaya Nishigaki</p><nav aria-label="外部の活動"><a href="https://github.com/masayan1126" target="_blank" rel="noopener noreferrer">GitHub ↗</a><a href="https://www.youtube.com/@masayan-ai-hack" target="_blank" rel="noopener noreferrer">YouTube ↗</a></nav></footer>'''


def portrait(size):
    data = base64.b64encode((PROJECT / 'canvas/v3/site/avatar.webp').read_bytes()).decode()
    return f'<img class="portrait" src="data:image/webp;base64,{data}" alt="" width="{size}" height="{size}">'


def pattern_a():
    entries = [
        ('dev', '勤務先での実績', 'AI開発フローのチーム導入', '設計・実装・レビューの工数を約50〜75%削減。AI導入からチーム展開まで担当しました。', '/works/#work-case-0'),
        ('dev', '勤務先での実績', 'MCPサーバーの企画・開発', '自社製品向けMCPサーバーの企画・開発と、社内外への導入を担当しました。', '/works/#work-case-1'),
        ('dev', '個人開発', 'Chrome拡張機能を5本公開', 'Markdownプレビューやタブのコピーなど、日常業務を効率化するツールを公開しています。', 'https://github.com/masayan1126/chrome-extensions'),
        ('pr', 'PR動画の制作', 'Notta Memo Proを実機で検証・紹介', '実機検証から撮影・編集、YouTube公開・X告知まで担当しました。', '/media/#pr-works'),
        ('writing', '技術登壇', 'Claude Codeと回す、YouTube運営のPDCA', 'YouTube運営でのAIエージェント活用を紹介しました。', '/talks/'),
    ]
    rows = ''
    for category, kind, title, text, path in entries:
        href = path if path.startswith('https:') else url(path)
        ext = ' target="_blank" rel="noopener noreferrer"' if path.startswith('https:') else ''
        rows += f'<article class="a-entry" data-category="{category}"><p class="entry-type">{kind}</p><div><h3><a href="{href}"{ext}>{title} <span aria-hidden="true">↗</span></a></h3><p>{text}</p></div></article>'
    return f'''<div class="a-shell">
<header class="a-header">
<a class="a-wordmark" href="#a-main">Miyabiya Studio</a>
<nav aria-label="A案のメニュー">
<a href="{url('/profile/')}">経歴</a>
<a href="{url('/contact/#contact-form')}">お問い合わせ ↗</a>
</nav>
</header>
<main id="a-main">
<section class="a-intro" aria-labelledby="a-title">
<div class="a-person">{portrait(60)}<div>
<h1 id="a-title">Masaya Nishigaki</h1>
<p class="eyebrow">Webエンジニア・テックリード</p>
</div>
</div>
<p class="a-bio">Webサービスの開発と、開発チームへのAI導入を担当しています。<a href="{url('/works/#work-case-1')}">MCPサーバーの開発</a>や<a href="{url('/works/#work-case-0')}">AI導入支援</a>のほか、製品PR動画の制作や技術登壇も承っています。</p>
<div class="actions">{button('お問い合わせ', '/contact/#contact-form')}{button('プロフィールを見る', '/profile/#career-history', True)}</div>
</section>
<section class="a-work" aria-labelledby="a-work-title">
<div class="section-head">
<h2 id="a-work-title">主な実績・活動</h2>
<a class="plain-link" href="{url('/works/')}">実績紹介を見る ↗</a>
</div>
<div class="filters" role="group" aria-label="活動の種類">
<button type="button" data-filter="all" aria-pressed="true">すべて</button>
<button type="button" data-filter="dev" aria-pressed="false">開発・AI</button>
<button type="button" data-filter="pr" aria-pressed="false">製品PR</button>
<button type="button" data-filter="writing" aria-pressed="false">登壇</button>
</div>
<p class="sr-only" id="filter-result" role="status">5件を表示しています</p>{rows}</section>
<section class="invitation a-invitation">
<h2>お仕事のご依頼・採用のご相談</h2>
<div class="actions">{button('お問い合わせフォームへ', '/contact/#contact-form')}{plain('PR動画の制作実績・料金', '/media/#ratecard')}</div>
</section>
</main>{footer()}</div>'''


def pattern_b():
    return f'''<div class="b-shell">
<header class="b-top">
<a class="studio" href="#b-main">Miyabiya Studio</a>
<a href="https://github.com/masayan1126" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
</header>
<div class="b-layout">
<aside class="b-aside" aria-label="プロフィールと目次">{portrait(76)}<h1>Masaya <br>Nishigaki</h1>
<p class="role">Webエンジニア・テックリード</p>
<p>Webサービスの開発と、チームへのAI導入に取り組んでいます。</p>{button('仕事・採用を相談する','/contact/#contact-form')}<nav class="b-nav" aria-label="B案の目次">
<a href="#b-work">主な実績 <span>01</span>
</a>
<a href="#b-services">依頼できること <span>02</span>
</a>
<a href="#b-profile">プロフィール <span>03</span>
</a>
</nav>
</aside>
<main class="b-content" id="b-main">
<section class="b-section" id="b-work">
<h2>主な実績</h2>
<p class="section-intro">開発の現場で担当したことと、個人で制作・公開したものです。</p>
<article class="b-work highlight">
<p class="eyebrow">勤務先 · AI開発フローのチーム導入</p>
<h3>設計・実装・レビューの工数を<br>約50〜75%削減</h3>
<p>AI導入前の実績工数との比較。開発フローの設計、仕組みの実装、勉強会を通じたチームへの展開まで担当しました。</p>{plain('担当したことと改善結果', '/works/#work-case-0')}</article>
<article class="b-work">
<p class="eyebrow">勤務先 · MCPサーバー開発</p>
<h3>企画・要件定義から、社外・社内への導入まで</h3>
<p>自社製品をAIから使うMCPサーバーの設計・実装と、利用者への導入支援を担当しました。</p>{plain('開発の実績を見る', '/works/#work-case-1')}</article>
<article class="b-work">
<p class="eyebrow">個人 · 製品PR</p>
<h3>Notta Memo Proの紹介動画を制作</h3>
<p>実機で検証し、構成・撮影・編集・公開まで担当しました。</p>{plain('動画と制作内容を見る', '/media/#pr-works')}</article>
</section>
<section class="b-section" id="b-services">
<h2>依頼できること</h2>
<div class="b-service">
<h3>Web開発・MCP</h3>
<div>
<p>要件整理から設計・実装・運用まで。フロントエンド、バックエンド、クラウドを横断して担当します。</p>
<a href="{url('/services/#web-development')}">対応範囲を見る ↗</a>
</div>
</div>
<div class="b-service">
<h3>AI導入</h3>
<div>
<p>AIツールの選定、開発フローの設計、社内勉強会、導入後の定着を支援します。</p>
<a href="{url('/services/#ai-adoption')}">支援内容を見る ↗</a>
</div>
</div>
<div class="b-service">
<h3>PR・技術登壇</h3>
<div>
<p>AIツールや開発者向けサービスの動画制作、実務で使っている技術の登壇・勉強会をお受けしています。</p>
<a href="{url('/media/')}">PRの制作例・料金 ↗</a>　<a href="{url('/talks/')}">登壇実績 ↗</a>
</div>
</div>
</section>
<section class="b-section" id="b-profile">
<h2>プロフィール</h2>
<p class="b-mini-bio">現在はWeb系企業でテックリードを務めています。インフラ、フロントエンド、バックエンドの開発を経て、技術選定や開発体制の整備、AI導入に取り組んできました。Miyabiya Studioは個人の屋号です。</p>
<div class="actions" style="margin-top:20px">{button('経歴・担当業務を見る','/profile/#career-history',True)}</div>
</section>
<section class="invitation">
<h2>仕事のご相談</h2>
<p>内容・時期・ご予算など、決まっている範囲でお知らせください。</p>{button('相談内容を送る','/contact/#contact-form')}</section>
</main>
</div>{footer()}</div>'''


def pattern_c():
    return f'''<div class="c-shell">
<header class="c-header">
<a class="c-brand" href="#c-main">{portrait(35)}<span>Miyabiya Studio</span>
</a>
<nav aria-label="C案のメニュー">
<a href="#c-directory">仕事・経歴</a>
<a href="{url('/contact/#contact-form')}">相談する ↗</a>
</nav>
</header>
<main id="c-main">
<section class="c-intro" aria-labelledby="c-title">
<div>
<p class="eyebrow">Masaya Nishigaki · Webエンジニア</p>
<h1 id="c-title">開発する。<br>現場に届ける。</h1>
</div>
<div>
<p class="c-intro-copy">Webサービス開発と、チームへのAI導入を担当しています。作った仕組みが仕事の中で使われるところまで。製品PRや技術登壇にも取り組んでいます。</p>
<div class="actions">{button('仕事を相談する','/contact/#contact-form')}{button('経歴を見る','/profile/#career-history',True)}</div>
</div>
</section>
<section class="c-directory" id="c-directory" aria-labelledby="c-directory-title">
<div class="c-directory-label">
<h2 id="c-directory-title">仕事・活動・経歴</h2>
<p>気になる項目を開くと、実績と依頼内容を確認できます。</p>
</div>
<div>
<details class="c-details" open>
<summary>
<span>
<strong class="summary-title">開発・AI導入</strong>
<span class="summary-text">Webサービス / MCP / チームへの導入</span>
</span>
<span class="plus" aria-hidden="true">＋</span>
</summary>
<div class="c-detail-body">
<p>要件整理から設計・実装・運用まで。AIツールの導入や、チームで使う開発フローの設計もお受けしています。</p>
<article class="c-work">
<p class="eyebrow">勤務先での担当実績</p>
<h3>AI開発フローのチーム導入</h3>
<p>設計・実装・レビューの工数を約50〜75%削減。AI導入前の実績工数との比較です。</p>
<a href="{url('/works/#work-case-0')}">取り組みと改善結果 ↗</a>
</article>
<article class="c-work">
<p class="eyebrow">勤務先での担当実績</p>
<h3>MCPサーバーの企画・開発</h3>
<p>要件定義から設計・実装、社外クライアント・社内チームへの導入まで担当しました。</p>
<a href="{url('/works/#work-case-1')}">開発の担当範囲 ↗</a>
</article>
<div class="actions">{button('開発・AI導入を相談する','/contact/?type=web#contact-form')}{plain('対応できる仕事', '/services/')}</div>
</div>
</details>
<details class="c-details">
<summary>
<span>
<strong class="summary-title">製品PR・技術発信</strong>
<span class="summary-text">YouTube / ショート / X / 技術登壇</span>
</span>
<span class="plus" aria-hidden="true">＋</span>
</summary>
<div class="c-detail-body">
<p>AIツールや開発者向けサービスを実際に使い、YouTubeやXで紹介します。実務の事例を扱う技術登壇・社内勉強会もお受けしています。</p>
<article class="c-work">
<p class="eyebrow">製品PRの制作実績</p>
<h3>Notta Memo Proのタイアップ動画</h3>
<p>実機検証、構成・撮影・編集、公開・Xでの告知まで担当しました。</p>
<a href="{url('/media/#pr-works')}">動画と制作内容 ↗</a>
</article>
<div class="actions">{button('PRを相談する','/contact/?type=pr#contact-form')}{button('制作例・料金を見る','/media/#ratecard',True)}</div>
<p class="detail-note">技術登壇については、<a href="{url('/talks/')}">登壇実績と対応形式</a>をご覧ください。</p>
</div>
</details>
<details class="c-details">
<summary>
<span>
<strong class="summary-title">プロフィール・経歴</strong>
<span class="summary-text">担当業務 / 技術 / 採用・業務委託</span>
</span>
<span class="plus" aria-hidden="true">＋</span>
</summary>
<div class="c-detail-body">
<p>Masaya Nishigakiです。Web系企業でテックリードを務めています。インフラからバックエンド、フロントエンドまで、Webサービスの開発を横断して担当してきました。</p>
<p>正社員・業務委託・技術顧問のご相談をお受けしています。職務経歴書は、ご連絡いただいた方へお送りします。</p>
<div class="actions">{button('採用・業務委託を相談する','/contact/?type=recruit#contact-form')}{button('経歴・担当業務を見る','/profile/#career-history',True)}</div>
</div>
</details>
</div>
</section>
<section class="c-invitation">
<div>
<h2>まずは、お話ししましょう。</h2>
<p>内容が固まる前でも、決まっている範囲でご相談ください。</p>
</div>{button('相談内容を送る','/contact/#contact-form')}</section>
</main>{footer()}</div>'''


def document(content, title, controls=False):
    css = (HERE / 'patterns.css').read_text()
    script = (HERE / 'patterns.mjs').read_text()
    if controls:
        bar = '''<div class="review-controls"><p class="review-label">トップページの構成を比較</p><div class="review-tabs" role="tablist" aria-label="シンプルなサイトの3案"><button type="button" role="tab" id="tab-a" data-pattern="a" aria-controls="pattern-a" aria-selected="true" tabindex="0">A｜活動一覧</button><button type="button" role="tab" id="tab-b" data-pattern="b" aria-controls="pattern-b" aria-selected="false" tabindex="-1">B｜左右に整理</button><button type="button" role="tab" id="tab-c" data-pattern="c" aria-controls="pattern-c" aria-selected="false" tabindex="-1">C｜内容を開く</button></div></div><p class="review-caption" id="pattern-caption"><strong>A｜プロフィールと活動一覧</strong>　短い自己紹介から、仕事・制作・発信を一つの流れで見せます。</p>'''
    else:
        bar = ''
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#ffffff"><link rel="icon" href="data:,"><title>{title}</title><style>{css}</style></head><body>{bar}{content}<script type="module">{script}</script></body></html>'''


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    fragments = {'a': pattern_a(), 'b': pattern_b(), 'c': pattern_c()}
    panels = ''
    for key, content in fragments.items():
        panels += f'<section class="site" id="pattern-{key}" role="tabpanel" aria-labelledby="tab-{key}"' + (' hidden' if key != 'a' else '') + f'>{content}</section>'
        (OUT / f'{key}.html').write_text(document(f'<div class="site">{content}</div>', f'{key.upper()}案 — Miyabiya Studio'))
    (OUT / 'review.html').write_text(document(panels, 'シンプルなサイトの3案 — Miyabiya Studio', True))
    (OUT / 'build.json').write_text(json.dumps({'review_url': 'http://127.0.0.1:8776/review.html', 'tab': 'シンプルな3案', 'patterns': ['a.html','b.html','c.html'], 'reference': 'https://catnose.me/', 'public_export_modified': False}, ensure_ascii=False, indent=2)+'\n')
    print(OUT / 'review.html')


if __name__ == '__main__':
    build()
