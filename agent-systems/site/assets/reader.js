(() => {
  'use strict';
  const get = q => document.querySelector(q);
  const dir = get('.directory');
  if (dir) {
    const small = matchMedia('(max-width: 900px)');
    function layout() {
      dir.open = !small.matches;
      const active = dir.querySelector('[aria-current]');
      if (dir.open && active) dir.parentNode.scrollTop = active.offsetTop - 212;
    }
    layout();
    small.addEventListener('change', layout);
  }
  const key = 'agent201.v1.progress';
  const mark = get('[data-done]');
  const begin = get('#begin');
  let done = new Set();
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (Array.isArray(saved)) done = new Set(saved.filter(x => Number.isInteger(x) && x > 0 && x <= 20));
  } catch {}
  function refresh() {
    document.querySelectorAll('[data-number]').forEach(a => a.classList.toggle('done',done.has(+a.dataset.number)));
    document.querySelectorAll('[data-count]').forEach(el => el.textContent = '已学 '+done.size+' / 20');
    if (mark) {
      const ok = done.has(+mark.dataset.done);
      mark.setAttribute('aria-pressed',String(ok));
      mark.textContent = ok ? '✓ 已学完 · 撤销' : '标记学完';
    }
    if (begin && done.size) {
      const a = get('.entries a:not(.done)');
      begin.href = a ? a.href : 'projects.html';
      begin.textContent = a ? '继续第 '+a.firstElementChild.textContent+' 章 →' : '进入综合实践 →';
    }
  }
  if (mark) mark.addEventListener('click', () => {
    const n = +mark.dataset.done;
    if (done.has(n)) done.delete(n); else done.add(n);
    try { localStorage.setItem(key, JSON.stringify([...done])); } catch {}
    refresh();
  });
  refresh();
  const retry = get('#retry');
  if (retry) {
    function replay(change) {
      const ids = new Set(['render/7']);
      const next = change ? 'render/8' : 'render/7';
      ids.add(next);
      get('#dispatch').innerHTML = [
        ['01', '首次提交', 'render/7', '已生成'],
        ['02', '网络中断', '×', '回执丢失'],
        ['03', '恢复重试', next, change ? '重复生成' : '取回旧回执']
      ].map((r,i) => '<div class="'+(i === 1 || i === 2 && change ? 'warn' : '')+'"><span>'+r[0]+'</span><b>'+r[1]+'</b><code>'+r[2]+'</code><strong>'+r[3]+'</strong></div>').join('');
      get('#outcome').textContent = '两次请求，实际渲染 '+ids.size+' 次。'+(change ? '新编号让服务端以为接到了新任务。' : '服务端认得这个编号。');
      retry.setAttribute('aria-pressed',String(change));
      retry.textContent = change ? '改用原来的编号' : '重试时换一个编号';
    }
    retry.onclick = () => replay(retry.getAttribute('aria-pressed') !== 'true');
    replay(false);
  }
  const box = get('[data-sim]');
  if (!box) return;
  // In-page counterfactuals use the units and assumptions of the lab, without device access.
  const model = {
    2: ['可用预算',4,12,1,7,' 单位'],
    6: ['截图横坐标',340,460,2,400,' px'],
    7: ['人开始接管的时刻',0,160,5,60,' ms'],
    8: ['打断前已播放',0,1200,25,500,' ms'],
    12: ['B 申请租约的时刻',1,6,1,4,' s'],
    15: ['首个变化的块',1,4,1,2,''],
    17: ['允许的 p95 上限',800,1200,25,1000,' ms'],
    20: ['第三条奖励',0,2,0.1,2,'']
  };
  const n = +box.dataset.sim;
  const [name,min,max,step,initial,unit] = model[n];
  box.innerHTML = '<label for="dial">'+name+'<output for="dial"></output></label><input type="range" id="dial" min="'+min+'" max="'+max+'" step="'+step+'" value="'+initial+'"><div class="graph" aria-hidden="true"></div><p aria-live="polite"></p>';
  const dial = get('#dial');
  const graph = get('.graph');
  const label = get('output');
  const desc = get('.simulation p');
  const line = (txt, a,b, pin, end, warn=false) =>
    '<div class="row"><span>'+txt+'</span><div class="axis"><i class="'+(warn?'warn':'')+'" style="left:'+a+'%;width:'+(b-a)+'%"></i>'+(pin==null?'':'<u style="left:'+pin+'%"></u>')+'</div><b>'+end+'</b></div>';
  function draw() {
    const v = Number(dial.value);
    label.textContent = v + unit;
    dial.setAttribute('aria-valuetext', label.textContent);
    let g, t;
    switch(n) {
      case 2:
        g = line('可调度',0,(v-2)*10,60,(v-2)+' 单位',v<8)+line('深推理',0,60,60,'6 单位');
        t = '预留 2 单位验收。'+(v<8?'剩余不足 6，先挂起。快模型虽便宜，达不到本题能力下限。':'深推理可放行。若花满上限，验收后还剩 '+(v-8)+' 单位。');
        break;
      case 6: {
        const x = v/2+50, hit = x>=240 && x<260;
        g = line('目标区间',100/3,200/3,(v-340)/1.2,'x = '+x,!hit);
        t = '窗口起点 50，缩放 2 倍。50 + '+v+' ÷ 2 = '+x+'。固定 y = 130 且画面未变，'+(hit?'落在 [240, 260) 内。':'超出 [240, 260)，拒绝点击。');
        break;
      }
      case 7: {
        const epoch = v>120 ? 1 : v+30>120 ? 2 : 3;
        g = line('人接管',v/2,(v+30)/2,60,(v+30)+' 归还')+line('旧动作',0,60,60,'120 提交',epoch>1);
        t = '单位为毫秒。接管持续 30，同刻先交接。竖线处为第 '+epoch+' 代。'+['','旧点击已经提交，后来的接管无法撤销它。','人正在操作，旧点击被拦下。','控制权已归还。只看当前主人会错放旧点击，核对代际就能拦下。'][epoch];
        break;
      }
      case 8:
        g = line('已听到',0,v/12,v/12,v+' ms')+line('待丢弃',v/12,100,v/12,(1200-v)+' ms',true);
        t = '服务端已发 1200 ms。按 24 kHz 单声道算，听到 '+(24*v)+' 个采样，保留前 '+v+' ms 对话。已提交的工具仍要单独查回执。';
        break;
      case 12:
        g = line('A 租约',0,5/11*100,6/11*100,'6 s 回报',true)+line('B 租约',v*100/11,(v<5?v:v+5)*100/11,7/11*100,v<5?'未取到':'7 s 回报');
        t = 'A 在第 5 秒到期，两条竖线分别标出回报时间。'+(v<5?'B 来早了，申请被拒。A 回报已过期，需要重新调度。':'B 持有新租约，A 的迟到结果无权覆盖它。');
        break;
      case 15:
        g = '<div class="segments">'+['策略','工具','材料','问题'].map((x,i)=>'<span class="'+(i<v-1?'matched':i===v-1?'warn':'')+'">'+x+'</span>').join('')+'</div>';
        t = '可复用 '+(v-1)+' 块，重算 '+(5-v)+' 块。变化后的相同文字也有不同的上文。此处每块等长，未模拟服务商的最低命中长度。';
        break;
      case 17:
        g = line('A · 2/3',0,75,v/12,'900 ms',v<900)+line('B · 3/3',0,1100/12,v/12,'1100 ms',v<1100);
        t = (v<900?'两组都超时。':v<1100?'只有 A 的延迟达标，每成功一次花 4.5 单位。':'两组延迟均达标。B 每成功一次花 3 单位，低于 A 的 4.5。')+'仅 3 条样本，不能据此推断线上尾延迟。';
        break;
      case 20: {
        const r=[0,1,v], avg=(1+v)/3, sd=Math.sqrt(r.reduce((s,x)=>s+(x-avg)**2,0)/2);
        g=r.map(x=>{ const a=(x-avg)/(sd+0.0001), end=50+40*a;
          return line('奖励 '+x,Math.min(50,end),Math.max(50,end),50,a.toFixed(3),a<0); }).join('');
        t = '组均值 '+avg.toFixed(2)+'，样本标准差 '+sd.toFixed(2)+'。只改第三条奖励，第二条的相对优势也变了。再到下方 B 组看全同分。';
        break;
      }
    }
    graph.innerHTML = g;
    desc.textContent = t;
  }
  dial.addEventListener('input',draw);
  draw();
})();

