# -*- coding: utf-8 -*-
"""从 06-mvp/index.html + demo_result.json 生成 GitHub Pages 静态演示版（docs/index.html、docs/demo.html）。

用法（在项目根目录运行）：python -I docs/build_demo.py

在线分析（迷你管线，浏览器内直连 DeepSeek，自带 Key 存 localStorage）：
- 步骤 1「开始解析」：上传 PDF（≤20 篇，每篇 ≤10MB）→ pdf.js 浏览器内解析 →
  LLM 生成候选缺口 → 注入 6 步向导（步骤 2 确认文献 → 步骤 3 缺口）
- 步骤 3→4：LLM 生成选题；步骤 4→5：LLM 生成研究设计；步骤 6 工作台与导出照常
- 顶部横幅「在线分析」：内置 5 篇示例 = loadDemo；上传 PDF = 同上入口
- 主脚本补丁：暴露 openModal/toast/openSettings/loadDemo；startParse 走在线分析；
  generateTopics/generateDesigns/quickPath 在在线模式走 LLM；导出报告注释区分在线/内置
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = io.open(os.path.join(ROOT, "06-mvp", "index.html"), encoding="utf-8").read()
demo_js = json.dumps(
    json.load(io.open(os.path.join(ROOT, "06-mvp", "demo_result.json"), encoding="utf-8")),
    ensure_ascii=False,
).replace("</", "<" + chr(92) + "/")

banner = ('<div style="background:#eef5ff;border-bottom:1px solid #cfe0f5;color:#1f5fa8;'
          'padding:8px 16px;font-size:13px;text-align:center">'
          '静态演示版（GitHub Pages）——真实界面 + 内置 5 篇示例数据；步骤 1 上传 PDF 后点「开始解析」'
          '即可在线分析（真实模型，≤20 篇）。'
          '<button onclick="window.openOnlineAnalysis()" style="margin:0 0 0 10px;padding:3px 12px;'
          'border:1px solid #1f5fa8;border-radius:8px;background:#fff;color:#1f5fa8;cursor:pointer;font-size:12px">'
          '在线分析（真实模型）</button>'
          '<a href="prototype.html" style="color:#2f7d6d;margin-left:10px">旧版原型</a>'
          '<a href="positioning.html" style="color:#2f7d6d;margin-left:10px">产品定位图</a>'
          ' ｜ 完整 6 步管线请本地运行</div>\n')
app = app.replace("<body>", "<body>\n" + banner, 1)

override = '''<script>
var __STATIC_DEMO__ = ''' + demo_js + ''';
</script>
<script>
/* 静态演示版：接管本应用 /api/* 接口；真实模型调用走 DeepSeek 直连 */
(function(){
  var DEMO = window.__STATIC_DEMO__;
  var realFetch = window.fetch.bind(window);
  function ok(obj){ return new Response(JSON.stringify(obj),{status:200,headers:{'Content-Type':'application/json'}}); }
  function fail(msg){ return new Response(JSON.stringify({ok:false,error:{code:'static_demo',message:msg,recovery:'在线分析：步骤 1 选好 PDF 后直接点「开始解析」，或点顶部横幅「在线分析」。完整 6 步管线请克隆仓库本地运行（见 README）。'}}),{status:503,headers:{'Content-Type':'application/json'}}); }
  var PRICES={input_per_m:2.0,output_per_m:8.0};
  var LS_KEY='gm_demo_key';
  function lsGet(){ try{ return localStorage.getItem(LS_KEY)||''; }catch(e){ return ''; } }
  function mask(k){ k=k||''; return k.length>7 ? k.slice(0,3)+'****'+k.slice(-4) : (k?'****':''); }
  var PJ_KEY='gm_demo_projects'; var PJ_ACTIVE='gm_demo_active';
  function lsProjects(){ try{ return JSON.parse(localStorage.getItem(PJ_KEY)||'[]'); }catch(e){ return []; } }
  function saveProjects(list){ try{ localStorage.setItem(PJ_KEY, JSON.stringify(list)); }catch(e){} }
  function lsActive(){ try{ return localStorage.getItem(PJ_ACTIVE)||null; }catch(e){ return null; } }
  function setActive(pid){ try{ if(pid) localStorage.setItem(PJ_ACTIVE, pid); else localStorage.removeItem(PJ_ACTIVE); }catch(e){} }
  /* 在线 run 存档：写入活动项目记录（浏览器 localStorage），返回项目 meta（含自建） */
  window.__saveProjectRun = function(meta, run){
    if(!run) return null;
    var list=lsProjects();
    var rec=null;
    if(meta){
      for(var i=0;i<list.length;i++){ if(list[i].id===meta.id) rec=list[i]; }
    }
    if(!rec){
      var pid='prj_'+Date.now().toString(36)+Math.random().toString(36).slice(2,8);
      rec={id:pid, name:(meta&&meta.name)||('未命名项目 '+mdStamp()), created_at:new Date().toISOString(),
        updated_at:'', stage:null, stage_status:null, mode:null, demo:false, zero_gap:false,
        doc_count:0, gap_count:0, topic_count:0, design_count:0, cost_cny:0, run:null};
      list.unshift(rec);
    }
    var copy=JSON.parse(JSON.stringify(run));
    copy.demo=true;
    if(copy.run){ copy.run.mode='online'; copy.run.stage='done'; copy.run.stage_status='done'; copy.run.updated_at=new Date().toISOString(); }
    rec.run=copy;
    rec.demo=!!copy.demo;
    rec.zero_gap=!!copy.zero_gap;
    rec.doc_count=((copy.documents)||[]).length;
    rec.gap_count=((copy.gaps)||[]).length;
    rec.topic_count=((copy.topics)||[]).length;
    rec.design_count=((copy.designs)||[]).length;
    rec.stage='done'; rec.stage_status='done'; rec.mode='online';
    rec.updated_at=new Date().toISOString();
    copy.project={id:rec.id, name:rec.name, created_at:rec.created_at, updated_at:rec.updated_at,
      stage:rec.stage, stage_status:rec.stage_status, mode:rec.mode, demo:rec.demo, zero_gap:rec.zero_gap,
      doc_count:rec.doc_count, gap_count:rec.gap_count, topic_count:rec.topic_count, design_count:rec.design_count, cost_cny:rec.cost_cny};
    saveProjects(list);
    setActive(rec.id);
    var metaOut={id:rec.id, name:rec.name, created_at:rec.created_at, updated_at:rec.updated_at,
      stage:rec.stage, stage_status:rec.stage_status, mode:rec.mode, demo:rec.demo, zero_gap:rec.zero_gap,
      doc_count:rec.doc_count, gap_count:rec.gap_count, topic_count:rec.topic_count, design_count:rec.design_count, cost_cny:rec.cost_cny};
    return metaOut;
  };
  window.fetch = function(url, opts){
    var p = String(url||'').split('?')[0];
    if(p.slice(0,5) !== '/api/') return realFetch(url, opts);
    if(p === '/api/demo_result') return Promise.resolve(ok({ok:true, result: DEMO}));
    if(p === '/api/status'){
      var pl=lsProjects(); var aid=lsActive();
      var ap=null;
      for(var i=0;i<pl.length;i++){ if(pl[i].id===aid) ap=pl[i]; }
      var lr=null;
      if(ap && ap.run && ap.run.run){ lr={exists:true, created_at:ap.updated_at, stage:ap.stage, stage_status:ap.stage_status, doc_count:ap.doc_count, mode:ap.mode, demo:!!ap.run.demo, zero_gap:!!ap.run.zero_gap, gaps:(ap.run.gaps||[]).length, topics:(ap.run.topics||[]).length, designs:(ap.run.designs||[]).length}; }
      return Promise.resolve(ok({ok:true, has_key:!!lsGet(), key_status:lsGet()?'local':'none', key_mask:mask(lsGet()), budget:10, privacy_accepted:true, prices:PRICES, model:'deepseek-chat', demo_available:true, active:false, progress:null, last_run:lr, active_project:ap?{id:ap.id,name:ap.name}:null, app_version:'0.5.0'}));
    }
    if(p === '/api/projects'){
      if(opts && (opts.method||'GET') === 'POST'){
        var nb={}; try{ nb=JSON.parse(opts.body||'{}'); }catch(e){}
        var pid='prj_'+Date.now().toString(36)+Math.random().toString(36).slice(2,8);
        var meta={id:pid, name:(nb.name||('未命名项目 '+mdStamp())), created_at:new Date().toISOString(),
          updated_at:new Date().toISOString(), stage:null, stage_status:null, mode:null, demo:false,
          zero_gap:false, doc_count:0, gap_count:0, topic_count:0, design_count:0, cost_cny:0};
        var lst=lsProjects(); lst.unshift(meta); saveProjects(lst); setActive(pid);
        return Promise.resolve(ok({ok:true, project:meta}));
      }
      return Promise.resolve(ok({ok:true, projects:lsProjects(), active_id:lsActive()}));
    }
    if(p === '/api/projects/open'){
      var ob={}; try{ ob=JSON.parse((opts&&opts.body)||'{}'); }catch(e){}
      var lst2=lsProjects(); var rec=null;
      for(var j=0;j<lst2.length;j++){ if(lst2[j].id===ob.project_id) rec=lst2[j]; }
      if(!rec) return Promise.resolve(new Response(JSON.stringify({ok:false,error:{code:'E20',message:'项目不存在。',recovery:'请刷新项目列表后重试。'}}),{status:404,headers:{'Content-Type':'application/json'}}));
      setActive(rec.id);
      return Promise.resolve(ok({ok:true, result: rec.run ? rec.run : {project:rec}}));
    }
    if(p.indexOf('/api/projects/')===0 && (opts&&opts.method)==='DELETE'){
      var delPid=p.slice('/api/projects/'.length);
      var lst3=lsProjects(); var was=lsActive()===delPid;
      var kept=lst3.filter(function(x){ return x.id!==delPid; });
      saveProjects(kept);
      if(was) setActive(null);
      return Promise.resolve(ok({ok:true, deleted:true, was_active:was, active_id:lsActive()}));
    }
    if(p === '/api/result'){
      var lst4=lsProjects(); var aid2=lsActive(); var rec2=null;
      for(var k=0;k<lst4.length;k++){ if(lst4[k].id===aid2) rec2=lst4[k]; }
      if(!rec2 || !rec2.run) return Promise.resolve(new Response(JSON.stringify({ok:false,error:{code:'E20',message:'当前项目还没有分析结果。',recovery:'请先完成分析。'}}),{status:404,headers:{'Content-Type':'application/json'}}));
      return Promise.resolve(ok({ok:true, result:rec2.run}));
    }
    if(p === '/api/errors') return Promise.resolve(ok({ok:true, errors:[]}));
    if(p === '/api/settings'){
      if(!opts || (opts.method||'GET') === 'GET'){
        return Promise.resolve(ok({ok:true, has_key:!!lsGet(), key_status:lsGet()?'local':'none', key_mask:mask(lsGet()), budget:10, privacy_accepted:true, prices:PRICES}));
      }
      try{
        var body = JSON.parse(opts.body||'{}');
        if(body.clear_key === true){ try{ localStorage.removeItem(LS_KEY); }catch(e){} }
        if(typeof body.key === 'string' && body.key.trim()){ try{ localStorage.setItem(LS_KEY, body.key.trim()); }catch(e){} }
        return Promise.resolve(ok({ok:true, has_key:!!lsGet(), key_status:lsGet()?'local':'none', key_mask:mask(lsGet()), budget:10, privacy_accepted:true, prices:PRICES}));
      }catch(e){ return Promise.resolve(fail('设置保存失败。')); }
    }
    if(p === '/api/doc_page') return Promise.resolve(ok({ok:true, text:'（静态演示版不含原文页面，请本地运行查看。）', page:1, pages:1}));
    if(p === '/api/upload') return Promise.resolve(fail('静态演示版不支持本地上传流程；在线分析请在步骤 1 选好文件后直接点「开始解析」，或在顶部横幅按钮里上传 PDF。'));
    if(p === '/api/run_update'){
      try{
        var ub=JSON.parse((opts&&opts.body)||'{}');
        var ul=lsProjects(); var aid3=lsActive(); var urec=null;
        for(var x=0;x<ul.length;x++){ if(ul[x].id===aid3) urec=ul[x]; }
        if(urec && urec.run){
          var ups=(ub.updates)||[];
          for(var y=0;y<ups.length;y++){
            var its=(urec.run.result_items)||[]; var hit=false;
            for(var z=0;z<its.length;z++){ if(its[z].item_id===ups[y].item_id){ its[z].status=ups[y].status; hit=true; } }
            if(!hit) its.push({id:'ri_'+(its.length+1), item_type:'gap', item_id:ups[y].item_id, status:ups[y].status});
            urec.run.result_items=its;
          }
          if(ub.selections) urec.run.selections=ub.selections;
          if(urec.run.project) urec.run.project.updated_at=new Date().toISOString();
          urec.updated_at=new Date().toISOString();
          saveProjects(ul);
        }
      }catch(e){}
      return Promise.resolve(ok({ok:true}));
    }
    if(p === '/api/export_markdown'){
      try{
        var eb = JSON.parse((opts&&opts.body)||'{}');
        var md = buildMd(eb.result||{}, eb.scope||'all', eb.selected_id||'');
        var fname = '缺口报告_'+mdStamp()+'_在线.md';
        return Promise.resolve(new Response(new Blob([md],{type:'text/markdown;charset=utf-8'}),{
          status:200,
          headers:{'Content-Type':'text/markdown;charset=utf-8',
                   'Content-Disposition':"attachment; filename*=UTF-8''"+encodeURIComponent(fname)}
        }));
      }catch(e){ return Promise.resolve(fail('导出失败：'+(e.message||e))); }
    }
    return Promise.resolve(fail('静态演示版：该功能需本地运行。'));
  };
  function mdStamp(){ var d=new Date(); function p(x){ return (x<10?'0':'')+x; } return ''+d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())+'_'+p(d.getHours())+p(d.getMinutes()); }
  function statusOf(run, id){ var its=(run.result_items)||[]; for(var i=0;i<its.length;i++){ if(its[i].item_id===id) return its[i].status||'keep'; } return 'keep'; }
  function mdDocTitle(run, id){
    var ds=(run.documents)||[];
    for(var i=0;i<ds.length;i++){ if(ds[i].id===id) return ds[i].file_name||ds[i].title||id; }
    return id||'未知文献';
  }
  var MD_TYPE={mechanism:'机制空白',method:'方法空白',context:'情境空白',conflict:'结论冲突',theory:'理论空白',practice:'实践空白'};
  function selectByScope(run, scope, selectedId){
    function kept(id){ return statusOf(run,id)!=='exclude'; }
    var gs=(run.gaps||[]).filter(function(g){return kept(g.id);});
    var ts=(run.topics||[]).filter(function(t){return kept(t.id)&&gs.some(function(g){return g.id===t.gap_id;});});
    var ds=(run.designs||[]).filter(function(d){return kept(d.id)&&ts.some(function(t){return t.id===d.topic_id;});});
    if(scope==='keep'||scope==='verified'){
      var st=scope;
      gs=gs.filter(function(x){return statusOf(run,x.id)===st;});
      ts=ts.filter(function(x){return statusOf(run,x.id)===st&&gs.some(function(g){return g.id===x.gap_id;});});
      ds=ds.filter(function(x){return statusOf(run,x.id)===st&&ts.some(function(t){return t.id===x.topic_id;});});
    } else if(scope==='single'){
      var id=selectedId; var g=null,t=null,d=null;
      (run.gaps||[]).forEach(function(x){ if(x.id===id) g=x; });
      (run.topics||[]).forEach(function(x){ if(x.id===id) t=x; });
      (run.designs||[]).forEach(function(x){ if(x.id===id) d=x; });
      if(g){ gs=[g]; ts=(run.topics||[]).filter(function(x){return x.gap_id===g.id;}); ds=(run.designs||[]).filter(function(x){return ts.some(function(y){return y.id===x.topic_id;});}); }
      else if(t){ gs=(run.gaps||[]).filter(function(x){return x.id===t.gap_id;}); ts=[t]; ds=(run.designs||[]).filter(function(x){return x.topic_id===t.id;}); }
      else if(d){ var t2=null; (run.topics||[]).forEach(function(x){ if(x.id===d.topic_id) t2=x; }); gs=t2?(run.gaps||[]).filter(function(x){return x.id===t2.gap_id;}):[]; ts=t2?[t2]:[]; ds=[d]; }
      else { gs=[]; ts=[]; ds=[]; }
    }
    return {gaps:gs,topics:ts,designs:ds};
  }
  function buildMd(run, scope, selectedId){
    var L=[]; var P=function(s){ L.push(s); };
    var sel=selectByScope(run, scope, selectedId);
    var nDocs=((run.documents)||[]).length;
    P('# 研究缺口分析报告（在线简化版）');
    P('');
    P('> 生成时间：'+new Date().toLocaleString()+' ｜ 模型：deepseek-chat ｜ 文献：'+nDocs+' 篇');
    P('> 注：本报告由在线简化版生成（静态演示环境），不代表完整 6 步管线结果；完整分析请本地运行。');
    P('');
    if(run.zero_gap){ P('## 结论：未发现达到证据门槛的缺口（0 缺口是合法结果）'); P(''); }
    P('## 一、候选缺口（'+sel.gaps.length+'）');
    sel.gaps.forEach(function(g,gi){
      P('### '+(gi+1)+'. '+g.title+'（'+(MD_TYPE[g.type]||g.type)+' · 置信：'+(g.confidence||'—')+'）');
      P(g.argument||'');
      if(g.suggested_direction) P('- 建议方向：'+g.suggested_direction);
      var evs=((run.evidence)||[]).filter(function(e){ return e.claim_id===g.id; });
      if(evs.length){
        P('- 证据引用（未核验）：');
        evs.forEach(function(e){ P('  > “'+(e.quote||'')+'”——'+mdDocTitle(run,e.doc_id)+'（第 '+(e.page||1)+' 页）'); });
      }
      P('');
    });
    P('## 二、选题（'+sel.topics.length+'）');
    sel.topics.forEach(function(t,ti){
      P('### '+(ti+1)+'. '+t.direction+'｜'+t.title);
      var r=t.rationale||{};
      P('- 选题价值：'+(r.value||''));
      P('- 数据可得性：'+(r.data_availability||''));
      P('- 缺口对应：'+(r.gap_mapping||''));
      P('');
    });
    P('## 三、研究设计（'+sel.designs.length+'）');
    sel.designs.forEach(function(d,di){
      P('### '+(di+1)+'. '+d.research_question);
      P('- 方法：'+(d.method||''));
      P('- 数据来源：'+(d.data_sources||''));
      P('- 步骤：'+((d.steps||[]).map(function(s,i){ return (i+1)+'. '+s; }).join('；')));
      P('- 风险：'+(d.risks||''));
      P('');
    });
    P('## 四、声明');
    P('本报告全部内容由 AI 生成，须人工核验后方可作为研究依据；批内相对缺口，不代表全球研究空白。');
    return L.join('\\n');
  }
})();
</script>
<script>
/* 在线分析（迷你管线）：浏览器直连 DeepSeek；pdf.js 浏览器内解析；结果注入 6 步向导 */
(function(){
  var LS_KEY='gm_demo_key';
  var PDFJS_URLS=['https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.min.js',
                  'https://unpkg.com/pdfjs-dist@3.11.174/build/pdf.min.js',
                  'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js'];
  var PDFJS_WORKERS=['https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.worker.min.js',
                     'https://unpkg.com/pdfjs-dist@3.11.174/build/pdf.worker.min.js',
                     'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js'];
  function lsGet(){ try{ return localStorage.getItem(LS_KEY)||''; }catch(e){ return ''; } }
  function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function loadScript(src, timeoutMs){
    return new Promise(function(res,rej){
      var done=false; var s=document.createElement('script');
      var timer=setTimeout(function(){ if(done) return; done=true; s.remove(); rej(new Error('解析库加载超时（网络问题），请重试。')); }, timeoutMs||20000);
      s.src=src;
      s.onload=function(){ if(done) return; done=true; clearTimeout(timer); res(); };
      s.onerror=function(){ if(done) return; done=true; clearTimeout(timer); s.remove(); rej(new Error('解析库加载失败（网络问题），请重试。')); };
      document.head.appendChild(s);
    });
  }
  function pdfjsReady(){
    if(window.pdfjsLib) return Promise.resolve();
    var idx=0;
    function tryNext(){
      if(idx>=PDFJS_URLS.length) return Promise.reject(new Error('解析库加载失败（所有 CDN 均不可用），请重试。'));
      var i=idx++;
      return loadScript(PDFJS_URLS[i]).then(function(){
        window.pdfjsLib.GlobalWorkerOptions.workerSrc=PDFJS_WORKERS[i];
      }).catch(function(){ return tryNext(); });
    }
    return tryNext();
  }
  function needKey(){
    if(lsGet()) return true;
    if(typeof toast==='function') toast('请先在「设置」填写你的 DeepSeek API Key（只保存在本浏览器）','warn');
    if(typeof openSettings==='function') openSettings();
    return false;
  }
  function openBusy(text){
    /* text 允许包含进度 <span id="oaProg">；调用方均为受控字符串，
       文件名进度经 setProg 以 textContent 写入，不解析 HTML，无注入风险 */
    openModal('在线分析进行中',
      '<div class="busy-box"><div class="spinner"></div><p>'+text+'</p><p class="tiny muted">全程约 1–4 分钟（视文献数量与文本量），请勿关闭页面；若超 5 分钟无变化请刷新重试。</p></div>',
      '<button class="btn ghost" data-action="modal-close">后台运行</button>');
  }
  function renderOAFail(e){
    openModal('在线分析失败',
      '<div class="err-box"><b>'+esc(e.message||e)+'</b>'
      +'<p class="tiny muted" style="margin:6px 0 0">常见原因：Key 无效/过期（401）、余额不足（402）、网络不通、'
      +'PDF 为扫描版（提取不到文本）。可在「设置」更换 Key 后重试。</p></div>',
      '<button class="btn" data-action="modal-close">关闭</button>');
  }
  function llmCall(system, user, maxTokens){
    var ctrl=(typeof AbortController!=='undefined')?new AbortController():null;
    var timer=null;
    if(ctrl){ timer=setTimeout(function(){ ctrl.abort(); }, 150000); }
    var opts={method:'POST',
      headers:{'Content-Type':'application/json','Authorization':'Bearer '+lsGet()},
      body:JSON.stringify({model:'deepseek-chat',messages:[{role:'system',content:system},{role:'user',content:user}],temperature:0.3,max_tokens:maxTokens||2000})};
    if(ctrl) opts.signal=ctrl.signal;
    return fetch('https://api.deepseek.com/chat/completions', opts).then(function(r){
      return r.text().then(function(t){
        var d={}; try{ d=JSON.parse(t); }catch(e){}
        if(!r.ok){ var em=(d.error&&d.error.message)||('HTTP '+r.status); throw new Error('DeepSeek：'+em); }
        var c=d.choices&&d.choices[0]&&d.choices[0].message&&d.choices[0].message.content;
        var mm=(c||'').match(/\\{[\\s\\S]*\\}/);
        if(!mm) throw new Error('模型返回格式异常（未找到 JSON），请重试。');
        return JSON.parse(mm[0]);
      });
    }).catch(function(e){
      if(e && e.name==='AbortError') throw new Error('模型调用超时（150 秒），请重试或减少文献数量。');
      throw e;
    }).then(function(v){ if(timer) clearTimeout(timer); return v; }, function(e){ if(timer) clearTimeout(timer); throw e; });
  }
  function extractPdf(file){
    return pdfjsReady().then(function(){
      var inner=new Promise(function(res,rej){
        var fr=new FileReader();
        fr.onload=function(){
          window.pdfjsLib.getDocument({data:fr.result}).promise.then(function(pdf){
            var text=''; var pageNo=0;
            var maxPages=Math.min(pdf.numPages, 60);
            function next(){
              pageNo++;
              if(pageNo>maxPages){ res(text); return; }
              pdf.getPage(pageNo).then(function(page){
                return page.getTextContent();
              }).then(function(tc){
                var parts=[];
                for(var i=0;i<tc.items.length;i++){ if(tc.items[i].str) parts.push(tc.items[i].str); }
                text+=parts.join(' ')+'\\n';
                if(text.length>6000){ text=text.slice(0,6000)+'\\n…（文本过长已截断）'; res(text); return; }
                next();
              }).catch(rej);
            }
            next();
          }).catch(rej);
        };
        fr.onerror=function(){ rej(new Error('文件读取失败。')); };
        fr.readAsArrayBuffer(file);
      });
      var timer=new Promise(function(_,rej){ setTimeout(function(){ rej(new Error('PDF 解析超时（90 秒）')); }, 90000); });
      return Promise.race([inner, timer]);
    });
  }
  function validateFiles(files){
    if(!files.length) return '没有可分析的 PDF 文件。';
    if(files.length>20) return '在线分析一次最多 20 篇，请减少文件（完整管线请本地运行）。';
    for(var i=0;i<files.length;i++){
      if(files[i].size>10*1024*1024) return '《'+files[i].name+'》超过 10MB，请更换。';
    }
    return null;
  }
  function hint(){
    try{ return (window.__oaCtx&&window.__oaCtx.hint)||''; }catch(e){ return ''; }
  }
  function gapsDigest(){
    var gaps=[]; try{ gaps=(window.__oaCtx&&window.__oaCtx.gaps)||[]; }catch(e){}
    return JSON.stringify(gaps.map(function(g){
      return {id:g.id,type:g.type,title:g.title,argument:g.argument,suggested_direction:g.suggested_direction};
    }), null, 0);
  }
  function topicsDigest(){
    var topics=[]; try{ topics=(window.__oaCtx&&window.__oaCtx.topics)||[]; }catch(e){}
    return JSON.stringify(topics.map(function(t){
      return {id:t.id,gap_id:t.gap_id,direction:t.direction,title:t.title,value:t.rationale&&t.rationale.value};
    }), null, 0);
  }
  /* 阶段 2：缺口 → 选题 */
  window.__oaGenTopics = function(gapIds, gapsList){
    window.__oaCtx=window.__oaCtx||{}; window.__oaCtx.gaps=gapsList||[];
    var sys='你是论文选题助手。为每条候选缺口生成 1 条可操作的学术论文选题。只输出一个 JSON 对象，不要任何其他文字：'
      +'{"topics":[{"gap_id":"缺口ID","direction":"研究方向（一句）","title":"论文标题（一句，学术风格）",'
      +'"rationale":{"value":"选题价值（一句）","data_availability":"数据可得性（一句，基于文献推断）",'
      +'"gap_mapping":"如何对应缺口（一句）"}}]}。';
    var usr='候选缺口：'+JSON.stringify(gapsList.map(function(g){ return {id:g.id,type:g.type,title:g.title,argument:g.argument,suggested_direction:g.suggested_direction}; }))
      +'\\n领域提示：'+(hint()||'（无）')+'\\n请按格式输出 JSON。';
    return llmCall(sys, usr, 3000).then(function(parsed){
      var list=(parsed.topics||[]).map(function(t,i){
        return {id:'OT'+(i+1), gap_id:t.gap_id, direction:t.direction||'', title:t.title||'',
          rationale:{value:(t.rationale&&t.rationale.value)||'', data_availability:(t.rationale&&t.rationale.data_availability)||'', gap_mapping:(t.rationale&&t.rationale.gap_mapping)||''},
          evidence_ids:[], derived_from:t.gap_id||'', status:'keep', ai_declaration:null, created_at:new Date().toISOString()};
      });
      if(!list.length) throw new Error('模型未返回选题（topics 为空），请重试。');
      return list;
    });
  };
  /* 阶段 3：选题 → 研究设计（五要素） */
  window.__oaGenDesigns = function(topicIds, topicsList){
    window.__oaCtx=window.__oaCtx||{}; window.__oaCtx.topics=topicsList||[];
    var sys='你是研究设计助手。为每条选题生成一份研究设计（五要素）。只输出一个 JSON 对象，不要任何其他文字：'
      +'{"designs":[{"topic_id":"选题ID","research_question":"研究问题（一句）","method":"研究方法（一句）",'
      +'"data_sources":"数据来源（一句）","steps":["步骤1","步骤2","步骤3","步骤4"],"risks":"主要风险（一句）"}]}。';
    var usr='选题列表：'+JSON.stringify(topicsList.map(function(t){
        return {id:t.id,direction:t.direction,title:t.title,value:t.rationale&&t.rationale.value};
      }))+'\\n领域提示：'+(hint()||'（无）')+'\\n请按格式输出 JSON。';
    return llmCall(sys, usr, 3000).then(function(parsed){
      var list=(parsed.designs||[]).map(function(d,i){
        return {id:'OD'+(i+1), topic_id:d.topic_id, research_question:d.research_question||'', method:d.method||'',
          data_sources:d.data_sources||'', steps:(d.steps||[]).slice(0,6), risks:d.risks||'',
          evidence_ids:[], derived_from:d.topic_id||'', status:'keep', ai_declaration:null, created_at:new Date().toISOString()};
      });
      if(!list.length) throw new Error('模型未返回研究设计（designs 为空），请重试。');
      return list;
    });
  };
  function analyzeFiles(files, hintText){
    var bad=validateFiles(files);
    if(bad){ if(typeof toast==='function') toast(bad,'warn'); return; }
    openBusy('<span id="oaProg">正在准备解析库…</span>');
    function setProg(t){ var el=document.getElementById('oaProg'); if(el) el.textContent=t; }
    var results=[]; var chain=Promise.resolve();
    files.forEach(function(f, i){
      chain=chain.then(function(){
        setProg('正在解析 PDF（'+(i+1)+'/'+files.length+'）：'+f.name+' …');
        return extractPdf(f).then(function(t){ results.push({title:f.name, text:t, failed:false}); },
          function(e){ results.push({title:f.name, text:'', failed:true, err:e}); });
      });
    });
    chain.then(function(){
      var usable=results.filter(function(r){ return !r.failed && (r.text||'').replace(/\\s/g,'').length>=50; });
      if(!usable.length){ throw new Error('未能从 PDF 提取到文本：可能是扫描版、加密或解析超时，请换用带文本层的 PDF。'); }
      setProg('正在调用 DeepSeek 生成候选缺口…（约 30–120 秒）');
      var digest=results.map(function(r,i){
        if(r.failed) return (i+1)+'. '+r.title+'\\n（解析失败：'+((r.err&&r.err.message)||'未知错误')+'，已跳过）';
        var note=(r.text||'').replace(/\\s/g,'').length<50?'（未提取到文本）':'';
        return (i+1)+'. '+r.title+'\\n提取文本：'+(r.text||'')+note;
      }).join('\\n');
      if(digest.length>45000) digest=digest.slice(0,45000)+'\\n…（文本过长已截断）';
      var sys='你是研究缺口分析助手。基于给定的文献（标题+提取文本），找出 3–8 个值得研究的缺口。只输出一个 JSON 对象，不要任何其他文字：'
        +'{"gaps":[{"type":"mechanism|method|context|conflict|theory|practice","title":"缺口标题（一句中文）",'
        +'"argument":"为什么这是缺口（2–3 句，须引用文献编号如 [1][2]）","confidence":"高|中|低",'
        +'"evidence_ids":[文献编号数字],"suggested_direction":"建议的研究方向（一句）",'
        +'"quotes":[{"doc_idx":文献编号数字,"quote":"从该文献提取文本中原样摘录的支持句（≤60字）"}]}]}。'
        +'缺口类型含义：mechanism=机制/中介路径未检验；method=方法/数据局限；context=情境/人群/时间未覆盖；'
        +'conflict=文献间结论冲突；theory=理论框架空白；practice=实践/政策转化空白。';
      var usr='文献列表：\\n'+digest+'\\n\\n领域提示：'+(hintText||'（无）')+'\\n\\n请按格式输出 JSON。';
      return llmCall(sys, usr, 3000).then(function(parsed){
        if(!parsed.gaps||!parsed.gaps.length) throw new Error('模型未返回缺口（gaps 为空），请重试。');
        return {parsed:parsed, digest:digest, results:results};
      });
    }).then(function(out){
      var docs=out.results.map(function(r,i){
        return {id:'onD'+(i+1), file_name:r.title, title:r.title.replace(/\\.pdf$/i,''), authors:'（在线解析）',
          year:null, venue:'', doi:'', language:'zh', pages:1, size:0, hash:'',
          parse_status:r.failed?'failed':'parsed',
          parse_error:r.failed?('解析失败，已跳过：'+((r.err&&r.err.message)||'未知错误')):'',
          abstract:(r.text||'').slice(0,280), is_metadata_only:false, include:!r.failed,
          dup_of:null, usable_chars:(r.text||'').length, low_pages:[], read_mode:'none', summary_error:''};
      });
      var run=buildOnlineRun(docs, out.parsed.gaps);
      window.__oaCtx={digest:out.digest, hint:hintText||'', gaps:run.gaps, docs:docs};
      window.__applyOnline(docs, run);
    }).catch(renderOAFail);
  }
  function buildOnlineRun(docs, rawGaps){
    var ts=new Date().toISOString();
    var gaps=[]; var evidence=[]; var en=0;
    rawGaps.forEach(function(g,gi){
      var gid='OG'+(gi+1);
      var eids=[];
      (g.quotes||[]).forEach(function(q){
        en++; eids.push('OE'+en);
        evidence.push({id:'OE'+en, claim_type:'gap', claim_id:gid, doc_id:(docs[q.doc_idx-1]||{}).id,
          page:1, section:'', char_offset:null, quote:q.quote||'', match_status:'unverified',
          stance:'support', confidence:g.confidence||'中', ai_declaration:null, derived_from:null});
      });
      gaps.push({id:gid, run_id:'online-'+ts, type:g.type||'context', title:g.title||'',
        argument:g.argument||'', confidence:g.confidence||'中',
        evidence_strength:(g.confidence==='高')?'高':'中', evidence_ids:eids,
        source_doc_ids:(g.evidence_ids||[]).map(function(n){ return docs[n-1]?docs[n-1].id:null; }).filter(Boolean),
        source_count:(g.evidence_ids||[]).filter(function(n){ return docs[n-1]; }).length,
        status:'keep', recommended:gi<3, merged_from:null, answerability_check:null,
        suggested_direction:g.suggested_direction||'', created_at:ts, ai_declaration:null,
        evidence_insufficient:false, unanswered_evidence:[]});
    });
    return {version:1, demo:false, zero_gap:false,
      run:{mode:'online', model:'deepseek-chat', stage:'done', stage_status:'done', updated_at:ts},
      documents:docs, summaries:[], clusters:[], top_n_doc_ids:[], gaps:gaps, topics:[], designs:[],
      evidence:evidence,
      selections:{gap_ids:[], topic_ids:[], design_ids:[]},
      result_items:gaps.map(function(g,i){ return {id:'ri_'+(i+1), item_type:'gap', item_id:g.id, status:'keep'}; }),
      declarations:null};
  }
  window.__oaAnalyzeFiles = function(files, hintText){
    if(!needKey()) return;
    analyzeFiles(files||[], hintText||'');
  };
  /* 顶部横幅按钮：内置示例 → loadDemo；上传 → 在线分析 */
  window.openOnlineAnalysis = function(){
    if(!needKey()) return;
    var body = '<p style="margin:0 0 10px">两种方式：<b>内置示例</b>直接载入 5 篇预生成演示；<b>上传 PDF</b>在浏览器内解析并调用 DeepSeek 生成缺口，'
      +'随后可在向导中继续生成选题与研究设计（在线简化版，非完整 6 步管线）。</p>'
      +'<div style="margin:4px 0 10px">'
      +'<label style="margin-right:14px"><input type="radio" name="oaMode" value="builtin" checked> 内置 5 篇示例（预生成）</label>'
      +'<label><input type="radio" name="oaMode" value="upload"> 上传我的 PDF（≤20 篇，每篇 ≤10MB）</label>'
      +'</div>'
      +'<input class="input" id="oaFiles" type="file" accept="application/pdf,.pdf" multiple style="display:none;width:100%;margin:0 0 10px">'
      +'<label class="small muted" for="oaHint">领域提示（可选）</label>'
      +'<input class="input" id="oaHint" maxlength="80" placeholder="如：AI 与就业 / 数字经济" style="width:100%;margin:4px 0 10px">'
      +'<p class="tiny muted" style="margin:0" id="oaNote">上传模式费用约 ¥0.5–2/次（解析+缺口+选题+设计共 3 次调用，按文本量计费）。'
      +'PDF 与文本不经过任何第三方服务器，只发给 DeepSeek；Key 只保存在你自己的浏览器。</p>';
    openModal('在线分析（真实模型）', body,
      '<button class="btn" data-action="modal-close">取消</button>'
      +'<button class="btn primary" id="oaRunBtn">开始</button>');
    var modes=document.getElementsByName('oaMode');
    for(var i=0;i<modes.length;i++){ modes[i].onchange=onModeChange; }
    var b=document.getElementById('oaRunBtn');
    if(b) b.onclick=runOA;
  };
  function onModeChange(){
    var m=document.querySelector('input[name="oaMode"]:checked');
    var f=document.getElementById('oaFiles'); var n=document.getElementById('oaNote');
    if(!m) return;
    if(m.value==='upload'){
      f.style.display='block';
      n.innerHTML='上传模式：PDF 在<b>你的浏览器内</b>解析（pdf.js，不经过任何服务器），提取文本后只发送给 DeepSeek。'
        +'缺口生成约 ¥0.1–0.5，随后向导中的选题、研究设计各再调用一次模型（合计约 ¥0.5–2/轮）。'
        +'扫描版 PDF 可能提取不到文本。Key 只保存在你自己的浏览器。';
    } else {
      f.style.display='none';
      n.innerHTML='内置 5 篇示例为预生成结果，载入后即可体验完整 6 步流程，不产生任何费用。';
    }
  }
  function runOA(){
    var m=document.querySelector('input[name="oaMode"]:checked');
    var mode=(m&&m.value)||'builtin';
    var hintText=(document.getElementById('oaHint')||{}).value||'';
    if(mode==='upload'){
      var inp=document.getElementById('oaFiles');
      var files=(inp&&inp.files)?Array.prototype.slice.call(inp.files):[];
      var bad=validateFiles(files);
      if(bad){ if(typeof toast==='function') toast(bad,'warn'); return; }
      analyzeFiles(files, hintText);
      return;
    }
    if(typeof loadDemo==='function') loadDemo();
    else { if(typeof toast==='function') toast('演示数据入口不可用，请刷新页面','warn'); }
  }
})();
</script>
'''
# 主脚本补丁 1：暴露全局函数 + 在线模式注入向导
assert app.count("loadStatus();\n})();") == 1, "main IIFE 结尾锚点未命中"
app = app.replace(
    "loadStatus();\n})();",
    "loadStatus();\n"
    "window.openModal=openModal;window.toast=toast;window.openSettings=openSettings;window.loadDemo=loadDemo;\n"
    "window.__applyOnline=function(docs, run){\n"
    "  applyRun(run, true);\n"
    "  state.mode='real'; state.demo=true;\n"
    "  state.step=2; state.maxStep=2; state.view='step2';\n"
    "  state.files.forEach(function(f){ if(f.file) f.status='uploaded'; });\n"
    "  state.uploadStatus='';\n"
    "  state.parseInfo={warnings:['在线简化版：文献为浏览器内解析，未做本地完整校验'],\n"
    "    summary:{total:docs.length,parsed:docs.length,partial:0,scanned:0,encrypted:0,failed:0,duplicates:0,included:docs.length,usable:docs.length,failure_ratio:0},\n"
    "    estimate:{cny:0,minutes:0}};\n"
    "  state.error=null; state.docsChanged=true;\n"
    "  var pj=window.__saveProjectRun(state.projectMeta, run);\n"
    "  if(pj){ state.projectMeta=pj; state.projects=(state.projects||[]).filter(function(p){return p.id!==pj.id;}); state.projects.unshift(pj); }\n"
    "  closeModal();\n"
    "  render();\n"
    "  toast('在线解析完成：'+docs.length+' 篇文献，'+((run.gaps||[]).length)+' 条候选缺口；确认文献集后继续','ok');\n"
    "};\n"
    "})();")

# 主脚本补丁 2：静态演示版里「开始解析」直接走在线分析
assert app.count("function startParse(){\n  if(state.busy) return;") == 1, "startParse 锚点未命中"
app = app.replace(
    "function startParse(){\n  if(state.busy) return;",
    "function startParse(){\n"
    "  if(window.__STATIC_DEMO__){\n"
    "    var pf=state.files.filter(function(f){return f.status==='pending'&&f.file;});\n"
    "    if(!pf.length) return toast('请先选择 PDF','warn');\n"
    "    return window.__oaAnalyzeFiles(pf.map(function(f){return f.file;}), state.domainHint||'');\n"
    "  }\n"
    "  if(state.busy) return;")

# 主脚本补丁 3：在线模式下 generateTopics 走 LLM
assert app.count("  if(state.demo){\n    var keep=topics().filter(function(t){return ids.indexOf(t.gap_id)>=0;});") == 1, "generateTopics demo 锚点未命中"
app = app.replace(
    "  if(state.demo){\n    var keep=topics().filter(function(t){return ids.indexOf(t.gap_id)>=0;});",
    "  if(state.demo && state.run && state.run.run && state.run.run.mode==='online'){\n"
    "    state.busy=true; openBusy('在线生成选题（调用 DeepSeek，约 30–90 秒）…');\n"
    "    var selGaps=gaps().filter(function(g){return ids.indexOf(g.id)>=0;});\n"
    "    window.__oaGenTopics(ids, selGaps).then(function(list){\n"
    "      state.run.topics=(state.run.topics||[]).concat(list);\n"
    "      state.selectedTopics=new Set(list.map(function(t){return t.id;}));\n"
    "      state.selectedDesigns=new Set();\n"
    "      state.staleTopics=false; state.staleDesigns=true;\n"
    "      state.step=4; state.maxStep=Math.max(state.maxStep,4); state.view='step4';\n"
    "      state.busy=false; closeModal();\n"
    "      if(state.projectMeta) state.projectMeta=window.__saveProjectRun(state.projectMeta, state.run)||state.projectMeta;\n"
    "      render();\n"
    "      toast('在线生成 '+list.length+' 条选题','ok');\n"
    "    }).catch(function(err){ state.busy=false; closeModal(); showError(err); });\n"
    "    return;\n"
    "  }\n"
    "  if(state.demo){\n    var keep=topics().filter(function(t){return ids.indexOf(t.gap_id)>=0;});")

# 主脚本补丁 4：在线模式下 generateDesigns 走 LLM
assert app.count("  if(state.demo){\n    var keep=designs().filter(function(d){return ids.indexOf(d.topic_id)>=0;});") == 1, "generateDesigns demo 锚点未命中"
app = app.replace(
    "  if(state.demo){\n    var keep=designs().filter(function(d){return ids.indexOf(d.topic_id)>=0;});",
    "  if(state.demo && state.run && state.run.run && state.run.run.mode==='online'){\n"
    "    state.busy=true; openBusy('在线生成研究设计（调用 DeepSeek，约 30–90 秒）…');\n"
    "    var selTopics=topics().filter(function(t){return ids.indexOf(t.id)>=0;});\n"
    "    window.__oaGenDesigns(ids, selTopics).then(function(list){\n"
    "      state.run.designs=(state.run.designs||[]).concat(list);\n"
    "      state.selectedDesigns=new Set(list.map(function(d){return d.id;}));\n"
    "      state.staleDesigns=false;\n"
    "      state.step=5; state.maxStep=Math.max(state.maxStep,5); state.view='step5';\n"
    "      state.busy=false; closeModal();\n"
    "      if(state.projectMeta) state.projectMeta=window.__saveProjectRun(state.projectMeta, state.run)||state.projectMeta;\n"
    "      render();\n"
    "      toast('在线生成 '+list.length+' 份研究设计','ok');\n"
    "    }).catch(function(err){ state.busy=false; closeModal(); showError(err); });\n"
    "    return;\n"
    "  }\n"
    "  if(state.demo){\n    var keep=designs().filter(function(d){return ids.indexOf(d.topic_id)>=0;});")

# 主脚本补丁 5：在线模式下快速路径先在线生成选题与设计
assert app.count("  if(state.demo){\n    var gids=rec.map(function(g){return g.id;});") == 1, "quickPath demo 锚点未命中"
app = app.replace(
    "  if(state.demo){\n    var gids=rec.map(function(g){return g.id;});",
    "  if(state.demo && state.run && state.run.run && state.run.run.mode==='online'){\n"
    "    state.busy=true; openBusy('在线生成选题与研究设计（调用 DeepSeek，约 1–3 分钟）…');\n"
    "    var qgids=rec.map(function(g){return g.id;});\n"
    "    window.__oaGenTopics(qgids, rec).then(function(tlist){\n"
    "      state.run.topics=(state.run.topics||[]).concat(tlist);\n"
    "      var qtids=tlist.map(function(t){return t.id;});\n"
    "      return window.__oaGenDesigns(qtids, tlist);\n"
    "    }).then(function(dlist){\n"
    "      state.run.designs=(state.run.designs||[]).concat(dlist);\n"
    "      state.selectedTopics=new Set((state.run.topics||[]).map(function(t){return t.id;}));\n"
    "      state.selectedDesigns=new Set(dlist.map(function(d){return d.id;}));\n"
    "      state.staleTopics=false; state.staleDesigns=false;\n"
    "      state.step=6; state.maxStep=6; state.view='step6'; state.wbSelected=(selectedGapList()[0]||{}).id||'';\n"
    "      state.busy=false; closeModal();\n"
    "      if(state.projectMeta) state.projectMeta=window.__saveProjectRun(state.projectMeta, state.run)||state.projectMeta;\n"
    "      render();\n"
    "      toast('快速路径（在线）完成：已进入工作台，请预览后导出','ok');\n"
    "    }).catch(function(err){ state.busy=false; closeModal(); showError(err); });\n"
    "    return;\n"
    "  }\n"
    "  if(state.demo){\n    var gids=rec.map(function(g){return g.id;});")

# 主脚本补丁 6：在线模式下 persistRun 照常同步状态（run_update 由静态版放行）
assert app.count("  if(!state.run || state.demo) return Promise.resolve();") == 1, "persistRun 锚点未命中"
app = app.replace(
    "  if(!state.run || state.demo) return Promise.resolve();",
    "  if(!state.run || (state.demo && !(state.run.run&&state.run.run.mode==='online'))) return Promise.resolve();")

# 主脚本补丁 7：导出格式标签去掉「后端生成」（静态版为客户端生成）
assert app.count("'<option value=\"md\">Markdown（后端生成真实文件）</option>") == 1, "导出标签锚点未命中"
app = app.replace("'<option value=\"md\">Markdown（后端生成真实文件）</option>",
                  "'<option value=\"md\">Markdown</option>")

# 主脚本补丁 8：导出报告注释区分在线/内置
assert app.count("'<div class=\"rpt-note\"><b>本报告使用内置演示数据，不代表对用户文献的真实分析结果。</b></div>'") == 1, "rpt-note 锚点未命中"
app = app.replace(
    "'<div class=\"rpt-note\"><b>本报告使用内置演示数据，不代表对用户文献的真实分析结果。</b></div>'",
    "'<div class=\"rpt-note\"><b>'+(state.run&&state.run.run&&state.run.run.mode==='online'?'本报告由在线简化版生成（静态演示环境），不代表完整 6 步管线结果；完整分析请本地运行。':'本报告使用内置演示数据，不代表对用户文献的真实分析结果。')+'</b></div>'")

marker = app.index("<script>")
app = app[:marker] + override + app[marker:]

out = os.path.join(ROOT, "docs", "index.html")
io.open(out, "w", encoding="utf-8").write(app)
io.open(os.path.join(ROOT, "docs", "demo.html"), "w", encoding="utf-8").write(app)
print("OK bytes=%d scripts=%d -> docs/index.html, docs/demo.html" % (
    len(app.encode("utf-8")), app.count("<script>")))
