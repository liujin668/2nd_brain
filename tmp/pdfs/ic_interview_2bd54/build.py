import json, os, re, sys, shutil, math
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pypdf import PdfReader
from PIL import Image
import subprocess
home=Path(__file__).parent
pages=json.loads((home/'q.json').read_text(encoding='utf-8-sig'))
pages[0]['qs'][0][2]='例如，新项目增加保留域。先给目标域和保留域预置不同的非默认值，再触发局部复位。分别检查目标域回到默认值、保留域维持原值，最后验证首次访问。请按实际设计说清失败证据和回归结果。'
pages[0]['qs'][0][4]='能说明哪条检查由自己实现，并用波形解释旧用例为何会漏掉这次问题。'
pages[1]['qs'][0][2]='先跑无故障基线，确认请求能触发复位且无误报。在监测范围内选目标复位分支，注入固定为 1 的故障，再发出请求。确认目标未复位，对比功能输出、报警和最终保护动作，记录时间。'
pages[1]['qs'][0][3]='没有报警时，怎样区分未激活和漏检？若直接强制报警信号，又能证明什么？'
pages[1]['qs'][0][4]='看故障点与基线是否不同、是否传播到检测点，再核对时间窗。强制报警只检验后续响应链路。'
pages[2]['qs'][2][4]='仅检查范围和重叠无法发现互换。可用人工校验的样本，并故意调换映射来验证检查器。'
pages[3]['qs'][0][2]='控制器发 START、地址加写位，目标 ACK。再发寄存器地址，目标 ACK。重复 START 后发地址加读位，目标 ACK。目标发两字节，控制器对第一字节回 ACK，对第二字节回 NACK，再发 STOP。'
pages[3]['qs'][0][3]='目标拉低 SCL 时怎么办？多控制器仲裁时，发送地址位 1 却在 SCL 高时读到 0 呢？'
pages[3]['qs'][0][4]='时钟拉伸时等待 SCL 变高。后者表示本机丢失仲裁，应释放 SDA，让获胜方继续传输。'
pages[3]['qs'][1][0]='两端都支持 USB 3.1，为什么只建立了 USB 2.0 连接？'
pages[3]['qs'][1][3]='如何确认枚举走的是哪条路径？若速率达标但大块传输失败，接下来观察什么？'
pages[3]['qs'][2][4]='此处会再次执行 ECALL。其他场景要区分重试、跳过和中断返回，并考虑指令长度。'
pages[4]['qs'][0][3]='怎样证明提速后点数相同、数据无丢失？若带宽不能变，还能做哪些优化？'
pages[5]['qs'][0][4]='FIFO 空时移位寄存器仍可能在发送。核实完成标志，同步观察 TX 和超时分支翻转的 GPIO。'
pages[5]['qs'][1][0]='状态寄存器的两位同时置 1，怎样只清掉其中一位？'
pages[5]['qs'][2][0]='现场写一条断言，检查接受请求后 1 至 3 拍内有响应'
pages[5]['qs'][2][3]='从未出现 accept 会失败吗？若允许多笔请求在途，一个 done 能否满足两次检查？'
pages[5]['qs'][2][4]='增加请求和边界延迟覆盖，查无请求响应和重复响应。多笔在途需按队列或 ID 一一匹配。'
name="IC_SoC验证工程师_面试题与参考答案"
root=Path.cwd()
dst=root/'output'/'pdf'
out=home/(name+'.pdf')
fontdir=Path('C:/Windows/Fonts')
for s,f in [('txt','msyh.ttc'),('bold','msyhbd.ttc'),('mono','consola.ttf')]:
    pdfmetrics.registerFont(TTFont(s,str(fontdir/f),subfontIndex=0))
W,H=A4
L,R=38,W-38
ink='#162D46'
dark='#233A4E'
body='#263E52'
faint='#4B6577'
teal='#006F6B'
accent='#A84A28'
blue='#145E88'
line='#BFCFD6'
pale='#DAE6E8'
c=Canvas(str(out),pagesize=A4,pageCompression=1)
c.setAuthor('IC / SoC 验证技术面试')
c.setTitle('IC / SoC 验证工程师 | 面试题与参考答案')
measure=pdfmetrics.stringWidth
def put(x,y,s,sz=10.5,font='txt',col=ink,right=False):
    wi=measure(s,font,sz)
    if right: x-=wi
    if x+wi>R+0.2: print("wide", s, round(x+wi-R,1))
    c.setFillColor(HexColor(col))
    c.setFont(font,sz)
    c.drawString(x,H-y,s)
    return wi
def rule(x,y,w,weight=.6,col=line):
    c.setLineWidth(weight)
    c.setStrokeColor(HexColor(col))
    c.line(x,H-y,x+w,H-y)
