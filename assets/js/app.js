(() => {
  "use strict";
  const data = window.RADAR_DATA || {sources: [], articles: [], profiles: {}, status: {}, metrics: []};
  const app = document.getElementById("app");
  const page = document.body.dataset.page;
  const labels = {article:"文章",report:"报告",paper:"论文",post:"X 帖子",thread:"X 线程",interview:"访谈",benchmark:"基准",experiment:"实验",commentary:"评论",other:"其他",website:"网站",x:"X"};
  const topicTags = {"model-evaluation":"model-evaluation","long-horizon":"long-horizon","post-training":"post-training",reasoning:"reasoning","ai-safety":"ai-safety",cost:"cost"};
  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  };
  const append = (p, ...children) => { children.filter(Boolean).forEach(c => p.append(c)); return p; };
  const link = (text, href, cls) => {
    const n = el("a", cls, text);
    n.href = href;
    return n;
  };
  const btn = (text, fn, cls="button") => {
    const n = el("button", cls, text);
    n.type = "button";
    n.addEventListener("click", fn);
    return n;
  };
  const format = s => s ? s.replace("T"," ").replace(/:00Z$/, " UTC").replace(/Z$/, " UTC") : "未提供";
  const available = data.articles.length ? data.articles : (data.samples || []);
  const isDemo = !data.articles.length && available.length > 0;
  function sectionTitle(kicker, title, desc) {
    return append(el("div","section-heading"),el("span","eyebrow",kicker),el("h1","",title),el("p","muted",desc));
  }
  function radarArt() {
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns,"svg");
    svg.setAttribute("viewBox","0 0 280 190");
    svg.setAttribute("aria-hidden","true");
    const shape = (tag, attrs) => {
      const n = document.createElementNS(ns,tag);
      Object.entries(attrs).forEach(([k,v]) => n.setAttribute(k,v));
      svg.append(n);
    };
    [25,45,66,84].forEach(r => shape("circle",{cx:160,cy:95,r,fill:"none",stroke:"#74bcb7","stroke-opacity":".32"}));
    shape("path",{d:"M65 95H255 M160 7V183 M100 35L220 155 M100 155L220 35",stroke:"#74bcb7","stroke-opacity":".28",fill:"none"});
    shape("path",{d:"M160 95L160 11 A84 84 0 0 1 232 52Z",fill:"#4baaa1","fill-opacity":".18"});
    [[183,45],[119,79],[207,114],[147,135],[160,95]].forEach(([cx,cy]) => shape("circle",{cx,cy,r:3.5,fill:"#b8f1db"}));
    return append(el("div","radar-art"),svg);
  }
  function hero() {
    const h = el("section","hero");
    const copy = append(el("div","hero-copy"),el("span","eyebrow light","RESEARCH MONITOR / V0.1"),
      el("h1","","全球 AI 前沿研究雷达"),el("p","","追踪研究者与机构的公开资料，保留来源、证据与研究边界。"));
    append(h,copy,radarArt());
    app.append(h);
    const ok = Object.values(data.status.sources || {}).map(x => x.last_success_at).filter(Boolean).sort().pop();
    const stat = el("div","stats");
    [["核心信源",data.sources.length],["已归档",data.articles.length],["最近成功采集",ok ? format(ok) : "尚未采集"]].forEach(([k,v]) =>
      stat.append(append(el("div","stat"),el("span","stat-label",k),el("strong","",v))));
    app.append(stat);
    if (isDemo) app.append(el("p","notice","当前展示虚构样例。首次成功采集后将显示真实归档。"));
  }
  function select(label, options, onChange) {
    const box = el("label","field");
    box.append(el("span","",label));
    const s = el("select");
    options.forEach(([v,t]) => { const o=el("option","",t); o.value=v; s.append(o); });
    s.addEventListener("change",() => onChange(s.value));
    box.append(s);
    return box;
  }
  const noteKey = "ai-research-radar-notes-v1";
  const noteFields = [["judgment","我的判断"],["support","支持证据"],["opposition","反对证据"],["questions","疑问"],["next","下一步验证"]];
  function readNotes() {
    try { return JSON.parse(localStorage.getItem(noteKey) || "{}") || {}; } catch (_) { return {}; }
  }
  function notePanel(a) {
    const details = el("details","note-panel");
    details.append(el("summary","","本地思考笔记"));
    details.append(el("p","muted","笔记只保存在当前浏览器，不会同步或进入公开仓库。清除浏览器数据可能导致丢失，请定期导出。"));
    const fields = {};
    const old = readNotes()[a.id] || {};
    noteFields.forEach(([key,label]) => {
      const input = el("textarea");
      input.rows=2; input.value=old[key] || "";
      fields[key]=input;
      details.append(append(el("label","field"),el("span","",label),input));
    });
    const msg=el("span","muted");
    details.append(btn("保存笔记",() => {
      try {
        const notes=readNotes(), entry={};
        Object.entries(fields).forEach(([k,v]) => entry[k]=v.value);
        notes[a.id]=entry;
        localStorage.setItem(noteKey,JSON.stringify(notes));
        msg.textContent="已保存在本地";
      } catch (_) { msg.textContent="无法保存，请检查浏览器存储。"; }
    }),msg);
    return details;
  }
  function noteTools() {
    const wrap=el("div","note-tools");
    const input=el("input"); input.type="file"; input.accept="application/json,.json"; input.hidden=true;
    const msg=el("span","muted");
    wrap.append(btn("导出笔记",() => {
      const u=URL.createObjectURL(new Blob([JSON.stringify(readNotes(),null,2)],{type:"application/json"}));
      const a=link("下载",u); a.download="radar-notes.json"; a.click(); setTimeout(()=>URL.revokeObjectURL(u),1000);
    },"button secondary"),btn("导入笔记",()=>input.click(),"button secondary"),input,msg);
    input.addEventListener("change",async () => {
      try {
        const obj=JSON.parse(await input.files[0].text());
        if (!obj || Array.isArray(obj) || typeof obj !== "object") throw Error();
        const notes=readNotes();
        Object.entries(obj).forEach(([id,entry]) => {
          if (/^[a-zA-Z0-9_-]{1,80}$/.test(id) && entry && typeof entry==="object") {
            const clean={};
            noteFields.forEach(([k]) => { if(typeof entry[k]==="string") clean[k]=entry[k]; });
            notes[id]=clean;
          }
        });
        localStorage.setItem(noteKey,JSON.stringify(notes));
        msg.textContent="已合并导入，重新展开笔记可查看。";
        document.querySelectorAll(".note-panel").forEach(n=>n.remove());
      } catch (_) { msg.textContent="导入失败，请选择有效的笔记 JSON。"; }
      input.value="";
    });
    return wrap;
  }
  function analysisPanel(a) {
    const x=a.ai_analysis;
    const d=el("details","analysis");
    d.append(el("summary","",x ? "查看 AI 分析与证据" : "分析状态"));
    if (!x) { d.append(el("p","muted","尚无 AI 分析。请查阅原文。")); return d; }
    d.append(el("p","muted","AI 辅助分析 · "+x.model+" · "+format(x.analyzed_at)+" · 需人工复核"));
    (x.key_findings || []).forEach(f => d.append(append(el("div","finding"),el("strong","",f.claim_type+" · "+f.finding),
      el("p","",f.evidence_in_source),f.source_anchor ? el("p","muted",f.source_anchor) : null)));
    [["方法","methodology"],["实验条件","experimental_conditions"],["局限","limitations"],
      ["尚不清楚","unverified_or_unclear"],["待查反例","counter_evidence_to_seek"],
      ["历史联系","historical_connections"],["开放问题","open_questions"]].forEach(([label,key]) => {
        if ((x[key] || []).length) d.append(append(el("div","finding"),el("strong","",label),el("p","",x[key].join("；"))));
      });
    return d;
  }
  function card(a) {
    const c=el("article","article-card");
    const top=el("div","card-meta");
    append(top,el("span","pill",labels[a.content_type] || a.content_type),el("span","source-name",a.source_name),
      a.sample ? el("span","pill sample","虚构样例") : null);
    const title=el("h3");
    const original=link(a.title,a.url,"article-link"); original.target="_blank"; original.rel="noopener noreferrer"; title.append(original);
    append(c,top,title,el("p","excerpt",a.ai_analysis?.executive_summary || a.text_excerpt || "暂无摘要"));
    const times=el("div","times");
    append(times,el("span","","原文发布 "+format(a.published_at)),el("span","","系统采集 "+format(a.captured_at)),
      el("span","","作者 "+(a.author || a.source_name)));
    c.append(times);
    const tags=el("div","tags");
    (a.research_domains || []).forEach(t=>tags.append(el("span","tag",t)));
    if (a.importance || a.ai_analysis?.importance) tags.append(el("span","tag","重要性 "+(a.ai_analysis?.importance || a.importance)+"/5"));
    c.append(tags,analysisPanel(a),notePanel(a));
    return c;
  }
  function renderCards(container, list) {
    container.replaceChildren();
    if (!list.length) { container.append(el("p","empty","没有符合条件的内容。")); return; }
    list.forEach(a=>container.append(card(a)));
  }
  function home() {
    hero();
    const area=el("section","content-section");
    area.append(append(el("div","section-row"),append(el("div"),el("span","eyebrow","LATEST INTELLIGENCE"),el("h2","","最新情报")),noteTools()));
    const state={source:"",domain:"",platform:"",type:"",importance:"",range:"",query:""};
    const list=el("div","article-list");
    const count=el("p","muted");
    function refresh() {
      const days=Number(state.range);
      const result=available.filter(a=>{
        const d=a.ai_analysis?.research_domains || a.research_domains || [];
        const imp=a.ai_analysis?.importance || a.importance;
        return (!state.source || a.source_id===state.source) && (!state.domain || d.includes(state.domain)) &&
          (!state.platform || a.platform===state.platform) && (!state.type || a.content_type===state.type) &&
          (!state.importance || String(imp)===state.importance) &&
          (!days || (a.published_at && Date.parse(a.published_at)>=Date.now()-days*86400000)) &&
          (!state.query || [a.title,a.author,a.text_excerpt,a.ai_analysis?.executive_summary].join(" ").toLowerCase().includes(state.query));
      });
      count.textContent="显示 "+result.length+" 条记录";
      renderCards(list,result);
    }
    const filters=el("div","filters");
    const search=el("input"); search.type="search"; search.placeholder="搜索标题、作者或摘要";
    search.addEventListener("input",()=>{state.query=search.value.trim().toLowerCase(); refresh();});
    filters.append(append(el("label","field search"),el("span","","关键词"),search));
    const add=(key,title,opts)=>filters.append(select(title,[["","全部"],...opts],v=>{state[key]=v;refresh();}));
    add("source","信源",data.sources.map(s=>[s.id,s.name]));
    const domains=[...new Set([...data.sources.flatMap(s=>s.research_domains || []),...available.flatMap(a=>a.research_domains || [])])].sort();
    add("domain","研究方向",domains.map(x=>[x,x]));
    add("platform","平台",[["website","网站"],["x","X"]]);
    add("type","内容类型",[...new Set(available.map(a=>a.content_type))].map(x=>[x,labels[x]||x]));
    add("importance","重要性",[1,2,3,4,5].map(x=>[String(x),String(x)]));
    add("range","时间范围",[["7","近 7 天"],["30","近 30 天"],["90","近 90 天"]]);
    area.append(filters,count,list);
    app.append(area);
    refresh();
    const status=el("details","status-panel");
    status.append(el("summary","","各信源采集状态"));
    data.sources.forEach(s=>{
      const st=(data.status.sources || {})[s.id];
      const stateText=st ? ({ok:"成功",unchanged:"无变化",error:"失败"}[st.state] || st.state) : (s.feed_url ? "尚未采集" : "Feed 待核实");
      status.append(el("p","",s.name+" · "+stateText+(st?.last_success_at ? " · "+format(st.last_success_at) : "")));
    });
    area.append(status);
  }
  function markdown(text) {
    const out=el("div","markdown");
    let ul=null;
    (text || "").split(/\r?\n/).forEach(line=>{
      if (line.startsWith("# ")) {ul=null; return;}
      if (/^#{2,4} /.test(line)) {ul=null;out.append(el("h3","",line.replace(/^#+\s*/,""))); }
      else if (/^- /.test(line)) { if (!ul) {ul=el("ul");out.append(ul);} ul.append(el("li","",line.slice(2))); }
      else if (line.trim()) {ul=null;out.append(el("p","",line));}
    });
    return out;
  }
  function profiles(kind,title,kicker) {
    app.append(sectionTitle(kicker,title,"查看研究方向、方法特征与关联的公开资料。"));
    const profiles=data.profiles[kind] || {};
    const entries=Object.entries(profiles);
    const nameOf=id=>data.sources.find(s=>s.id===id)?.name || (profiles[id] || "").split("\n")[0].replace(/^# /,"") || id;
    const selected=new URLSearchParams(location.search).get("id");
    const grid=el("div","profile-grid");
    entries.forEach(([id])=>{
      const a=link(nameOf(id),"?id="+encodeURIComponent(id),"profile-tile"+(selected===id?" selected":""));
      grid.append(a);
    });
    app.append(grid);
    const id=selected && profiles[selected] ? selected : entries[0]?.[0];
    if (!id) {app.append(el("p","empty","暂无档案。"));return;}
    const panel=el("section","profile-panel");
    panel.append(el("h2","",nameOf(id)),markdown(profiles[id]));
    const source=data.sources.find(s=>s.id===id);
    if (source) {const a=link("访问信源网站",source.website_url,"button secondary");a.target="_blank";a.rel="noopener noreferrer";panel.append(a);}
    let list=data.articles.filter(a=>kind==="topics" ? (a.research_domains || []).includes(topicTags[id]) : a.source_id===id);
    const timeline=el("div","article-list");
    panel.append(el("h2","","关联内容"));
    const domain=select("主题筛选",[["","全部"],...[...new Set(list.flatMap(a=>a.research_domains || []))].map(t=>[t,t])],v=>
      renderCards(timeline,list.filter(a=>!v || (a.research_domains || []).includes(v))));
    panel.append(domain,timeline);
    renderCards(timeline,list);
    app.append(panel);
  }
  function trends() {
    app.append(sectionTitle("CAPABILITY OBSERVATION","能力观察","按指标和实验条件分别展示记录。不同指标不合并为综合分数。"));
    const metrics=data.metrics || [];
    if (!metrics.length) {app.append(el("p","empty","尚无指标记录。可在 data/metrics/metrics.json 中维护指标、版本、条件和原始来源。"));return;}
    const groups=new Map();
    metrics.forEach(m=>{
      const key=JSON.stringify([m.metric,m.unit,m.benchmark_version,m.conditions,m.source_type]);
      if (!groups.has(key)) groups.set(key,[]);
      groups.get(key).push(m);
    });
    groups.forEach(list=>{
      list.sort((a,b)=>String(a.evaluated_at).localeCompare(String(b.evaluated_at)));
      const box=el("section","profile-panel"), first=list[0];
      box.append(el("h2","",first.metric+" · "+first.unit),el("p","muted",first.benchmark_version+" · "+first.conditions+" · "+first.source_type));
      const values=list.map(m=>Number(m.value)).filter(Number.isFinite);
      if (values.length===list.length && values.length>1) {
        const ns="http://www.w3.org/2000/svg", svg=document.createElementNS(ns,"svg"), line=document.createElementNS(ns,"polyline");
        svg.setAttribute("viewBox","0 0 400 120");svg.setAttribute("class","trend-chart");
        const low=Math.min(...values),high=Math.max(...values);
        line.setAttribute("points",values.map((v,i)=>(12+i*376/(values.length-1))+","+(108-(v-low)*96/(high-low||1))).join(" "));
        line.setAttribute("fill","none");line.setAttribute("stroke","#127b73");line.setAttribute("stroke-width","3");svg.append(line);box.append(svg);
      }
      list.forEach(m=>{const row=el("p","",m.evaluated_at+" · "+m.model+" · "+m.value+" "+m.unit+" · "+(m.notes || "")+" ");
        if (/^https?:\/\//i.test(m.source_url || "")) row.append(link("原始来源",m.source_url));box.append(row);});
      app.append(box);
    });
  }
  if (page==="radar") home();
  else if (page==="people") profiles("people","人物档案","RESEARCHERS");
  else if (page==="institutions") profiles("institutions","机构档案","INSTITUTIONS");
  else if (page==="topics") profiles("topics","专题研究","RESEARCH TOPICS");
  else if (page==="trends") trends();
})();

