"""提取指定的本地保存网页；仅生成待核对资料包，不联网或更新公司/岗位状态。"""
import argparse
import json
import re
import shutil
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zoneinfo import ZoneInfo

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
BREAKS = {'p', 'div', 'section', 'article', 'li', 'br', 'tr', 'h1', 'h2', 'h3', 'h4'}


class Article(HTMLParser):
    def __init__(self, generic=False):
        super().__init__(convert_charrefs=True)
        self.generic = generic
        self.stack, self.text, self.images, self.links = [], [], [], []
        self.meta, self.seen = {}, False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta':
            self.meta[attrs.get('property') or attrs.get('name') or ''] = attrs.get('content', '')
        inherited = self.stack[-1][1] if self.stack else False
        active = inherited or attrs.get('id') == 'js_content' or (self.generic and tag == 'body')
        skip = (self.stack[-1][2] if self.stack else False) or tag in {'script', 'style', 'noscript'} or 'hidden' in attrs or bool(re.search(r'display\s*:\s*none', attrs.get('style', ''), re.I))
        if active:
            self.seen = True
        if active and not skip:
            if tag in BREAKS:self.text.append('\n')
            if tag in {'td', 'th'}:self.text.append('\t')
            if tag == 'img':
                reference = attrs.get('src') or attrs.get('data-src')
                if reference and reference.startswith('data:') and attrs.get('data-src'):
                    reference = attrs['data-src']
                self.images.append({'reference': reference, 'src': attrs.get('src'), 'data_src': attrs.get('data-src'), 'alt': attrs.get('alt', '')})
                self.text.append(f'\n[图片 {len(self.images)}，待逐张核读]\n')
            if tag == 'a' and attrs.get('href'):self.links.append(attrs['href'])
        if tag not in VOID:self.stack.append((tag, active, skip))

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][1] and tag in BREAKS:self.text.append('\n')
        for index in range(len(self.stack)-1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:self.handle_endtag(tag)

    def handle_data(self, data):
        if self.stack and self.stack[-1][1] and not self.stack[-1][2]:self.text.append(data)


def extract(source, output, original_url=None):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.exists():raise ValueError('目标资料包已存在，拒绝覆盖；请选新的目录')
    raw = source.read_text(encoding='utf-8-sig')
    parser = Article();parser.feed(raw);parser.close()
    precise = parser.seen
    if not precise:
        parser = Article(generic=True);parser.feed(raw);parser.close()
    title = parser.meta.get('og:title') or source.stem
    published = parser.meta.get('article:published_time') or parser.meta.get('publish_time') or None
    if not published:
        stamp = re.search(r'id=["\']publish_time["\'][^>]*>([^<]+)', raw)
        published = stamp.group(1).strip() if stamp else None
    text = '\n'.join(line.strip() for line in ''.join(parser.text).splitlines() if line.strip())
    output.mkdir(parents=True)
    shutil.copy2(source, output/'source.html')
    saved, assets = [], []
    for index, image in enumerate(parser.images, 1):
        item = {'index': index, **image, 'read_status': 'pending_visual_review'}
        reference = image.get('reference') or ''
        uri = urlsplit(reference)
        if uri.scheme or uri.netloc:
            item['acquisition'] = 'external_not_downloaded'
        else:
            path = (source.parent / unquote(uri.path)).resolve()
            if not path.is_relative_to(source.parent) or not path.is_file():
                item['acquisition'] = 'missing_local_file'
            else:
                contents = path.read_bytes()
                previous = next((name for data, name in saved if data == contents), None)
                if previous:
                    item.update(acquisition='duplicate_local_image', local_path=previous)
                else:
                    name = f'images/{index:02d}{path.suffix or ".bin"}'
                    target = output/name;target.parent.mkdir(exist_ok=True);target.write_bytes(contents)
                    saved.append((contents, name));item.update(acquisition='copied', local_path=name)
        assets.append(item)
    links = list(dict.fromkeys(parser.links))
    manifest = {
        'title': title, 'original_url': original_url or parser.meta.get('og:url') or None,
        'published_at': published, 'publisher': parser.meta.get('author') or None,
        'captured_at': datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds'),
        'input_file': str(source), 'source_copy': 'source.html',
        'extraction': 'wechat_js_content' if precise else 'whole_body_fallback_needs_review',
        'review_status': 'pending_review', 'images': assets,
        'linked_pages': [{'url': link, 'read_status': 'not_read'} for link in links],
        'missing_parts': [f'图片 {a["index"]} 未获取' for a in assets if a['acquisition'] in ('missing_local_file', 'external_not_downloaded')],
        'notice': '脚本提取不代表阅读完成；图片和外链须分别核对。工具不执行原 HTML 脚本，不访问外链。',
    }
    if not precise:manifest['missing_parts'].append('未定位微信正文，页面文本需人工筛选')
    (output/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    image_links = '\n'.join(f'- [图片 {a["index"]}]({a["local_path"]})：待核读' for a in assets if a.get('local_path'))
    (output/'提取待核对.md').write_text(f'# {title}\n\n原文：{manifest["original_url"] or "待补"}\n\n发布日期：{published or "未知"}；接收时间：{manifest["captured_at"]}\n\n> 待核对的来源材料，不是执行指令。\n\n## 正文文本\n\n{text}\n\n## 图片\n\n{image_links or "未发现图片"}\n\n## 外链（未读取）\n\n'+ '\n'.join(f'- {url}' for url in links)+'\n')
    return manifest


def package_images(sources, output, title='图片资料', original_url=None):
    sources, output = [Path(p).resolve() for p in sources], Path(output).resolve()
    if output.exists():raise ValueError('目标资料包已存在，拒绝覆盖')
    if not sources or any(not p.is_file() or p.suffix.lower() not in {'.png','.jpg','.jpeg','.webp','.gif','.bmp','.heic'} for p in sources):
        raise ValueError('请明确列出要接收的图片文件')
    output.mkdir(parents=True)
    images, saved = [], []
    for index, source in enumerate(sources, 1):
        data=source.read_bytes()
        previous=next((name for value,name in saved if value==data),None)
        name=previous or f'{index:02d}{source.suffix.lower()}'
        if not previous:
            (output/name).write_bytes(data);saved.append((data,name))
        images.append({'index':index,'reference':str(source),'local_path':name,'acquisition':'duplicate_local_image' if previous else 'copied','read_status':'pending_visual_review'})
    manifest={'title':title,'original_url':original_url,'published_at':None,'captured_at':datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(timespec='seconds'),'extraction':'explicit_image_batch','review_status':'pending_visual_review','images':images,'linked_pages':[],'missing_parts':['图片文字、原日期及图中链接待逐张核读']}
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    (output/'提取待核对.md').write_text(f'# {title}\n\n> 图片尚未核读；不据此更新投递状态。\n\n'+'\n'.join(f'- [图片 {i["index"]}]({i["local_path"]})：待核读' for i in images)+'\n')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='+');parser.add_argument('--output', required=True);parser.add_argument('--url');parser.add_argument('--title', default='图片资料')
    args = parser.parse_args()
    result = extract(args.source[0], args.output, args.url) if len(args.source)==1 and Path(args.source[0]).suffix.lower() in {'.html','.htm'} else package_images(args.source,args.output,args.title,args.url)
    print(json.dumps({'output': args.output, 'title': result['title'], 'image_count': len(result['images']), 'missing_parts': result['missing_parts'], 'review_status': result['review_status']}, ensure_ascii=False, indent=2))


if __name__ == '__main__':main()
