"""把按章节组织的选择题题库（Markdown）构建成单文件答题网站 HTML。

用法：
    python scripts/build_quiz.py --data <题库目录> --out <输出.html> --title "课程名" [--sub "简介"]

- --data 目录下每个 .md 文件即一章，章节顺序按文件名排序（建议 "01-章节名.md"）。
- 文件首行 `# 标题` 覆盖文件名为章节名；`> 副标题` 引用行作为章节卡片描述。
- 题库格式约定见 references/quiz-format.md（生成器用正则精确解析，勿改动结构）。
"""
import argparse
import json
import re
import zlib
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--data", required=True, help="题库目录（每个 .md = 一章）")
parser.add_argument("--out", required=True, help="输出 HTML 路径")
parser.add_argument("--title", default="选择题自测", help="网站标题（也用于错题集存储隔离）")
parser.add_argument("--sub", default="", help="首页副标题")
parser.add_argument("--badge", default="", help="首页徽章文字（默认取 --title）")
parser.add_argument("--footer", default="由课件生成 · 数据保存在本机浏览器，不联网")
args = parser.parse_args()

DATA_DIR = Path(args.data)
OUT = Path(args.out)
TITLE = args.title
SUB = args.sub or f"共 __TOTAL__ 题 · 答错自动收录错题集，重练答对自动移出"
BADGE = args.badge or TITLE
FOOTER = args.footer

# —— 题库解析（格式见 references/quiz-format.md）——
BLOCK = re.compile(
    r"\*\*(\d+)\.\*\*\s*([^\n]+?)\（\s*\）\s*\n"
    r"((?:(?:- [A-D]\.\s*[^\n]+)\n?)+?)"
    r"\s*<details>.*?"
    r"(?:\*\*)?【?\s*答案：([A-D])\s*】?(?:\*\*)?"
    r".*?"
    r"(?:\*\*)?【?\s*解析：\s*】?(?:\*\*)?\s*(.*?)</details>",
    re.S,
)
OPT = re.compile(r"- ([A-D])\.\s*(.+)$", re.M)
H2 = re.compile(r"^##\s+(.+)$")
H1 = re.compile(r"^#\s+(.+)$", re.M)
QUOTE = re.compile(r"^>\s*(.+)$", re.M)


def parse_file(path):
    text = path.read_text(encoding="utf-8")
    questions = []
    cur_section = ""
    for m in BLOCK.finditer(text):
        last = list(H2.finditer(text[: m.start()]))
        cur_section = last[-1].group(1).strip() if last else cur_section
        num, stem, opts_text, ans_letter, explain = m.groups()
        opts = [om.group(2).strip() for om in OPT.finditer(opts_text)]
        assert len(opts) == 4, f"bad options in {path.name} #{num}: {opts}"
        ans_idx = "ABCD".index(ans_letter)
        explain = re.sub(r"\s*\n\s*", " ", explain).strip().rstrip("】")
        questions.append(
            {
                "id": f"{path.stem}-{num}",
                "section": cur_section,
                "q": stem.strip(),
                "options": opts,
                "answer": ans_idx,
                "explain": explain,
            }
        )
    # 章节名：首行 H1 优先，否则用文件名
    h1 = H1.search(text)
    title = h1.group(1).strip() if h1 else path.stem
    # 副标题：首个 `> 引用行`
    q = QUOTE.search(text)
    subtitle = q.group(1).strip() if q else ""
    return title, subtitle, questions


files = sorted(DATA_DIR.glob("*.md"), key=lambda p: p.name)
assert files, f"no .md files found in {DATA_DIR}"

chapters = []
for f in files:
    title, subtitle, qs = parse_file(f)
    for q in qs:
        if not q["section"]:
            q["section"] = title
    chapters.append({"title": title, "subtitle": subtitle, "questions": qs})
    print(f"{title}: {len(qs)} 题")

total = sum(len(c["questions"]) for c in chapters)
print(f"TOTAL: {total} 题")

bank_json = json.dumps(chapters, ensure_ascii=False).replace("</", "<\\/")
ls_key = f"quiz_wrong_{zlib.crc32(TITLE.encode('utf-8')) & 0xFFFFFFFF:08x}"

