"""Build a searchable offline HTML reader and unsent EML files from approved UTF-8 chat exports."""
import argparse
from email.message import EmailMessage
from email.policy import SMTP
from html import escape
from pathlib import Path

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Private chat archive</title>
<style>
body{font:17px system-ui;max-width:54rem;margin:auto;padding:1rem;color:#173638;background:#f4f8f6}
header{position:sticky;top:0;background:#f4f8f6;padding:.5rem 0}h1{font-size:1.4rem}
input{width:100%;padding:.6rem;box-sizing:border-box;font:inherit}
article{background:white;border-left:4px solid #00836d;padding:1rem;margin:1rem 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;line-height:1.5}
</style><header><h1>Private chat archive</h1>
<input type="search" id="query" placeholder="Search across exported lines" aria-label="Search exported lines">
<output id="count" aria-live="polite"></output></header>
"""
SEARCH = """<script>
const input=document.querySelector('input'), count=document.querySelector('output');
const chats=Array.from(document.querySelectorAll('article'),a=>[a,a.querySelector('pre').textContent.split('\\n')]);
function filter(){
 const q=input.value.trim().toLocaleLowerCase();
 let n=0;
 for(const [a,lines] of chats){
   const selected=q?lines.filter(line=>line.toLocaleLowerCase().includes(q)):lines;
   a.hidden=!selected.length;
   a.querySelector('pre').textContent=selected.join('\\n');
   n+=selected.length;
 }
 count.textContent=q?n+' matching lines':chats.length+' exported chats';
}
input.addEventListener('input',filter);filter();
</script></html>"""


def build(source, output):
    files = sorted(f for f in source.glob('*.txt') if f.is_file() and not f.is_symlink())
    if not files:
        raise ValueError('No .txt exports found')
    output.mkdir(mode=0o700, exist_ok=False)
    with (output/'index.html').open('x', encoding='utf-8') as page:
        page.write(PAGE)
        for i, path in enumerate(files, 1):
            body = path.read_text(encoding='utf-8-sig')
            title = ' '.join(path.stem.splitlines())
            page.write(f'<article><h2>{escape(title)}</h2><pre>{escape(body)}</pre></article>')
            msg = EmailMessage(policy=SMTP)
            msg['Subject'] = 'WhatsApp export — ' + title
            msg['From'] = 'Local archive <archive@example.invalid>'
            msg.set_content(body, charset='utf-8')
            (output/f'chat-{i:04d}.eml').write_bytes(msg.as_bytes())
        page.write(SEARCH)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.source, args.output)