(() => {
  const quiz = document.querySelector('.quiz');
  if (quiz) {
    const buttons = [...quiz.querySelectorAll('button')];
    const help = quiz.querySelector('details');
    const message = quiz.querySelector('[role=status]');
    buttons.forEach((button,i)=>button.addEventListener('click', () => {
      buttons.forEach(other=>other.setAttribute('aria-pressed', String(other===button)));
      const correct = i+1===Number(quiz.dataset.answer);
      help.open = correct;
      message.textContent = correct ? "判断正确。再读下一段，看看这条规则为什么成立。" : "这个选择还有问题。回到例题，检查“"+quiz.dataset.hint+"”，再试一次或展开解析。";
      quiz.classList.toggle("solved",correct);
    }));
  }
  const target=document.querySelector('#replay');
  if(!target)return;
  const live=target.querySelector('[role=status]'), log=target.querySelector('ol');
  const mode=target.querySelector("select");
  const buttons=[...target.querySelectorAll('button[data-choice]')];
  let check, remaining, closed;
  function add(label,what,result) {
    const row=document.createElement('li');
    [label,what,result].forEach(value=>{const el=document.createElement('span');el.textContent=value;row.append(el)});
    log.append(row);
  }
  function render(text) {
    target.querySelector('.balance').textContent='第 2 版　·　还可执行 '+remaining+' 次';
    live.textContent=text;
    buttons.forEach(btn=>btn.disabled=closed);
  }
  function reset() {
    check=null;remaining=1;closed=false;log.replaceChildren();
    add('第 1 版','运行测试','通过');
    add('第 2 版','再次修改','已写入');
    add('第 2 版','检查范围','通过');
    render('目前有一张范围单、一张测试单。两张都能用吗？');
  }
  buttons.forEach(btn=>btn.onclick=()=>{
    const choice=btn.dataset.choice;
    if(choice==='test'){
      if(!remaining){render('最后一次检查已经用完。根据刚才的结果选择交付或报告阻塞。');return;}
      remaining--;check=mode.value==='ok';
      add('第 2 版','运行测试',check?'通过':'失败');
      render(check?'这次通过了。只剩零次机会，能不能交付？':'这次没通过。没有剩余机会了，你会怎么交代？');
    }else if(choice==='finish'){
      if(check!==true){render(check===null?'先别交。第 1 版通过测试后文件又改了。请让第 2 版跑一次。':'最后一次测试失败，不能交付。请报告阻塞。');return;}
      closed=true;render('verified · 第 2 版两项都通过了！预算用完也可以交付。换成测试失败的情形再试一次。');
    }else{
      if(remaining||check){render(remaining?'还有一次机会。先补第 2 版缺少的测试。':'当前版已经全部通过。即使没有剩余预算，也可以交付。');return;}
      closed=true;render('blocked · 正确。把失败的测试单连同第 2 版交给人，说明还差一次修复。');
    }
  });
  target.querySelector('[data-reset]').onclick=reset;
  mode.onchange=reset;
  reset();
})();