CSS = """
:root{
  --ink:#1d2539; --sub:#5c667a; --card:#ffffff; --bg:#eef1f7;
  --accent:#2f4f8f; --accent-2:#4a6cc3; --gold:#c9a227;
  --ok:#1f8a4c; --ok-bg:#e7f5ec; --bad:#b02a37; --bad-bg:#fdecee;
  --line:#e3e8f0; --radius:14px;
}
*{box-sizing:border-box; margin:0; padding:0;}
html,body{height:100%;}
body{
  font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
  background:linear-gradient(180deg,#eef1f7 0%,#e6eaf4 100%);
  color:var(--ink); line-height:1.6; padding:24px 16px 60px;
}
.wrap{max-width:760px; margin:0 auto;}
header.top{ text-align:center; margin-bottom:22px; }
header.top .badge{
  display:inline-block; font-size:12px; letter-spacing:2px; color:var(--accent);
  border:1px solid var(--accent); border-radius:999px; padding:4px 14px; margin-bottom:10px;
  background:#fff;
}
header.top h1{font-size:26px; font-weight:700;}
header.top p.sub{color:var(--sub); font-size:13px; margin-top:6px;}
.view{display:none;}
.view.active{display:block;}

.sec-title{font-size:14px; font-weight:700; color:var(--sub); margin:22px 0 10px; letter-spacing:1px;}
.grid{display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px;}
.ch-card{
  background:var(--card); border:1px solid var(--line); border-radius:var(--radius);
  padding:16px 18px; cursor:pointer; transition:transform .12s ease, box-shadow .12s ease;
  box-shadow:0 1px 3px rgba(20,30,60,.05);
}
.ch-card:hover{transform:translateY(-2px); box-shadow:0 6px 16px rgba(20,30,60,.10);}
.ch-card .name{font-weight:700; font-size:15px; margin-bottom:4px;}
.ch-card .desc{font-size:12px; color:var(--sub);}
.ch-card .count{display:inline-block; margin-top:10px; font-size:12px; color:var(--accent);
  background:#edf1fa; border-radius:999px; padding:2px 10px;}
.mode-row{display:flex; gap:10px; flex-wrap:wrap;}
.mode-btn{
  flex:1; min-width:150px; background:var(--card); border:1.5px solid var(--line);
  border-radius:var(--radius); padding:14px 16px; cursor:pointer; text-align:left;
  transition:border-color .12s ease, box-shadow .12s ease;
}
.mode-btn:hover{border-color:var(--accent-2); box-shadow:0 4px 12px rgba(20,30,60,.08);}
.mode-btn .t{font-weight:700; font-size:14px;}
.mode-btn .d{font-size:12px; color:var(--sub); margin-top:2px;}
.mode-btn.empty .t{color:var(--sub);}
.note{font-size:12px; color:var(--sub); margin-top:14px;}

.quiz-head{display:flex; align-items:center; gap:12px; margin-bottom:14px; flex-wrap:wrap;}
.quiz-head .meta{flex:1; font-size:13px; color:var(--sub);}
.quiz-head .meta b{color:var(--ink);}
.progress{height:8px; background:#dde3ee; border-radius:999px; overflow:hidden; margin-bottom:18px;}
.progress i{display:block; height:100%; width:0%; background:linear-gradient(90deg,var(--accent-2),var(--accent)); border-radius:999px; transition:width .25s ease;}
.q-card{
  background:var(--card); border:1px solid var(--line); border-radius:var(--radius);
  padding:22px 24px; box-shadow:0 2px 8px rgba(20,30,60,.06);
}
.q-tag{font-size:12px; color:var(--accent); background:#edf1fa; border-radius:999px;
  display:inline-block; padding:2px 10px; margin-bottom:12px;}
.q-stem{font-size:16px; font-weight:600; margin-bottom:16px;}
.opt{
  display:flex; align-items:flex-start; gap:10px; width:100%; text-align:left;
  background:#f8f9fc; border:1.5px solid var(--line); border-radius:10px;
  padding:11px 14px; margin-bottom:9px; cursor:pointer; font-size:14px;
  transition:border-color .1s ease, background .1s ease; color:var(--ink);
}
.opt:hover{border-color:var(--accent-2);}
.opt .k{flex:none; width:26px; height:26px; border-radius:50%; background:#e4e9f4; color:var(--accent);
  display:flex; align-items:center; justify-content:center; font-weight:700; font-size:13px;}
.opt.sel{border-color:var(--accent-2); background:#edf2fc;}
.opt.sel .k{background:var(--accent-2); color:#fff;}
.opt.ok{border-color:var(--ok); background:var(--ok-bg);}
.opt.ok .k{background:var(--ok); color:#fff;}
.opt.no{border-color:var(--bad); background:var(--bad-bg);}
.opt.no .k{background:var(--bad); color:#fff;}
.opt.lock{cursor:default;}
.act{display:flex; gap:10px; margin-top:18px;}
.btn{
  border:none; border-radius:10px; padding:11px 20px; font-size:14px; font-weight:600; cursor:pointer;
  font-family:inherit;
}
.btn-primary{background:var(--accent); color:#fff; flex:1;}
.btn-primary:hover{background:var(--accent-2);}
.btn-ghost{background:#e8ecf4; color:var(--accent);}
.btn-ghost:hover{background:#dce3f0;}
.btn-mini{padding:5px 12px; font-size:12px; border-radius:8px; background:#e8ecf4; color:var(--accent);
  border:none; cursor:pointer; font-family:inherit;}
.btn-mini:hover{background:#dce3f0;}
.btn-mini.danger{background:var(--bad-bg); color:var(--bad);}
.btn-mini.danger:hover{background:#f8d5da;}
.fb{margin-top:16px; border-radius:10px; padding:14px 16px; font-size:14px; display:none;}
.fb.show{display:block;}
.fb.ok{background:var(--ok-bg); border:1px solid #bfe5cd;}
.fb.bad{background:var(--bad-bg); border:1px solid #f2c3c8;}
.fb .hd{font-weight:700; margin-bottom:4px;}
.fb .ex{color:#333e55;}

.res-card{background:var(--card); border:1px solid var(--line); border-radius:var(--radius);
  padding:26px; box-shadow:0 2px 8px rgba(20,30,60,.06); text-align:center;}
.ring{width:150px; height:150px; margin:6px auto 14px; position:relative;}
.ring svg{transform:rotate(-90deg);}
.ring .val{position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center;}
.ring .val b{font-size:34px;}
.ring .val span{font-size:12px; color:var(--sub);}
.res-score{font-size:15px; margin-bottom:6px;}
.advice{display:inline-block; margin-top:10px; font-size:13px; background:#f3f6fb; border:1px solid var(--line);
  border-radius:999px; padding:6px 16px; color:var(--sub);}
.wrong-list{margin-top:22px; text-align:left;}
.wrong-list h3{font-size:14px; margin-bottom:10px; color:var(--sub);}
.w-item{border:1px solid var(--line); border-radius:10px; padding:12px 14px; margin-bottom:8px; background:#fafbfe;}
.w-item .qq{font-size:13px; font-weight:600;}
.w-item .mm{font-size:12px; color:var(--sub); margin-top:4px;}
.w-item .mm .y{color:var(--bad);}
.w-item .mm .n{color:var(--ok);}
.w-item .ex{margin-top:6px; font-size:13px; color:#333e55; background:#f3f6fb; border-radius:8px; padding:8px 10px;}
.wb-ch{margin:18px 0 8px; font-size:13px; color:var(--accent); font-weight:700;}
.wb-acts{display:flex; gap:8px; margin-top:8px; flex-wrap:wrap;}
footer{text-align:center; font-size:12px; color:#9aa3b5; margin-top:26px;}
"""

