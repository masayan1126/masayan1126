"""Build five private PR-video treatments without editing the local homepage."""
from pathlib import Path
from html import escape
import json
import shutil
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
SITE = PROJECT / 'output/editorial-concept/site'
OUT = SITE / '__review/pr-cards'
PATTERNS = [
    ('a', '背景なしの縦型', '背景を外し、画像と題名の左端を揃える案。実績を増やして並べやすい配置です。'),
    ('b', '小画像と横並び', '画像を小さくし、右側で題名を読める案。コンパクトさと読みやすさを両立します。'),
    ('c', '小さなリンク行', 'サムネイルを識別用に絞る案。制作例を一覧のように見せたい場合に向いています。'),
    ('d', '再生ボタン付き', '画像に再生記号を添える案。動画であることを先に伝えます。'),
    ('e', '文字を主役に', '題名を左、小さな画像を右に置く案。文章中心のページに馴染む配置です。'),
]
PLAY = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true" focusable="false"><path d="M4 2.5v11l9-5.5z"/></svg>'


def card(pattern, title, image, video):
    thumb = f'<img class="pr-study-thumbnail" src="{escape(image, quote=True)}" width="640" height="360" alt="">'
    display_title = escape(title).replace('PR動画', '<span class="pr-study-nowrap">PR動画</span>')
    name = f'<strong class="pr-study-title">{display_title}</strong>'
    action = '<span class="pr-study-action">YouTubeで見る <span aria-hidden="true">→</span></span>'
    copy = '<span class="pr-study-copy">' + name + action + '</span>'
    if pattern == 'a':
        body = thumb + copy
    elif pattern == 'b':
        body = thumb + copy
    elif pattern == 'c':
        body = thumb + '<span class="pr-study-copy">' + name + '<span class="pr-study-action">YouTubeで見る</span></span><span class="pr-study-arrow" aria-hidden="true">→</span>'
    elif pattern == 'd':
        body = '<span class="pr-study-media">' + thumb + '<span class="pr-study-play" aria-hidden="true">' + PLAY + '</span></span><span class="pr-study-copy">' + action + name + '</span>'
    else:
        body = copy + thumb
    label = escape(title + 'をYouTubeで見る（新しいタブ）', quote=True)
    return f'<a class="pr-study-link pr-study-{pattern}" data-pr-card-pattern="{pattern}" href="{escape(video, quote=True)}" target="_blank" rel="noopener noreferrer" aria-label="{label}">{body}</a>'


def build():
    source = (SITE / 'index.html').read_text()
    current = BeautifulSoup(source, 'html.parser')
    original = current.select_one('#product-pr .pr-video-card')
    title = original.select_one('.pr-video-title').get_text('', strip=True)
    image = original.select_one('img')['src']
    video = original['href']
    heading = current.select_one('#product-pr .activity-title-with-icon')
    heading.name = 'h2'
    OUT.mkdir(parents=True, exist_ok=True)
    for filename in ('cards.css', 'review.css', 'review.mjs'):
        shutil.copyfile(HERE / filename, OUT / filename)
    candidates = []
    jumps = []
    options = []
    for key, label, note in PATTERNS:
        proposal = BeautifulSoup(source, 'html.parser')
        proposal.select_one('#product-pr .pr-video-card').replace_with(BeautifulSoup(card(key, title, image, video), 'html.parser'))
        proposal.title.string = key.upper() + '案・' + label + ' | PR動画の見せ方'
        proposal.head.append(proposal.new_tag('link', attrs={'rel': 'stylesheet', 'href': '/__review/pr-cards/cards.css'}))
        (OUT / (key + '.html')).write_text(str(proposal))
        recommended = '<span class="recommended">おすすめ</span>' if key == 'b' else ''
        candidates.append(f'''<li class="candidate" id="proposal-{key}" data-proposal="{key}">
<h3>{key.upper()}　{label}{recommended}</h3><p>{note}</p>
<div class="stage">{card(key, title, image, video)}</div>
<button class="preview-button" type="button" data-preview="{key}" aria-label="{key.upper()}案をトップページで確認">トップで見る <span aria-hidden="true">→</span></button></li>''')
        jumps.append(f'<a href="#proposal-{key}">{key.upper()} {label}</a>')
        options.append(f'<option value="{key}"' + (' selected' if key == 'b' else '') + f'>{key.upper()}｜{label}</option>')
    document = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>PR動画の見せ方・5案 | Miyabiya Studio</title><link rel="stylesheet" href="review.css"><link rel="stylesheet" href="cards.css"><script type="module" src="review.mjs"></script></head>
<body><main class="review-shell" id="review-top"><header class="review-intro"><h1>PR動画の見せ方・5案</h1><p>同じ動画・同じ文言で比較できます。「トップで見る」から、ページに置いた状態も確認できます。</p></header>
<div class="view-tabs" role="tablist" aria-label="比較の表示"><button type="button" role="tab" id="compare-tab" aria-controls="compare-view" aria-selected="true">5案を比較</button><button type="button" role="tab" id="context-tab" aria-controls="context-view" aria-selected="false" tabindex="-1">トップで確認</button></div>
<section id="compare-view" role="tabpanel" aria-labelledby="compare-tab"><div class="shared-context">{heading}<a href="/pricing/" target="_blank" rel="noopener noreferrer" aria-label="PR動画のお見積りはこちら（新しいタブ）">お見積りはこちら <span aria-hidden="true">→</span></a></div>
<nav class="jump-links" aria-label="案に移動">{''.join(jumps)}</nav><ol class="choices">{''.join(candidates)}</ol><a class="back-top" href="#review-top">5案の先頭へ戻る ↑</a></section>
<section id="context-view" role="tabpanel" aria-labelledby="context-tab" hidden><div class="context-tools"><label for="context-choice">表示する案</label><select id="context-choice">{''.join(options)}</select></div><p class="context-note">比較用の表示です。現在のトップページも、既存レビューの先頭タブで確認できます。</p><iframe id="context-frame" title="トップページで確認"></iframe></section>
</main></body></html>'''
    (OUT / 'index.html').write_text(document)
    (OUT / 'manifest.json').write_text(json.dumps({'review_url': '/__review/pr-cards/', 'recommendation': 'b', 'patterns': [{'id': key, 'name': label, 'note': note} for key, label, note in PATTERNS], 'title': title, 'video': video, 'image': image, 'local_homepage_modified': False, 'public_modified': False}, ensure_ascii=False, indent=2) + '\n')
    print(OUT / 'index.html')


if __name__ == '__main__':
    build()
