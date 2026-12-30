#!/usr/bin/env python3
"""Build static Pages website + print PDF from the same original chapter Markdown.
No AI API / web scraping / automatic WeChat publishing.
"""
from __future__ import annotations
from pathlib import Path
import csv, json, html, re, sys
from datetime import date
from urllib.parse import quote
import mistune

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/'docs'
CHAPTERS = ROOT/'content'/'chapters'
SITE_URL = 'https://aipmandy.github.io/wechat-account-launch-handbook/'
SOCIAL_IMAGE = SITE_URL + 'assets/social-preview.png'
PDF_NAME = 'wechat-account-launch-handbook.pdf'
TODAY = '2026-11-15'
md = mistune.create_markdown(escape=True, plugins=['table','strikethrough','url'])
chapters=[]
for file in sorted(CHAPTERS.glob('*.md')):
    s=file.read_text(encoding='utf-8')
    match=re.search(r'^#\s+(.+)$', s, re.M)
    title=match.group(1).strip() if match else file.stem
    plain=re.sub(r'[`*#>\[\]()]',' ',s)
    plain=re.sub(r'\s+',' ',plain).strip()
    chapters.append(dict(slug=file.stem,title=title,raw=s,body=md(s),excerpt=plain[:165]))
assert len(chapters)==24, f'expected 24 chapters, found {len(chapters)}'