JS = """
const BANK = __BANK__;
const LS_WRONG = "__LS_KEY__";
let state = null;
const $ = id => document.getElementById(id);
const now = () => Date.now();

function shuffle(a){ a=a.slice(); for(let i=a.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; } return a; }

/* ---- 错题集（localStorage）---- */
function wrongBook(){ try{ const r=JSON.parse(localStorage.getItem(LS_WRONG)||"[]"); return Array.isArray(r)? r : []; }catch(e){ return []; } }
function saveBook(b){ localStorage.setItem(LS_WRONG, JSON.stringify(b)); }
function addWrong(id){ const b=wrongBook(); const it=b.find(x=>x.id===id);
  if(it){ it.count++; it.last=now(); } else b.push({id, count:1, last:now()});
  if(b.length>200) b.splice(0, b.length-200); saveBook(b); }
function removeWrong(id){ saveBook(wrongBook().filter(x=>x.id!==id)); }
function clearWrongBook(){ saveBook([]); }
function wrongIds(){ return wrongBook().map(x=>x.id); }
function qById(id){ for(const c of BANK) for(const q of c.questions) if(q.id===id) return {q, chapter:c.title}; return null; }

function show(v){ ["home","quiz","result","wrongbook"].forEach(id=> $(id+"View").classList.toggle("active", id===v)); if(v!=="quiz") window.scrollTo(0,0); }

function renderHome(){
  const g=$("chGrid"); g.innerHTML="";
  BANK.forEach((c,i)=>{ const d=document.createElement("div"); d.className="ch-card";
    d.innerHTML=`<div class="name">${c.title}</div>` + (c.subtitle? `<div class="desc">${c.subtitle}</div>`:"") + `<span class="count">${c.questions.length} 题</span>`;
    d.onclick=()=>startChapters([i], false); g.appendChild(d); });
  const wb=wrongBook();
  $("wbCount").textContent = wb.length ? `${wb.length} 道` : "暂无错题";
  $("wbCard").classList.toggle("empty", !wb.length);
}

function startChapters(chapIdxs, wrongOnly){
  let qs=[];
  if(wrongOnly){
    const set=new Set(wrongIds());
    BANK.forEach((c,ci)=>{ if(chapIdxs.includes(ci)) c.questions.forEach(q=>{ if(set.has(q.id)) qs.push(q); }); });
    if(!qs.length){ alert("当前章节没有错题记录"); return; }
    startQs(qs, `错题重练 · ${qs.length} 题`);
  } else {
    chapIdxs.forEach(ci=>{ qs=qs.concat(BANK[ci].questions); });
    startQs(qs, `章节：${chapIdxs.map(ci=>BANK[ci].title).join("、")} · ${qs.length} 题`);
  }
}
function startQs(qs, meta){
  state={ qs:shuffle(qs), idx:0, right:0, wrong:[], meta };
  $("quizMeta").innerHTML = meta;
  show("quiz"); renderQ();
}
function startAll(){ startChapters(BANK.map((c,i)=>i), false); }
function startWrong(){ startChapters(BANK.map((c,i)=>i), true); }
function startOne(id){ const rec=qById(id); if(!rec) return; startQs([rec.q], `错题重练 · ${rec.chapter} · 单题`); }
function again(){ startAll(); }

function renderQ(){
  const q=state.qs[state.idx], n=state.idx+1, total=state.qs.length;
  $("progressBar").style.width = (n/total*100)+"%";
  $("counter").textContent = `第 ${n} / ${total} 题`;
  $("scoreNow").textContent = `答对 ${state.right} / ${n-1}`;
  $("qTag").textContent = q.section;
  $("qStem").textContent = `${n}. ${q.q}`;
  const box=$("opts"); box.innerHTML="";
  q.options.forEach((op,oi)=>{ const b=document.createElement("button"); b.className="opt";
    b.innerHTML=`<span class="k">${"ABCD"[oi]}</span><span>${op}</span>`;
    b.onclick=()=>selectOpt(oi); box.appendChild(b); });
  $("fb").className="fb"; $("fb").innerHTML="";
  $("submitBtn").disabled=false; $("submitBtn").textContent="提交答案"; $("submitBtn").style.display="";
  $("nextBtn").style.display="none"; state.sel=-1; state.done=false;
}
function selectOpt(i){ if(state.done) return; state.sel=i;
  [...$("opts").children].forEach((el,oi)=> el.classList.toggle("sel", oi===i)); }

function submit(){
  if(state.sel<0){ alert("请先选择一个答案"); return; }
  const q=state.qs[state.idx], ok = state.sel===q.answer;
  if(ok){ state.right++; removeWrong(q.id); }   /* 答对 → 自动移出错题集 */
  else { state.wrong.push({q, sel:state.sel}); addWrong(q.id); }
  [...$("opts").children].forEach((el,oi)=>{ el.classList.add("lock");
    if(oi===q.answer) el.classList.add("ok"); else if(oi===state.sel) el.classList.add("no"); });
  const fb=$("fb"); fb.className="fb show "+(ok?"ok":"bad");
  fb.innerHTML = ok ? `<div class="hd">✅ 回答正确</div><div class="ex">${q.explain}</div>`
    : `<div class="hd">❌ 回答错误，正确答案是 ${"ABCD"[q.answer]}</div><div class="ex">${q.explain}</div>`;
  $("scoreNow").textContent = `答对 ${state.right} / ${state.idx+1}`;
  $("submitBtn").style.display="none"; $("nextBtn").style.display=""; state.done=true;
}
function next(){ state.idx++; if(state.idx>=state.qs.length){ finish(); return; } renderQ(); }

function finish(){
  const total=state.qs.length, right=state.right, wrong=state.wrong;
  const pct = Math.round(right/total*100);
  const c=2*Math.PI*54;
  $("ringFg").style.strokeDasharray = `${c*pct/100} ${c}`;
  $("ringVal").innerHTML = `<b>${pct}%</b><span>${right} / ${total}</span>`;
  $("resScore").textContent = `答对 ${right} 题 · 答错 ${total-right} 题`;
  const advice = pct<60 ? "正确率低于 60%：建议先重读对应章节笔记，再回来挑战"
    : pct<80 ? "正确率 60%–80%：基础不错，推荐“错题集”巩固薄弱点"
    : "正确率 80% 以上：掌握得很好！可挑战全章混合模式";
  $("resAdvice").textContent = advice;
  const wl=$("wrongList");
  if(wrong.length){ wl.style.display="";
    wl.querySelector("h3").textContent=`本轮错题回顾（${wrong.length} 道）`;
    const box=$("wrongItems"); box.innerHTML="";
    wrong.forEach(w=>{ const d=document.createElement("div"); d.className="w-item";
      d.innerHTML=`<div class="qq">${w.q.q}</div>
        <div class="mm">你的答案：<span class="y">${"ABCD"[w.sel]}. ${w.q.options[w.sel]}</span><br>
        正确答案：<span class="n">${"ABCD"[w.q.answer]}. ${w.q.options[w.q.answer]}</span><br>${w.q.explain}</div>`;
      box.appendChild(d); });
  } else wl.style.display="none";
  show("result"); window.scrollTo(0,0);
}

/* ---- 错题集视图 ---- */
function fmtTime(t){ const d=new Date(t); const p=n=>String(n).padStart(2,"0");
  return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`; }

function renderWrongBook(){
  const wb = wrongBook().sort((a,b)=>b.last-a.last);
  const box=$("wbItems"); box.innerHTML="";
  $("wbEmpty").style.display = wb.length ? "none" : "block";
  $("wbSummary").textContent = `共 ${wb.length} 道错题（按最近答错时间排序）`;
  if(!wb.length) return;
  const groups={};
  wb.forEach(r=>{ const rec=qById(r.id); if(!rec) return;
    (groups[rec.chapter]=groups[rec.chapter]||[]).push({...r, q:rec.q}); });
  Object.entries(groups).forEach(([ch,items])=>{
    const h=document.createElement("h4"); h.className="wb-ch"; h.textContent=`${ch} · ${items.length} 题`; box.appendChild(h);
    items.forEach(it=>{
      const d=document.createElement("div"); d.className="w-item";
      d.innerHTML=`<div class="qq">${it.q.q}</div>
        <div class="mm">答错 ${it.count} 次 · ${fmtTime(it.last)}</div>
        <div class="mm">正确答案：<span class="n">${"ABCD"[it.q.answer]}. ${it.q.options[it.q.answer]}</span></div>
        <div class="ex" style="display:none">${it.q.explain}</div>
        <div class="wb-acts">
          <button class="btn btn-mini" onclick="toggleEx(this)">解析</button>
          <button class="btn btn-mini" onclick="startOne('${it.q.id}')">重练本题</button>
          <button class="btn btn-mini danger" onclick="dropWrong('${it.q.id}')">移出</button>
        </div>`;
      box.appendChild(d);
    });
  });
}
function toggleEx(btn){ const ex=btn.parentElement.previousElementSibling;
  ex.style.display = ex.style.display==="none" ? "block" : "none";
  btn.textContent = ex.style.display==="none" ? "解析" : "收起"; }
function dropWrong(id){ removeWrong(id); renderWrongBook(); }
function clearAllWrong(){ if(confirm("确定清空全部错题记录？")){ clearWrongBook(); renderWrongBook(); } }
function showWrongBook(){ renderWrongBook(); show("wrongbook"); }
function goHome(){ renderHome(); show("home"); }

renderHome();
"""

