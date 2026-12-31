/* Four deterministic teaching models. All times are synthetic. */
(() => {
  "use strict";
  function read(p, n) {
    const selected = Array.from({length:12}, (_,i)=>i+1).filter(i=>i===1 || i>12-n);
    return {selected, hit:selected.includes(p), group:p%2 ? "奇" : "偶"};
  }
  function draft(k,a,v) {
    const accepted=Math.min(k,a);
    const time=k+v;
    return {accepted, count:accepted+1, time, ratio:10*(accepted+1)/time};
  }
  function round(n,d) {
    // Integer thousandths avoid accidental binary floating point ties.
    let direct=1000, shown=1000, carry=0;
    const states=[[direct,shown,carry,1000]];
    for(let i=1;i<=n;i++){
      direct=Math.round((direct-d)/10)*10;
      const next=shown+carry-d;
      shown=Math.round(next/10)*10;
      carry=next-shown;
      states.push([direct,shown,carry,1000-i*d]);
    }
    return states;
  }
  function move(scattered, boundary, bandwidth) {
    const source=[1,2,3,8,9], dest=source.map((_,i)=>20+i*(scattered?2:1));
    const runs=[];
    source.forEach((s,i)=>{
      if(i===0 || s!==source[i-1]+1 || dest[i]!==dest[i-1]+1 || (boundary && i===2))runs.push([]);
      runs.at(-1).push([s,dest[i]]);
    });
    return {runs, us:5e6/(1024*bandwidth)+40*runs.length};
  }
  if(typeof module==="object" && module.exports) {
    module.exports={read,draft,round,move};
    return;
  }
  window.CourseLearning.register("model-systems", root=>{
    const mode=root.dataset.case;
    const control=(title,id,min,max,val)=>'<label>'+title+' <output for="'+id+'"></output><input type="range" id="'+id+'" min="'+min+'" max="'+max+'" value="'+val+'"></label>';
    const check=(title,id)=>'<label><input type="checkbox" id="'+id+'"> '+title+'</label>';
    const inputs={
      read:control("编号 7 所在的位置","pos",1,12,5)+control("末尾精读几个位置","width",1,11,3),
      draft:control("草稿长度","length",1,6,4)+control("连续匹配数","accepted",0,4,2)+control("一次验证耗时（ms）","verify",5,40,16),
      round:control("更新步数","steps",1,25,10)+control("每步扣减（千分之一）","delta",1,9,3),
      move:check("打散目的端","scattered")+check("在 2 和 3 之间增加边界","boundary")+control("有效带宽（GiB/s）","bandwidth",4,24,10)
    };
    root.classList.add("model-lab");
    root.innerHTML='<form>'+inputs[mode]+'<div class="ms-graph" aria-hidden="true"></div><div class="ms-text" role="status"></div><button type="reset">恢复题设</button></form>';
    const $=q=>root.querySelector(q), num=id=>Number($('#'+id).value);
    const block=(value,cls="")=>'<span class="'+cls+'">'+value+'</span>';
    const track=parts=>'<div class="ms-track">'+parts.join("")+'</div>';
    const result=(graph,info)=>{$(".ms-graph").innerHTML=graph; $(".ms-text").textContent=info;};
    function draw(){
      if(mode==="draft"){
        const a=$("#accepted");a.max=num("length");a.value=Math.min(a.value,a.max);
      }
      root.querySelectorAll('output').forEach(el=>el.textContent=$('#'+el.getAttribute('for')).value);
      if(mode==="read"){
        const p=num("pos"),r=read(p,num("width"));
        const cards=Array.from({length:12},(_,i)=>block((i+1)+'<br><b>'+(p===i+1?'7':'·')+'</b>',(r.selected.includes(i+1)?"on ":"")+(p===i+1?"key":"")));
        result('每格上方为位置，下方为内容。实色表示已读。'+track(cards),
          '精读 '+r.selected.length+' 个位置，'+(r.hit?'找到了位置 '+p+'。':'漏掉了位置 '+p+'。')+'分组笔记只记得'+r.group+'数组均值为 7/6，另一组为 0。');
      }else if(mode==="draft"){
        const k=num("length"),r=draft(k,num("accepted"),num("verify"));
        const cards=Array.from({length:k},(_,i)=>block("ABCDEF"[i],i<r.accepted?"on":i===r.accepted?"key":""));
        result("草稿"+track(cards)+"本轮交付"+track([..."ABCDEF".slice(0,r.accepted)].map(x=>block(x,"on")).concat(block(r.accepted===k?"额外":"X","key"))),
          '连续匹配 '+r.accepted+' 个，'+(k===r.accepted?'目标模型再给一个。':'在首个分歧处改用 X。')+'前进 '+r.count+' 个共用 '+r.time+' ms。基线 '+10*r.count+' ms，速度比 '+r.ratio.toFixed(2)+'。');
      }else if(mode==="round"){
        const states=round(num('steps'),num('delta')), last=states.at(-1);
        const vals=states.flatMap(row=>[row[0],row[1],row[3]]),min=Math.min(...vals,990);
        const curve=(idx,color,dash)=>'<polyline fill="none" stroke-width="3" stroke="'+color+'" stroke-dasharray="'+dash+'" points="'+states.map((row,i)=>(10+380*i/(states.length-1))+','+(12+(1000-row[idx])*110/(1000-min))).join(" ")+'"/>';
        result('<svg viewBox="0 0 400 140" role="presentation">'+curve(0,"var(--accent)","7 5")+curve(1,"var(--link)","none")+curve(3,"var(--fg)","2 5")+'</svg>横轴为步数，纵轴从 '+(min/1000).toFixed(3)+' 到 1.000。',
          '虚线直接舍入 '+(last[0]/1000).toFixed(2)+'，实线带补偿显示 '+(last[1]/1000).toFixed(2)+'，余量 '+(last[2]/1000).toFixed(3)+'。点线精细值 '+(last[3]/1000).toFixed(3)+'。正中点取较大的邻值。');
      }else{
        const r=move($("#scattered").checked,$("#boundary").checked,num("bandwidth"));
        result("同色相邻块一起提交。上排为来源，下排为目的地。"+track(r.runs.flatMap((run,i)=>run.map(([s,d])=>block(s+"<br>↓<br>"+d,i%2?"key":"on")))),
          '共 '+r.runs.length+' 段，发起开销 '+40*r.runs.length+' μs。总计 '+r.us.toFixed(2)+' μs，'+(r.us<630?"恢复更快。":"重算 630 μs 更快。"));
      }
    }
    $("form").addEventListener("input",draw);
    $("form").addEventListener("reset",()=>{if(mode==="draft")$("#accepted").max=4;queueMicrotask(draw);});
    draw();
  });
})();
