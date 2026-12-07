from pathlib import Path
import re
import json
import hashlib

ROOT = Path(__file__).resolve().parent
VAULT = ROOT.parents[2]
OUT = VAULT / 'Zhouyi'
names = ['01 引言 中文翻译.md', '02 Zhouyi X3 NPU 中文翻译.md', '03 NPU核级功能 中文翻译.md', '04 NPU顶层功能 中文翻译.md', '05 内存映射 中文翻译.md']
source_names = ['ch01_source.txt','ch02_source.txt','ch03a_source.txt','ch03b_source.txt','ch04_source.txt','ch05_source.txt']
src = '\n'.join((ROOT / n).read_text(encoding='utf-8') for n in source_names)
texts = {n:(OUT/n).read_text(encoding='utf-8') for n in names if (OUT/n).exists()}
all_text = '\n'.join(texts.values())
headings_src = set(re.findall(r'^([1-5]\.\d+(?:\.\d+)?)\s+[A-Za-z]', src, flags=re.M))
headings_zh = set(re.findall(r'^#{1,6}\s+([1-5]\.\d+(?:\.\d+)?)\s', all_text, flags=re.M))
figs_src = set(re.findall(r'Figure\s+([1-5]-\d+):', src))
figs_zh = set(re.findall(r'图\s*([1-5]-\d+)[：:]', all_text))
tables_src = set(re.findall(r'Table\s+([1-5]-\d+):', src))
tables_zh = set(re.findall(r'表\s*([1-5]-\d+)[：:]', all_text))
all_files = list(VAULT.rglob('*.md')) + list(OUT.rglob('*.pdf')) + list(OUT.rglob('*.png'))
missing_links = []
for path in OUT.glob('*.md'):
    text = path.read_text(encoding='utf-8')
    for target in re.findall(r'!?\[\[([^\]|]+)(?:\|[^\]]*)?\]\]', text):
        target = target.split('#',1)[0]
        if not target:
            continue
        candidate = VAULT / target
        if candidate.exists() or candidate.with_suffix('.md').exists():
            continue
        if any(p.name == target or p.stem == target for p in all_files):
            continue
        missing_links.append({'file':path.name,'target':target})
result = {
    'chapter_files': {k: {'chars':len(v),'lines':len(v.splitlines())} for k,v in texts.items()},
    'missing_chapters': [n for n in names if n not in texts],
    'source_numbered_sections': len(headings_src),
    'translated_numbered_sections': len(headings_zh),
    'missing_sections': sorted(headings_src-headings_zh),
    'source_figures': sorted(figs_src),
    'missing_figures': sorted(figs_src-figs_zh),
    'source_tables': sorted(tables_src),
    'missing_tables': sorted(tables_src-tables_zh),
    'missing_links': missing_links,
    'replacement_characters': all_text.count('\ufffd'),
    'source_page_images': len(list((OUT/'assets').glob('p*.png'))),
}
(ROOT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