def wrap(s,font,sz,w):
    # Keep English identifiers, numeric literals and Chinese punctuation together.
    pieces=re.findall(r"[A-Za-z0-9_µμ².+/|:#~%=-]+|.",s)
    rows=[]; cur=''
    ends='，。、？！：）”〉》」】…'
    starts='（“《【「'
    for p in pieces:
        if not cur: p=p.lstrip()
        if measure(cur+p,font,sz)>w and cur:
            carry=''
            if p[0:1] in ends or cur[-1] in starts:
                m=re.search(r'([A-Za-z0-9_.%]+|.)$',cur)
                if m: carry=m.group();cur=cur[:-len(carry)]
            rows.append(cur.strip());cur=carry+p.lstrip()
        else: cur+=p
    if cur.strip(): rows.append(cur.strip())
    return rows
def headline(n,title,tag,sub):
    c.bookmarkPage('sec'+str(n))
    c.addOutlineEntry(title,'sec'+str(n))
    put(L,35,'IC / SoC    验证工程师面试   /   '+('技术题与参考答案' if n<7 else '现场练习'),9.3,'bold',teal)
    put(R,35,tag,9.2,'bold',faint,True)
    rule(L,44,R-L,1.3,teal)
    put(L,76,title,21,'bold',ink)
    if n<7: put(R,75,'面试官用    /    '+f'{n:02d}',9,'bold',faint,True)
    else: put(R,75,'候选人用    /    可单独打印',9,'bold',faint,True)
    fs=9.6
    while measure(sub,'txt',fs)>R-L:fs-=.1
    put(L,98,sub,fs,'txt',faint)
def footer(n):
    rule(L,792,R-L,.7,line)
    if n<7:
        put(L,810,'评分参考    0  未答出      1  说出原理      2  能设计检查      3  能用证据定位并复验',8.6,'txt',faint)
    else:
        put(L,810,'所有参数均为本题假设。可以画波形、写伪代码或列出计算过程。',8.8,'txt',faint)
    put(R,810,f'{n:02d}   /   07',9,'bold',teal,True)
def refs(items):
    x=L
    x+=put(x,775,'技术参考',8.6,'bold',faint)+14
    for s,url in items:
        wi=put(x,775,s,8.5,'txt',blue)
        c.linkURL(url,(x,H-778,x+wi,H-766),relative=0,thickness=0)
        rule(x,777,wi,.35,'#97B4C5')
        x+=wi+18
picked=[1,2,4,6,7,11,13,17]
def question(no,q,y,space):
    title,stem,ans,ask,key=q
    rule(L,y,R-L,.7,line)
    put(L,y+22,f'{no:02d}',13.2,'bold',teal)
    fs=13.0
    while measure(title,'bold',fs)>R-L-109:fs-=.1
    put(L+29,y+22,title,fs,'bold',ink)
    if no in picked:put(R-45,y+21,'主问',8.6,'bold',accent,True)
    put(R,y+21,'____ / 3',8.6,'txt',faint,True)
    label=['题设','参考','追问','判据']
    colors=[faint,teal,accent,blue]
    xa=L+39
    width=R-xa
    for ts in [10.8,10.65,10.5,10.3,10.1,9.9,9.7]:
        ld=ts*1.46
        lines=[wrap(t,'txt',ts,width) for t in [stem,ans,ask,key]]
        if no==18: lines[1]=ans.split('　')
        ht=ld*sum(map(len,lines))
        if ht+55<=space:break
    gap=min(8.0,(space-ht-39)/3)
    top=y+43
    for j,row in enumerate(lines):
        put(L,top,label[j],9.6,'bold',colors[j])
        for k,st in enumerate(row):
            if no==18 and j==1 and k==0: put(xa,top,st,10.4,'mono',ink)
            else: put(xa,top,st,ts,'txt',body if j!=1 else ink)
            top+=ld
        top+=gap
    rest=round(y+space-(top-gap-ld),1)
    print(no,'lines',list(map(len,lines)),'size',ts,'rest',rest)
    if rest>=42:
        put(L,y+space-16,'记录',8.6,'txt','#667E8C')
        rule(xa,y+space-15,R-xa,.5,pale)
    if rest<8: raise ValueError('Layout collision')
for i,p in enumerate(pages,1):
    headline(i,p['title'],p['tag'],p['hint'])
    for j,q in enumerate(p['qs']): question((i-1)*3+j+1,q,114+212*j,212)
    rule(L,750,R-L,.65,line)
    refs(p['refs'])
    footer(i)
    c.showPage()