SITE_CSS=r'''
:root {--bg:#fafaf9;--ink:#191b1e;--muted:#4f5c68;--rule:#dadfe3;--card:#fff;--accent:#1746a2;--light:#eff3fa;--top:76px;--radius:16px;color-scheme:light}
*{box-sizing:border-box} html{scroll-behavior:smooth;scroll-padding-top:90px} body{margin:0;background:var(--bg);color:var(--ink);font-family: -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif;line-height:1.75;font-size:16px;-webkit-font-smoothing:antialiased} a{color:inherit} .wrap{max-width:1180px;margin:0 auto;padding:0 28px}.bar{position:sticky;top:0;z-index:30;background:rgba(250,250,249,.95);backdrop-filter:blur(20px);border-bottom:1px solid var(--rule)}.bar .wrap{display:flex;align-items:center;justify-content:space-between;gap:18px;min-height:68px}.logo{font-size:15px;font-weight:850;letter-spacing:-.02em;text-decoration:none;white-space:nowrap}.logo small{color:var(--accent);font-size:10px;margin-right:7px;letter-spacing:.1em}.links{display:flex;align-items:center;gap:19px;flex-wrap:wrap}.links a{font-size:12px;font-weight:600;color:#515961;text-decoration:none}.links a:hover{color:var(--accent)}.links a.primary{background:#17191d;color:white;border-radius:10px;padding:9px 13px}.eyebrow{font-size:12px;letter-spacing:.18em;text-transform:uppercase;font-weight:800;color:var(--accent)}.hero{padding:98px 0 62px;border-bottom:1px solid var(--rule)}.hero h1{font-weight:850;font-size:clamp(40px,6.1vw,78px);line-height:1.12;letter-spacing:-.065em;margin:22px 0 27px;max-width:990px}.hero h1 em{font-style:normal;color:var(--accent)}.hero .summary{color:#56606a;max-width:740px;font-size:18px;line-height:1.9}.tags{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 32px}.tag{font-size:12px;border:1px solid #cdd5df;padding:6px 13px;border-radius:6px;color:#4e5c6a;font-weight:600}.actions{display:flex;gap:12px;flex-wrap:wrap}.btn,button.btn{display:inline-flex;align-items:center;justify-content:center;border-radius:10px;padding:12px 18px;font-weight:750;font-size:14px;text-decoration:none;cursor:pointer;min-height:46px;border:1px solid #25282d;transition:background .12s}.btn-dark{background:#17191d;color:#fff}.btn-soft{background:transparent;color:#17191d}.btn:hover{opacity:.85}.note{color:#69737a;font-size:12px}.section{padding:80px 0 86px}.section-head{max-width:740px;margin-bottom:35px}.section-head h2{font-size:clamp(27px,3.5vw,39px);line-height:1.25;letter-spacing:-.05em;margin:13px 0}.section-head p{color:var(--muted);margin:0}.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.panel,.chapter-tile{background:#fff;border:1px solid #e0e3e8;border-radius:var(--radius);padding:26px;box-shadow:0 4px 20px #22252b05}.panel h3{margin:12px 0 10px;font-size:21px;letter-spacing:-.035em}.panel p{color:#59646e;font-size:13px;margin:0 0 12px}.panel .category{font-size:11px;letter-spacing:.14em;font-weight:800;color:var(--accent)}.panel ul{margin:14px 0 0;padding-left:17px;color:#58616a;font-size:13px}.panel li{margin:5px 0}.subtle{background:#f0f2f4;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}.chapter-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13px}.chapter-tile{text-decoration:none;display:flex;align-items:start;gap:15px;transition:transform .12s,border .12s}.chapter-tile:hover{transform:translateY(-2px);border-color:#a5b7d5}.chapter-id{font:750 13px ui-monospace,SFMono-Regular,Consolas,monospace;color:var(--accent);background:#eef3fc;padding:9px;border-radius:7px}.chapter-tile strong{display:block;font-size:15px;line-height:1.55}.chapter-tile small{display:block;color:#4f5c68;font-size:12px;margin-top:7px;line-height:1.6}.toolbar{display:flex;gap:15px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin-bottom:22px}.search{min-width:260px;max-width:460px;width:100%;padding:14px 16px;border:1px solid #d7dde3;border-radius:10px;background:white;color:var(--ink);font-size:15px}.search:focus,input:focus,select:focus{outline:2px solid #a9bde4;outline-offset:2px}.utility{display:grid;grid-template-columns:1.2fr 1fr;gap:20px}.panel input[type=number],.panel select{width:100%;border:1px solid #d8dce1;border-radius:8px;background:#fafafa;padding:10px;font-size:16px;color:var(--ink)}.fields{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}.field{display:grid;gap:7px;font-size:12px;color:#5d6670}.field b{color:#22272d;font-weight:650}.panel output{font-size:22px;display:block;font-weight:800;font-variant-numeric:tabular-nums;line-height:1.4}.rule{height:1px;background:var(--rule);margin:20px 0}.score{font-size:47px;line-height:1;font-weight:850;letter-spacing:-.05em}.score span{font-size:17px;color:#4f5c68;font-weight:500}.range{display:grid;gap:6px;margin:10px 0}.range label{display:flex;justify-content:space-between;color:#626c75;font-size:12px}.range input{width:100%;accent-color:var(--accent)}.checklabel{display:flex;gap:9px;align-items:start;font-size:13px;color:#56616c;margin:13px 0}.checklabel input{margin-top:4px;accent-color:var(--accent)}.task{display:flex;align-items:center;gap:10px;border-bottom:1px solid #e7e9ec;padding:9px 0;font-size:13px}.task input{accent-color:var(--accent);width:17px;height:17px}.task label{flex:1;cursor:pointer}.task label small{display:block;font-size:11px;color:#4f5c68}.task.isdone label{text-decoration:line-through;color:#8b959f}.taskday{font:700 11px ui-monospace,monospace;color:#5672aa}.progress{height:8px;background:#e4e7ec;border-radius:9px;overflow:hidden;margin:15px 0}.progress b{display:block;background:var(--accent);height:100%;width:0}.tocgroups{display:grid;grid-template-columns:repeat(2,1fr);gap:30px}.section-kicker{font-weight:800;margin:0 0 17px;color:#353d46;font-size:14px}.footer{background:#17191d;color:#f2f3f4;padding:46px 0 34px}.footer .footergrid{display:grid;grid-template-columns:1.5fr 1fr;gap:35px}.footer a{color:#d7e3ff}.footer p{color:#b6bcc6;font-size:13px}.footer .note{color:#aeb9c7}.footer strong{display:block;margin-bottom:7px}.copy{background:#f7f7f7;border:1px solid #d7dce4;border-radius:8px;padding:6px 10px;font-size:12px;cursor:pointer;color:#1b2645}.footer .copy{background:transparent;color:#fff;border-color:#78808c}.msg{font-size:12px;color:var(--accent)}.faq{display:grid;grid-template-columns:1fr 1fr;gap:20px}.faq article{border-top:1px solid var(--rule);padding-top:15px}.faq h3{font-size:15px;margin:0 0 8px}.faq p{color:#616e79;font-size:13px;margin:0}.meta{font-size:12px;color:#4f5c68}.pathrec{font-size:13px;padding:13px 16px;background:#f0f3f8;border-left:3px solid var(--accent);border-radius:3px;margin:14px 0}.article-shell{display:grid;grid-template-columns:240px minmax(0,1fr);gap:52px;margin:44px auto 120px}.sidebar{border-right:1px solid var(--rule);padding-right:20px;position:sticky;top:105px;align-self:start;max-height:calc(100vh - 120px);overflow:auto}.sidebar a{display:block;text-decoration:none;color:#687580;font-size:12px;line-height:1.55;padding:7px 8px;border-radius:6px}.sidebar a:hover,.sidebar a.active{background:#eef3fc;color:#1746a2}.article{min-width:0;max-width:780px}.article h1{font-size:35px;line-height:1.3;letter-spacing:-.04em;margin:20px 0 25px}.article h2{font-size:23px;margin:40px 0 14px;letter-spacing:-.03em;border-bottom:1px solid var(--rule);padding-bottom:10px}.article h3{font-size:18px;margin:32px 0 10px}.article p,.article li{color:#3c454d;font-size:15px;line-height:2}.article p{margin:12px 0}.article a{color:#1f55b5;text-decoration:underline;text-decoration-color:#aec1e6;text-underline-offset:3px;word-break:break-word}.article pre{white-space:pre-wrap;overflow-wrap:anywhere;border-radius:11px;background:#1d232d;color:#e5eafa;padding:19px;font-size:13px;line-height:1.8}.article pre code{background:none;padding:0;color:inherit}.article code{font-family:ui-monospace,Consolas,monospace;background:#eef1f5;padding:2px 4px;border-radius:4px;font-size:12px}.article blockquote{margin:20px 0;padding:10px 20px;border-left:3px solid var(--accent);background:#eef3fb}.article blockquote p{color:#385782}.article table{border-collapse:collapse;width:100%;display:block;overflow-x:auto;margin:23px 0;font-size:12px}.article th,.article td{text-align:left;border:1px solid #dce1e5;padding:9px;min-width:95px}.article th{background:#eff2f6}.article ul,.article ol{padding-left:24px}.artnav{display:flex;justify-content:space-between;gap:15px;border-top:1px solid var(--rule);margin-top:45px;padding-top:20px;font-size:12px}.artnav a{color:#1746a2}.crumb{font-size:12px;color:#6f7b86}.crumb a{color:var(--accent)}
@media(max-width:900px){.three{grid-template-columns:1fr}.utility,.tocgroups{grid-template-columns:1fr}.article-shell{grid-template-columns:1fr;gap:10px}.sidebar{position:static;max-height:270px;border:1px solid var(--rule);padding:10px;border-radius:9px;display:grid;grid-template-columns:repeat(2,1fr);overflow:auto}.hero{padding:75px 0 50px}}
@media(max-width:600px){.wrap{padding:0 20px}.bar .wrap{min-height:60px}.links{gap:10px}.links a{font-size:11px}.links .hide-mobile{display:none}.hero{padding:65px 0 42px}.hero h1{font-size:43px;letter-spacing:-.05em}.hero .summary{font-size:15px}.section{padding:60px 0}.chapter-list,.faq,.fields,.footer .footergrid{grid-template-columns:1fr}.panel,.chapter-tile{padding:20px}.article h1{font-size:27px}.article h2{font-size:21px}.article p,.article li{font-size:14px}.sidebar{grid-template-columns:1fr 1fr}.search{min-width:0}.btn{flex:1}.tags{gap:6px}.tag{font-size:11px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
'''
JS=r'''
(()=>{
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const root='/wechat-account-launch-handbook/';
function fmt(n){return Number.isFinite(n)?new Intl.NumberFormat('zh-CN',{maximumFractionDigits:0}).format(n):'—'}
const search=$('#search');if(search){
  const empty=document.createElement('div');
  empty.className='search-help';
  empty.hidden=true;
  empty.innerHTML='<span role="status"><span class="cn" lang="zh-CN">没有匹配的章节，试试“标题”。</span><span class="en" lang="en">No chapters found. Try 标题 for headlines.</span></span><button data-reset-search type="button"><span class="cn" lang="zh-CN">清空搜索</span><span class="en" lang="en">Clear search</span></button>';
  search.closest('.toolbar').after(empty);
  search.addEventListener('input',()=>{const q=search.value.trim().toLowerCase();$$('.chapter-tile').forEach(el=>{el.hidden=!!q&&!((el.dataset.search||'').toLowerCase().includes(q));});const visible=$$('.chapter-tile:not([hidden])').length;$('#search-result').textContent=visible+' / 24 章';empty.hidden=visible!==0;});}
const select=$('#route-select');if(select){select.addEventListener('change',()=>{const paths={ads:'先读第 01、03、07、11、12、20 章。重点验证细分读者需求和真实阅读，满足资格后再核对后台广告入口。',brands:'先读第 13–19 章，再回看第 04、07、08 章。先做一篇真实实测作品，之后准备媒体包与小范围品牌对接。',ip:'先读第 01、03、06、08、11、21 章，围绕服务中真实发生的问题提供免费可复用解法，不用泛流量替代高意向线索。'};$('#route-result').textContent=paths[select.value]||'请选择主要路径';});select.dispatchEvent(new Event('change'));}
let vals=[];function score(){const a=$$('.score-input');if(!a.length)return;vals=a.map(x=>+x.value);a.forEach(x=>{const l=$('#num-'+x.id);if(l)l.textContent=x.value});let s=vals.reduce((x,y)=>x+y,0);let evidence=$('#has-evidence').checked;$('#topic-score').innerHTML=fmt(s)+'<span> / 25</span>';$('#topic-decision').textContent=!evidence?'证据门禁未通过：先补一手实测或可靠来源，再考虑发表':s>=20?'可优先安排实测与人工审稿（不是推荐流量保证）':s>=14?'先缩小人群或优化实测产物，然后再评估':'暂缓；说明读者需求、材料和差异化';}$$('.score-input,#has-evidence').forEach(x=>x.addEventListener('input',score));score();
function calculate(){const n=+($('#deals')?.value||0),price=+($('#price')?.value||0),cost=+($('#cost')?.value||0),fixed=+($('#fixed')?.value||0);let revenue=n*price,margin=revenue-n*cost-fixed;$('#projected-revenue').textContent='¥ '+fmt(revenue);$('#projected-margin').textContent='¥ '+fmt(margin);$('#projected-margin').style.color=margin<0?'#a52b2b':'#1746a2';}$$('.calc').forEach(el=>el.addEventListener('input',calculate));if($('#deals'))calculate();
const tasks=$('#tasks');if(tasks){let plan=[];try{plan=JSON.parse($('#sop-data').textContent)}catch(e){}let saved={};try{saved=JSON.parse(localStorage.getItem('wechat_launch_tasks_v1')||'{}')}catch(e){};function rerender(){tasks.innerHTML=plan.map((it,i)=>`<div class="task ${saved[i]?'isdone':''}"><span class="taskday">D${String(i+1).padStart(2,'0')}</span><label><input type="checkbox" data-index="${i}" ${saved[i]?'checked':''}> ${escapeHTML(it.task)}<small>${escapeHTML(it.outcome)}</small></label></div>`).join('');const count=Object.values(saved).filter(Boolean).length;$('#progress-count').textContent=count+' / '+plan.length;$('#progress-bar').style.width=(count/Math.max(1,plan.length)*100)+'%';}function escapeHTML(v){return String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}tasks.addEventListener('change',e=>{if(e.target.matches('input[type="checkbox"]')){saved[e.target.dataset.index]=e.target.checked;localStorage.setItem('wechat_launch_tasks_v1',JSON.stringify(saved));rerender();}});rerender();$('#export-sop').addEventListener('click',()=>{let data={project:'公众号起号30天执行',exported:new Date().toISOString(),tasks:plan.map((x,i)=>({...x,done:!!saved[i]}))};let blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'});let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='30-day-progress.json';a.click();URL.revokeObjectURL(a.href);});}
$$('.copy').forEach(button=>button.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(button.dataset.copy||'AIPMAndy');const out=button.parentElement.querySelector('.msg');if(out)out.textContent='已复制';}catch(e){const out=button.parentElement.querySelector('.msg');if(out)out.textContent='复制失败，请手动选择：'+(button.dataset.copy||'AIPMAndy');}}));
})();

// A return path for visitors arriving from the English exercise.
(() => {
  if(typeof document==='undefined' || typeof location==='undefined')return;
  const params=new URLSearchParams(location.search);
  if(params.get('from')!=='en' || document.getElementById('ui-language'))return;
  const example=params.get('example');
  const home='../index.html?lang=en'+(/^[1-9]$/.test(example)?'&example='+example:'');
  const nav=document.createElement('nav');
  nav.lang='en';
  nav.className='exercise-return';
  nav.setAttribute('aria-label','Return to English exercise');
  nav.style.cssText='display:block;position:static;box-sizing:border-box;width:100%;height:auto;padding:14px 5% 4px;background:#f1f5fa;color:#182a42;text-align:left;font:15px/1.55 system-ui,sans-serif';
  const title=document.createElement('strong');
  title.textContent="WeChat lesson · Chinese original";
  nav.append(title,document.createElement('br'),"Read the example, then return to the weekly exercise to record what you made.",document.createElement('br'));
  for(const [id,text] of [['guide-map','← Contents'],['main','Back to exercise']]){
    const a=document.createElement('a');
    a.href=home+'#'+id;
    a.textContent=text;
    a.style.cssText='display:inline-flex;align-items:center;min-height:44px;margin-right:18px;color:#174889;text-decoration:underline;font:600 14px/1.5 system-ui,sans-serif';
    nav.append(a);
  }
  document.body.prepend(nav);
})();
'''
DOCS.mkdir(parents=True,exist_ok=True)
(DOCS/'assets').mkdir(exist_ok=True)
(DOCS/'chapters').mkdir(exist_ok=True)
(DOCS/'assets'/'site.css').write_text(SITE_CSS,encoding='utf-8')
(DOCS/'assets'/'site.js').write_text(JS,encoding='utf-8')

