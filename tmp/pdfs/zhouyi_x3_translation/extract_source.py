from pathlib import Path
import json
import shutil
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
VAULT = ROOT.parents[2]
SOURCE = Path(r'C:\Users\jinliu01\OneDrive - ARM China\文档\Specs\ARM\Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf')
OUT = VAULT / 'Zhouyi'
for p in [ROOT / 'pages', ROOT / 'renders', OUT / '00_sources', OUT / 'assets']:
    p.mkdir(parents=True, exist_ok=True)
reader = PdfReader(SOURCE)
texts = {}
for number in range(19, 66):
    content = reader.pages[number - 1].extract_text()
    texts[number] = content
    (ROOT / 'pages' / f'p{number:03}.txt').write_text(content, encoding='utf-8')
segments = {'ch01': (19, 22), 'ch02': (23, 35), 'ch03a': (36, 47), 'ch03b': (48, 59), 'ch04': (60, 62), 'ch05': (63, 65)}
for name, (start, end) in segments.items():
    text = '\n\n'.join(f'===== PDF PAGE {n} =====\n{texts[n]}' for n in range(start, end + 1))
    (ROOT / f'{name}_source.txt').write_text(text, encoding='utf-8')
shutil.copy2(SOURCE, OUT / '00_sources' / SOURCE.name)
(ROOT / 'manifest.json').write_text(json.dumps({'source': str(SOURCE), 'pages': len(reader.pages), 'segments': segments, 'output': str(OUT)}, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'output': str(OUT), 'segments': {k: {'pages': [a,b], 'characters': sum(len(texts[n]) for n in range(a,b+1))} for k,(a,b) in segments.items()}}, ensure_ascii=False))
