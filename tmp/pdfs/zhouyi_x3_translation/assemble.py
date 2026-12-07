from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[2] / 'Zhouyi'
a = (ROOT/'ch03a_translation.md').read_text(encoding='utf-8').strip()
b = (ROOT/'ch03b_translation.md').read_text(encoding='utf-8').strip()
metadata = '''---
type: translation
tags: [zhouyi, npu, trm, translation]
source_document: "7030001_0000_01_en"
source_revision: "r0p0 / Issue 01"
source_pages: "36-59"
confidentiality: Confidential
created: 2026-12-07
---

'''
source_link = '原文：[[Zhouyi_X3_NPU_TRM_7030001_0000_01_en.pdf#page=36|PDF 第36-59页]]。返回 [[Zhouyi X3 NPU TRM 前五章中文翻译]]。'
a = a.replace('# 3 NPU 核级功能\n', '# 3 NPU 核级功能\n\n'+source_link+'\n', 1)
result = metadata+a+'\n\n'+b+'\n\n上一章：[[02 Zhouyi X3 NPU 中文翻译]]。下一章：[[04 NPU顶层功能 中文翻译]]。\n'
(OUT/'03 NPU核级功能 中文翻译.md').write_text(result,encoding='utf-8')
p = OUT/'02 Zhouyi X3 NPU 中文翻译.md'
t = p.read_text(encoding='utf-8')
if '返回 [[Zhouyi X3 NPU TRM 前五章中文翻译]]' not in t:
    t = t.replace('PDF 第 23-35 页]]。','PDF 第 23-35 页]]。返回 [[Zhouyi X3 NPU TRM 前五章中文翻译]]。',1)
    t = t.rstrip()+'\n\n上一章：[[01 引言 中文翻译]]。下一章：[[03 NPU核级功能 中文翻译]]。\n'
    p.write_text(t,encoding='utf-8')
print('Assembled chapter 3 and chapter navigation.')