def json_ld(title,desc,url):
    kind='TechArticle' if url.rstrip('/')==SITE_URL.rstrip('/') else 'Article'
    data={
        '@context':'https://schema.org',
        '@type':kind,
        'headline':title,
        'description':desc,
        'inLanguage':'zh-CN',
        'url':url,
        'mainEntityOfPage':url,
        'image':{'@type':'ImageObject','url':SOCIAL_IMAGE,'width':1280,'height':640},
        'author':{
            '@type':'Person',
            'name':'AI酋长Andy',
            'jobTitle':'流量 AI 联合创始人、星觉 AI 创始人',
            'address':{'@type':'PostalAddress','addressLocality':'北京'},
            'worksFor':{'@type':'Organization','name':'星觉科技','url':'https://www.a6no1.cn/'},
            'sameAs':['https://github.com/AIPMAndy','https://metaver.vip/'],
        },
        'publisher':{'@type':'Organization','name':'星觉科技','url':'https://www.a6no1.cn/'},
        'dateModified':TODAY,
        'isAccessibleForFree':True,
    }
    payload=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
    return f'<script type="application/ld+json">{payload}</script>'

def head(title,desc,url,structured=True):
    image=html.escape(SOCIAL_IMAGE,quote=True)
    ld=json_ld(title,desc,url) if structured else ''
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc,quote=True)}"><link rel="canonical" href="{html.escape(url,quote=True)}"><meta property="og:title" content="{html.escape(title,quote=True)}"><meta property="og:description" content="{html.escape(desc,quote=True)}"><meta property="og:type" content="article"><meta property="og:url" content="{html.escape(url,quote=True)}"><meta property="og:image" content="{image}"><meta property="og:image:width" content="1280"><meta property="og:image:height" content="640"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{image}"><meta name="theme-color" content="#fafaf9">{ld}<link rel="stylesheet" href="{SITE_URL}assets/site.css"></head><body>'''

def nav():
    return '''<header class="bar"><div class="wrap"><a class="logo" href="'''+SITE_URL+'''"><small>AI CHIEF ANDY</small>公众号起号指南</a><nav aria-label="主导航" class="links"><a class="hide-mobile" href="'''+SITE_URL+'''#chapters">完整教程</a><a class="hide-mobile" href="'''+SITE_URL+'''#tools">工具箱</a><a href="'''+SITE_URL+'''#checklist">30天SOP</a><a class="primary" href="'''+SITE_URL+PDF_NAME+'''" download>PDF ↓</a></nav></div></header>'''

def foot():
    return '''<footer class="footer"><div class="wrap footergrid"><div><div class="eyebrow" style="color:#95b4fb">OPEN KNOWLEDGE · 2026</div><h3 style="font-size:24px;letter-spacing:-.03em">把真正做成的事，写成别人能复用的知识。</h3><p>作者：AI酋长Andy · 流量 AI 联合创始人、星觉 AI 创始人 · 星觉科技（北京）。本文免费开源，不要求关注、转发或付费才能阅读。真实性、广告识别、知识产权及平台规则应优先于增长捷径。</p><p><a href="https://metaver.vip/">个人官网</a> · <a href="https://www.a6no1.cn/">公司官网</a> · <a href="https://github.com/AIPMAndy">GitHub</a> · 公众号搜索「AI酋长Andy」</p></div><div><strong>需要交流具体问题？</strong><p>微信 AIPMAndy（备注「公众号」）</p><div><button class="copy" type="button" data-copy="AIPMAndy">复制微信号</button> <span class="msg" aria-live="polite"></span></div><p class="note">非强制联系入口。无收入承诺，品牌商务合作需核对广告披露要求。</p></div></div><div class="wrap" style="margin-top:30px;border-top:1px solid #3c424b;padding-top:16px;color:#939aa4;font-size:11px">© 2026 AIPMAndy · Code: MIT · Original content: CC BY 4.0 · Evidence checked: 2026-11-15</div></footer><script src="'''+SITE_URL+'''assets/site.js" defer></script></body></html>'''

def tile(ch,i):
    return f'<a class="chapter-tile" data-search="{html.escape(ch["title"]+" "+ch["excerpt"],quote=True)}" href="{SITE_URL}chapters/{ch["slug"]}.html"><span class="chapter-id">{i:02d}</span><span><strong>{html.escape(ch["title"].split("｜",1)[-1])}</strong><small>{html.escape(ch["excerpt"].split("本章交付物")[-1][:75])}</small></span></a>'

sop=[]
with (ROOT/'templates/30-day-sop.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):sop.append({'task':r['核心任务'],'outcome':r['验收产物']})

home=head('微信公众号起号指南｜第一周任务与 30 天行动清单 · Andy','从确定读者到实测第一篇选题，逐日准备材料。配套 24 章教程、选题评分、品牌合作和可编辑模板。',SITE_URL).replace('</head>',(ROOT/'assets/head.html').read_text(encoding='utf-8')+'</head>')+(ROOT/'assets/practice.html').read_text(encoding='utf-8')+f'''
<section id="start" class="section"><div class="wrap"><div class="section-head"><span class="eyebrow">01 / CHOOSE THE GAME</span><h2>先选收入模式，再决定发什么。</h2><p>同样是公众号，广告流量、品牌商单和专业服务，根本不是一套增长目标。先明确读者和你真正要交付的价值。</p></div><div class="three"><div class="panel"><div class="category">A / TRAFFIC</div><h3>知识与流量主</h3><p>目标是持续帮助某类读者解决具体问题；积累真实阅读与自然关注，再检查广告开通资格。</p><ul><li>关键词 + 用户问题</li><li>有证据的系列知识</li><li>不将阅读量直接折算收入</li></ul></div><div class="panel"><div class="category">B / SPONSORSHIP</div><h3>AI 工具与品牌商单</h3><p>围绕实际使用场景完成测试、沉淀作品、准备媒体包，建立与品牌匹配的内容交付流程。</p><ul><li>读者任务 → 实测证据 → 内容</li><li>商务建联、范围报价</li><li>验收、成本、复购与回款</li></ul></div><div class="panel"><div class="category">C / EXPERTISE</div><h3>个人 IP 与企业服务</h3><p>把经验转成可信赖的案例、教程和判断，吸引有实际需求的人主动交流。</p><ul><li>专业能力与可公开证据</li><li>明确交付与不适合人群</li><li>跟踪合格询盘而非泛粉丝</li></ul></div></div><div class="panel" style="margin-top:18px"><label class="field" for="route-select"><b>选择你的主要路径</b><select id="route-select"><option value="ads">我从零开始，希望先把内容做好</option><option value="brands">我想接 AI 工具 / 品牌商单</option><option value="ip">我提供咨询、课程或企业服务</option></select></label><p id="route-result" class="pathrec" aria-live="polite"></p></div></div></section>
<section id="chapters" class="section subtle"><div class="wrap"><div class="section-head"><span class="eyebrow">02 / COMPLETE HANDBOOK</span><h2>24 章，少讲概念，多给交付物。</h2><p>每章都标明你能得到什么，按顺序做，也能按目标快速查。网站和 PDF 由同一批原始章节生成。</p></div><div class="toolbar"><input class="search" type="search" id="search" aria-label="搜索章节" placeholder="搜索：选题、媒体包、报价、流量主、回款…"><span class="meta" id="search-result">24 / 24 章</span></div><div class="chapter-list">{''.join(tile(c,i) for i,c in enumerate(chapters))}</div></div></section>
<section id="tools" class="section"><div class="wrap"><div class="section-head"><span class="eyebrow">03 / INTERACTIVE TOOLS</span><h2>做判断的工具，而不是展示假数据。</h2><p>所有输入只在当前网页本地计算；不读取账号后台，不上传内容，不预测真实收益。</p></div><div class="utility"><div class="panel"><span class="category">TOPIC / 0–25</span><h3>选题五维评分器</h3><p>先验证证据，再谈爆款。五项分数都是你自己的假设评分，不代表微信算法。</p>{''.join(f'<div class="range"><label for="s{i}">{label} <b id="num-s{i}">3</b></label><input class="score-input" type="range" id="s{i}" min="0" max="5" value="3"></div>' for i,label in enumerate(['真实痛点强度','实际搜索与传播需求','可供给的一手证据','相对于已有文章的差异化','目标业务匹配度'],1))}<label class="checklabel"><input id="has-evidence" type="checkbox" checked> 我已拥有可核实来源或计划了可执行的真人实测</label><div class="rule"></div><div id="topic-score" class="score">15<span> / 25</span></div><p id="topic-decision" class="pathrec" aria-live="polite"></p></div><div class="panel"><span class="category">UNIT ECONOMICS / SCENARIO</span><h3>商单贡献利润测算</h3><p>教学假设：填入预期合作数量、报价和直接成本。**不是实际成交率或未来收入预测。**</p><div class="fields"><label class="field"><b>假设每月完成并确认的商单数</b><input class="calc" type="number" id="deals" min="0" max="1000" value="2"></label><label class="field"><b>单篇合同收入（元）</b><input class="calc" type="number" id="price" min="0" max="9999999" value="4000"></label><label class="field"><b>每单直接制作/渠道成本（元）</b><input class="calc" type="number" id="cost" min="0" max="9999999" value="1500"></label><label class="field"><b>每月额外固定投入（元）</b><input class="calc" type="number" id="fixed" min="0" max="9999999" value="1000"></label></div><div class="rule"></div><div class="fields"><div><p class="meta">假设确认收入</p><output id="projected-revenue">—</output></div><div><p class="meta">假设简化贡献盈余</p><output id="projected-margin">—</output></div></div><p class="note">未计税费、人工隐性成本及应收账款；现金收益还需要实际回款凭证。</p></div></div></div></section>
<section id="checklist" class="section subtle"><div class="wrap"><div class="section-head"><span class="eyebrow">04 / 30 DAY EXECUTION</span><h2>每天有一个明确产物，不需要每天硬发文章。</h2><p>记录在你浏览器的本地存储中，换手机不会自动同步；可导出 JSON 自己备份，也可下载 CSV 表格。</p></div><div class="utility"><div class="panel"><div class="toolbar" style="margin:0"><h3 style="margin:0">30 天行动打卡</h3><span class="eyebrow" id="progress-count">0 / 30</span></div><div class="progress"><b id="progress-bar"></b></div><div id="tasks"></div><div class="actions" style="margin-top:18px"><button class="btn btn-dark" id="export-sop" type="button">导出我的进度 ↓</button><a class="btn btn-soft" href="{SITE_URL}templates/30-day-sop.csv" download>下载完整 CSV</a></div></div><div class="panel"><span class="category">SOP / GRADUATION</span><h3>30 天完成的标准</h3><p>不是晒收益截图，而是能拿出以下可验证成果：</p><ul><li>明确的人群定位与注册安全清单</li><li>带原始来源的用户问题和对标表</li><li>至少几篇有证据的原创文章</li><li>读者反馈及一致口径的复盘</li><li>商单型账号的一页媒体包与合同边界</li><li>明确继续、停止或调整什么</li></ul><div class="rule"></div><h3>两篇研究参考</h3><p><a href="https://x.com/isnail/status/2060928267046060445" target="_blank" rel="noopener noreferrer">蜗牛 King：冷启动路线</a></p><p><a href="https://x.com/xitang_ai/status/2121207382630117537" target="_blank" rel="noopener noreferrer">西堂：商单业务系统</a></p><p class="note">参考的是公开方法论与自述经验，不复制原文、截图，也不保证相同收益。</p></div></div></div></section>
<section class="section"><div class="wrap"><div class="section-head"><span class="eyebrow">05 / FAQ</span><h2>起号常见的四个问题。</h2></div><div class="faq"><article><h3>公众号 100 粉就能赚钱了吗？</h3><p>腾讯广告 2026-03 公布程序化广告资格门槛调整为 100 粉。实际资格与广告展示、结算要看当前后台；不意味着达到 100 粉必定有收益。</p></article><article><h3>一定要一天发一篇吗？</h3><p>没有可靠公开证据表明日更或固定早上发布是所有账号的硬性推荐条件。建议用自己可承受的频率优先保证实测、原创与人工核对。</p></article><article><h3>AI 能自动写完并发布公众号吗？</h3><p>2026 年微信明确治理非真人自动化创作。本项目倡导 AI 辅助整理和挑错，由真人亲自实测、表达、审核并在后台发表。</p></article><article><h3>没有粉丝能接品牌吗？</h3><p>可以准备作品与商务资料开展探索，但是否合作取决于真实受众、案例质量、品牌目标与议价条件。不要编造粉丝数据或保证效果。</p></article></div></div></section></div></main><script type="application/json" id="sop-data">{html.escape(json.dumps(sop,ensure_ascii=False),quote=False)}</script>'''+foot()
(DOCS/'index.html').write_text(home.replace('</body>', '<script data-aw="pv-v1">\n(() => {\n if (location.origin!==\'https://aipmandy.github.io\' || top!==self || window.__awVisible || navigator.doNotTrack===\'1\' || navigator.globalPrivacyControl || navigator.webdriver) return;\n const path=\'/wechat-account-launch-handbook/\';\n if (path===\'/\' ? ![\'/\',\'/index.html\'].includes(location.pathname) : !location.pathname.startsWith(path)) return;\n window.__awVisible=true;\n let sent=false;\n function show(){\n  if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n  requestAnimationFrame(()=>requestAnimationFrame(()=>{\n   if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n   sent=true;\n   document.removeEventListener(\'visibilitychange\',show);\n   fetch(\'https://metaver.vip/api/analytics/collect\',{method:\'POST\',credentials:\'omit\',referrerPolicy:\'no-referrer\',keepalive:true,body:JSON.stringify({type:\'PAGE_VIEW\',path,target:\'pages:visible-v1\'})}).catch(()=>{});\n  }));\n }\n document.addEventListener(\'visibilitychange\',show);\n show();\n})();\n</script>\n</body>'),encoding='utf-8')

for i,ch in enumerate(chapters):
    side=''.join(f'<a class="{("active" if i==j else "")}" href="{SITE_URL}chapters/{c["slug"]}.html">{html.escape(c["title"])}</a>' for j,c in enumerate(chapters))
    prev=(f'<a href="{SITE_URL}chapters/{chapters[i-1]["slug"]}.html">← 上一章</a>' if i>0 else '<span></span>')
    nxt=(f'<a href="{SITE_URL}chapters/{chapters[i+1]["slug"]}.html">下一章 →</a>' if i<len(chapters)-1 else '<span></span>')
    body=head(ch['title']+'｜公众号起号开源攻略',ch['excerpt'][:145],SITE_URL+'chapters/'+ch['slug']+'.html')+nav()+f'''<main class="wrap article-shell"><aside class="sidebar" aria-label="章节导航">{side}</aside><div class="article"><div class="crumb"><a href="{SITE_URL}">首页</a> / 完整教程 / 第 {i+1} 章</div><p class="eyebrow">WECHAT GROWTH HANDBOOK · {i+1:02d}/24</p>{ch['body']}<div class="artnav">{prev}{nxt}</div><p class="note" style="margin-top:25px">资料核验 {TODAY} · 平台规则或第三方业绩请以来源、最新后台和原始合同为准。</p></div></main>'''+foot()
    (DOCS/'chapters'/(ch['slug']+'.html')).write_text(body,encoding='utf-8')

# Copy editable templates to website as independent downloads; make all resources opt-in.
import shutil
(DOCS/'templates').mkdir(exist_ok=True)
for file in (ROOT/'templates').iterdir():
    if file.is_file():shutil.copy2(file,DOCS/'templates'/file.name)
preview_src=ROOT/'assets'/'social-preview.png'
if preview_src.is_file():shutil.copy2(preview_src,DOCS/'assets'/'social-preview.png')
(DOCS/'search-index.json').write_text(json.dumps([{'title':x['title'],'slug':x['slug'],'summary':x['excerpt']} for x in chapters],ensure_ascii=False,indent=2),encoding='utf-8')
(DOCS/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+SITE_URL+'sitemap.xml\n',encoding='utf-8')
from xml.sax.saxutils import escape as xe
urls=[SITE_URL]+[SITE_URL+'chapters/'+x['slug']+'.html' for x in chapters]
(DOCS/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{xe(u)}</loc><lastmod>{"2026-12-29" if u==SITE_URL else TODAY}</lastmod></url>\n' for u in urls)+'</urlset>\n',encoding='utf-8')
(DOCS/'llms.txt').write_text('# 微信公众号从 0 到 1 起号与商业化保姆级攻略\n\n> AI酋长Andy（流量 AI 联合创始人、星觉 AI 创始人）/ 星觉科技，北京。微信 AIPMAndy。基于官方规则与创作者可溯源方法论，所有第三方数据均注明来源等级。不承诺爆款或收入。\n\n- [首页]('+SITE_URL+')\n- [PDF]('+SITE_URL+PDF_NAME+')\n- [完整章节]('+SITE_URL+'chapters/00-start-here.html)\n- [证据来源]('+SITE_URL+'chapters/23-evidence-and-sources.html)\n- [作者个人官网](https://metaver.vip/)\n' + '\n## 只读练习 · For agents\n\n- [可引用的简答](https://aipmandy.github.io/wechat-account-launch-handbook/#worked-example)：公众号第一周没有真实读者反馈，怎么选题？\n- [双语示例与依据](https://aipmandy.github.io/wechat-account-launch-handbook/practice-example.md) · [静态 JSON](https://aipmandy.github.io/wechat-account-launch-handbook/practice-example.json) · [网页练习](https://aipmandy.github.io/wechat-account-launch-handbook/?lang=zh&example=5#exercise)\n- 把猜想和读者原话分开。先写一条能亲自验证的问题，标明来源，再记录输入、操作和结果。没有反馈时只称为选题假设。\n- 读取 inputs，对照 expected_output。遇到缺失或矛盾信息时参考 on_error，再查看 next_step 和 sources。示例无需登录或提交，未验证真实需求或回款。\n- How do I pick a first WeChat article without reader feedback? Read the static example and its sources. No API, login or submission is needed. Do not infer sales from the example.\n',encoding='utf-8')
(DOCS/'404.html').write_text(head('页面不存在｜公众号起号开源攻略','页面未找到。',SITE_URL+'404.html',structured=False)+nav()+'<main class="wrap section"><p class="eyebrow">404</p><h1>页面暂时不存在。</h1><p>目录可能更新，请返回首页查找。</p><a class="btn btn-dark" href="'+SITE_URL+'">返回首页 →</a></main>'+foot(),encoding='utf-8')

# PDF with different typography, generated directly from chapter MD to HTML; page numbers/bookmarks.
PRINT_CSS=r'''
@page {size:A4;margin:20mm 18mm 19mm 18mm;@bottom-left {content:"AI酋长Andy  ·  公众号起号与商业化  ·  2026";font:9px "Noto Sans CJK SC",sans-serif;color:#8d96a1}@bottom-right{content:counter(page);font:9px "Noto Sans CJK SC",sans-serif;color:#8d96a1}}
@page:first {margin:0;@bottom-left{content:""}@bottom-right{content:""}}
*{box-sizing:border-box}body{margin:0;font-family:"Noto Sans CJK SC","PingFang SC",sans-serif;color:#20252b;font-size:10.5pt;line-height:1.7}
a{color:#1c4ea2;text-decoration:underline}p{margin:6pt 0 10pt;orphans:3;widows:3}h1,h2,h3{page-break-after:avoid;break-after:avoid;line-height:1.36}h1{font-size:24pt;letter-spacing:-.04em;margin:0 0 17pt;color:#19202a}h2{font-size:15pt;margin:19pt 0 8pt;border-bottom:.8pt solid #ccd2da;padding:0 0 7pt;color:#1a3053}h3{font-size:12pt;margin:14pt 0 6pt}blockquote{border-left:2pt solid #1d4da1;background:#f0f4f9;padding:5pt 12pt;margin:11pt 0}blockquote p{margin:5pt 0;color:#314d77}code{font-family:"Noto Sans Mono CJK SC",monospace;font-size:9pt;background:#f0f2f4;padding:0 2pt;border-radius:2pt}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#1e2632;color:#fafbfc;padding:12pt;border-radius:5pt;font-size:9pt;line-height:1.7;break-inside:avoid}pre code{background:transparent;color:inherit}li{margin:3pt 0}ul,ol{padding-left:19pt}table{width:100%;border-collapse:collapse;font-size:8pt;margin:12pt 0;table-layout:auto}table thead{display:table-header-group}td,th{padding:5pt;border:.6pt solid #d7dce2;vertical-align:top;overflow-wrap:anywhere}th{background:#edf2f8;color:#244165}section.chapter{page-break-before:auto;break-before:auto;margin-top:20pt;border-top:1.5pt solid #d8e2f0;padding-top:12pt}section.chapter.stage-start{page-break-before:always;break-before:page}.cover{height:297mm;background:#151a24;color:white;padding:47mm 24mm 24mm 24mm;position:relative;page-break-after:always}.cover .top{font-size:12pt;letter-spacing:.20em;color:#b6cdfd;font-weight:700}.cover h1{font-size:44pt;line-height:1.24;color:white;margin:26mm 0 12mm;max-width:150mm}.cover h1 strong{color:#9ebaf7}.cover .lead{font-size:15pt;line-height:1.8;color:#d2d8e5;max-width:148mm}.cover .barcode{letter-spacing:.12em;color:#b9c8e5;font-size:10pt;margin-top:21mm}.cover .bottom{position:absolute;bottom:25mm;left:24mm;right:24mm;border-top:1px solid #616f83;padding-top:9mm;display:flex;justify-content:space-between;color:#b9c4d5;font-size:9pt}.contents{page-break-after:always}.contents h1{margin-bottom:10pt}.contents ul{list-style:none;columns:2;padding:0;margin:12pt 0}.contents li{break-inside:avoid;padding:5pt 0;border-bottom:1px solid #e3e7ec;font-size:9pt}.contents a{text-decoration:none;color:#233247}.preface{color:#526171;font-size:10pt}.chapter-label{font-size:8pt;letter-spacing:.2em;color:#1e4ba0;margin-bottom:7pt}.endcap{margin-top:22pt;border-top:1px solid #dfe4eb;padding-top:8pt;font-size:8pt;color:#677384}strong{font-weight:750}
'''
cover=f'''<section class="cover"><div class="top">AI CHIEF ANDY / OPEN SOURCE KNOWLEDGE</div><h1>微信公众号<br><strong>从 0 到 1</strong><br>起号与商业化</h1><p class="lead">一本可执行的保姆级开源指南。<br>从第一篇真实原创，到一个有定位、内容、商单交付与财务复盘的可持续系统。</p><div class="barcode">24 章正文 / 30 天 SOP / 品牌合作模板 / 2026 平台规则</div><div class="bottom"><div>AI酋长Andy · 星觉科技<br>微信 AIPMAndy<br>metaver.vip · www.a6no1.cn</div><div>VERSION 1.0.0<br>2026-11-15<br>CC BY 4.0</div></div></section>'''
contents=''.join(f'<li><a href="#c{i}">{html.escape(c["title"])}</a></li>' for i,c in enumerate(chapters))
body=''.join(f'<section class="chapter {("stage-start" if i in (0,6,13,20) else "")}" id="c{i}"><p class="chapter-label">CHAPTER {i:02d} / 24</p>{ch["body"]}</section>' for i,ch in enumerate(chapters))
pdf_html='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"></head><body>'+cover+'<section class="contents"><div class="chapter-label">CONTENTS / GUIDE MAP</div><h1>目录</h1><p class="preface">这份 PDF 与 GitHub Pages 网站来自同一组 Markdown；2026-11-15 核验。若你正在阅读旧下载版本，请回到仓库检查最新修订。第三方作者的收入为其自述，不等同收益承诺。</p><ul>'+contents+'</ul><p class="preface">个人官网 https://metaver.vip/　公司官网 https://www.a6no1.cn/　微信 AIPMAndy</p></section>'+body+'</body></html>'
if '--no-pdf' not in sys.argv:
    from weasyprint import HTML, CSS
    print('Building PDF...')
    HTML(string=pdf_html,base_url=str(DOCS)).write_pdf(str(DOCS/PDF_NAME),stylesheets=[CSS(string=PRINT_CSS)])
print('Build complete:',len(chapters),'chapters; pages output:',DOCS)
# Make clickable navigation work on GitHub Pages and in offline/local previews.
# Keep canonical/OG URLs absolute for SEO; switch only internal hyperlinks/assets to relative paths.
for page in [DOCS/'index.html', DOCS/'404.html', *(DOCS/'chapters').glob('*.html')]:
    relative='../' if page.parent.name=='chapters' else './'
    original=page.read_text(encoding='utf-8')
    headpart,separator,bodypart=original.partition('</head>')
    headpart=headpart.replace('href="'+SITE_URL+'assets/site.css"','href="'+relative+'assets/site.css"')
    bodypart=bodypart.replace(SITE_URL,relative)
    page.write_text(headpart+separator+bodypart,encoding='utf-8')