sheet=[
    ('复位时序',pages[0]['qs'][1][1],'画出请求、时钟和复位输出。输出何时释放？如果目标时钟一直停着，如何检查？'),
    ('数据吞吐量',pages[4]['qs'][0][1],'列出采集时间、传输时间和持续传输上限，给出一个改进办法及验证方法。'),
    ('寄存器操作',pages[5]['qs'][1][1],'分别写出总线写数据和预期读回值。假定没有新的硬件事件。')
]
headline(7,'白板练习','15 分钟  /  任选或全做','请说明判断依据。若题目缺少必要的设计条件，请写出你的假设。')
for j,(t,s,k) in enumerate(sheet):
    top=116+224*j
    rule(L,top,R-L,.7,line)
    put(L,top+23,'ABC'[j],13.4,'bold',teal)
    put(L+28,top+23,t,13.4,'bold',ink)
    y=top+49
    for st in wrap(s,'txt',10.9,R-L):
        put(L,y,st,10.9,'txt',body)
        y+=18
    put(L,y+4,k,10.4,'bold',teal)
    for v in [126,153,180,207]:
        if v>y-top+23:rule(L,top+v,R-L,.55,pale)
footer(7)
c.showPage()
c.save()
md=home/(name+'.md')
txt=['# IC / SoC 验证工程师面试题与参考答案','',
     '> 按中高级数字验证岗位设计，兼顾 FPGA 和硅后调试。所有时序与数值均为假设。真实项目题按职责、证据和判断过程评估，允许候选人对项目细节脱敏。','',
     '## 面试安排','',
     '| 时间 | 建议主问 | 需要记录的证据 |','| --- | --- | --- |',
     '| 0-12 分钟 | 01、02 | 个人交付物，复位时序图 |',
     '| 12-24 分钟 | 04、06 | 故障激活证据，覆盖缺口 |',
     '| 24-34 分钟 | 07 | 输入与输出如何独立比对 |',
     '| 34-42 分钟 | 11 | USB 验证边界，首次异常位置 |',
     '| 42-50 分钟 | 13 | 优化前后实测数据，吞吐计算 |',
     '| 50-55 分钟 | 17 | C 代码、写数据、预期读值 |',
     '| 55-60 分钟 | 候选人提问 | 需要复核的事项 |','',
     '时间紧可选 01、02、04、07、13。偏硅后岗位可多问 14-16。简历中的 AXB、PPC、BTI 等缩写先请本人定义，确认输入输出和负责范围后再问具体行为。','',
     '**每题评分**　0 分为未答出，1 分为能说原理，2 分为能设计可执行的检查，3 分为能给出有区分力的证据和复验方法。未问题目留空，面试结论需结合岗位要求。','']
for i,p in enumerate(pages,1):
    txt+=['## '+p['title'],'',p['hint'],'']
    for j,q in enumerate(p['qs']):
        no=(i-1)*3+j+1
        ttl,stem,ans,ask,key=q
        ttl=f'{no:02d}  '+ttl+(' 〔主问〕' if no in picked else '')
        if no==18:
            a,b=ans.split('　')
            ans='\n\n```systemverilog\n'+a+'\n```\n\n'+b
        if no==17:
            stem=stem.replace("STATUS |= (1u << 2);","`STATUS |= (1u << 2);`")
            ans=ans.replace("STATUS = (1u << 2);","`STATUS = (1u << 2);`")
        txt+=['### '+ttl,'',stem,'','**参考答案**　'+ans,'','**追问**　'+ask,'','**判断依据**　'+key,'','得分　____ / 3　　记录　','']
    txt+=['技术参考　'+'  ·  '.join('['+s+']('+u+')' for s,u in p['refs']),'','---','']
txt+=['## 白板练习（可单独发给候选人）','','以下参数均为题设假定。请说明判断依据，缺少必要条件时可明确写出假设。','']
for i,(t,s,k) in enumerate(sheet):txt+=['### '+'ABC'[i]+'  '+t,'',s,'',k,'']
md.write_text('\n'.join(txt),encoding='utf-8')
rd=PdfReader(str(out))
assert len(rd.pages)==7
for i,p in enumerate(rd.pages):
    s=p.extract_text()
    print(i+1,len(s),'links',len(p.get('/Annots',[])))
    assert (pages[i]['title'] if i<6 else '白板练习') in s
    assert '\ufffd' not in s
    if i<6:
        for q in pages[i]['qs']:assert q[0] in s
subprocess.run(['pdftoppm','-scale-to','1200','-png',str(out),str(home/'v')],check=True)
for a,b in [(1,4),(5,7)]:
    w=590;h=835
    canvas=Image.new('RGB',(2*w+8,2*h+8),'#CBD2D6')
    for k in range(a,b+1):
        p=Image.open(home/('v-%d.png'%k))
        p.thumbnail((w,h),Image.Resampling.LANCZOS)
        canvas.paste(p,((k-a)%2*(w+8),(k-a)//2*(h+8)))
    canvas.save(home/('contact%d.png'%a))
if '--publish' in sys.argv:
    dst.mkdir(parents=True,exist_ok=True)
    print('MD preview',md.read_text(encoding='utf-8')[-1150:])
    for f in [out,md]:
        target=dst/f.name
        if target.exists() and target.read_bytes()!=f.read_bytes():
            raise RuntimeError('Already exists: '+str(target))
        shutil.copyfile(f,target)
        print(target,target.stat().st_size)