html_doc = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<style>__CSS__</style>
</head>
<body>
<div class="wrap">

  <header class="top">
    <span class="badge">__BADGE__</span>
    <h1>__TITLE__</h1>
    <p class="sub">__SUB__</p>
  </header>

  <div id="homeView" class="view active">
    <div class="sec-title">按章节测试</div>
    <div class="grid" id="chGrid"></div>

    <div class="sec-title">模式</div>
    <div class="mode-row">
      <div class="mode-btn" onclick="startAll()">
        <div class="t">🎲 全章混合</div>
        <div class="d">全部章节题目随机抽取，检验整体掌握</div>
      </div>
      <div class="mode-btn" id="wbCard" onclick="showWrongBook()">
        <div class="t">📕 错题集</div>
        <div class="d" id="wbCount"></div>
      </div>
    </div>
    <p class="note">作答规则：一次一题，乱序出题，提交后即时判分并显示解析；答错的题自动进入错题集，重练答对后自动移出。</p>
  </div>

  <div id="quizView" class="view">
    <div class="quiz-head">
      <div class="meta" id="quizMeta"></div>
      <div><b id="scoreNow">答对 0 / 0</b> · <span id="counter">第 1 / 0 题</span></div>
    </div>
    <div class="progress"><i id="progressBar"></i></div>
    <div class="q-card">
      <span class="q-tag" id="qTag"></span>
      <div class="q-stem" id="qStem"></div>
      <div id="opts"></div>
      <div class="act">
        <button class="btn btn-primary" id="submitBtn" onclick="submit()">提交答案</button>
        <button class="btn btn-ghost" id="nextBtn" onclick="next()" style="display:none">下一题 →</button>
      </div>
      <div class="fb" id="fb"></div>
    </div>
  </div>

  <div id="resultView" class="view">
    <div class="res-card">
      <div class="ring">
        <svg width="150" height="150">
          <circle cx="75" cy="75" r="54" fill="none" stroke="#e3e8f0" stroke-width="12"/>
          <circle id="ringFg" cx="75" cy="75" r="54" fill="none" stroke="#2f4f8f" stroke-width="12"
                  stroke-linecap="round" stroke-dasharray="0 339"/>
        </svg>
        <div class="val" id="ringVal"></div>
      </div>
      <div class="res-score" id="resScore"></div>
      <div><span class="advice" id="resAdvice"></span></div>
      <div class="act">
        <button class="btn btn-primary" onclick="again()">再来一轮</button>
        <button class="btn btn-ghost" onclick="startWrong()">错题重练</button>
        <button class="btn btn-ghost" onclick="goHome()">返回首页</button>
      </div>
    </div>
    <div class="wrong-list" id="wrongList" style="display:none">
      <h3>本轮错题回顾</h3>
      <div id="wrongItems"></div>
    </div>
  </div>

  <div id="wrongbookView" class="view">
    <div class="quiz-head">
      <div class="meta"><b>📕 错题集</b> · <span id="wbSummary"></span></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn btn-ghost" onclick="startWrong()">全部重练</button>
        <button class="btn btn-ghost" onclick="goHome()">返回</button>
      </div>
    </div>
    <div id="wbEmpty" class="note" style="display:none">🎉 错题集是空的！答错的题会自动收录到这里，重练答对后自动移出。</div>
    <div id="wbItems"></div>
    <div class="act" style="max-width:320px;margin:0 auto">
      <button class="btn btn-ghost" onclick="clearAllWrong()">🗑 清空全部错题</button>
    </div>
  </div>

  <footer>__FOOTER__</footer>
</div>
<script>
__JS__
</script>
</body>
</html>
"""

final = (html_doc
         .replace("__CSS__", CSS)
         .replace("__TITLE__", TITLE)
         .replace("__BADGE__", BADGE)
         .replace("__SUB__", SUB.replace("__TOTAL__", str(total)))
         .replace("__FOOTER__", FOOTER)
         .replace("__JS__", JS)
         .replace("__LS_KEY__", ls_key)
         .replace("__BANK__", bank_json))
assert "__BANK__" not in final and "__JS__" not in final and "__LS_KEY__" not in final, "占位符残留"
OUT.write_text(final, encoding="utf-8")
print(f"✅ Written {OUT} ({OUT.stat().st_size} bytes)")
