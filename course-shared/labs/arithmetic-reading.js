// Each panel uses the small teaching example in its own lesson.
(function () {
  "use strict";
  const panels = {
    places: ["指数 n", [0,1,2,3,4,5,6], n => {
      const a = 3 ** n;
      return ["实绝对值 "+a+"　·　3 进绝对值 "+(n ? "1/"+a : "1"), "两者乘积为 1。每增加一次指数，前者乘 3，后者除以 3。"];
    }],
    sheaves: ["线丛次数 d", [-2,-4,-3,-1,0,1,2,3], d => {
      const missing = Array.from({length:Math.max(0,-d-1)}, (_,j)=>d+j+1);
      return ["左图 j ≥ 0　·　右图 j ≤ "+d, "缺口："+(missing.join("、") || "无")+"。h⁰ = "+Math.max(d+1,0)+"，h¹ = "+missing.length+"，χ = "+(d+1)+"。"];
    }],
    dual: ["整数格映射 x ↦ mx，选择 m", [1,2,3,4], m => {
      const image = Array.from({length:13},(_,i)=>i-6).filter(x=>x%m===0);
      return ["像中落在 [−6, 6] 的整数："+image.join("，"), "像的指数为 "+m+"。在有理数中，1 的原像是 "+(m===1?"1":"1/"+m)+"。"];
    }],
    selmer: ["被 2 杀掉的障碍维数 u", [0,2], u =>
      ["4 = "+(3-u)+" + 1 + "+u,"自由秩 r = "+(3-u)+"。这里仅比较两组维数，未指定真实曲线。"]],
    height: ["第二根向量", ["Q","P + Q","2Q","3Q"], (v,i) => {
      const a = i===1?1:0, b = Math.max(1,i);
      return ["新基列坐标 (1, 0) 与 ("+a+", "+b+")，面积放大 "+b+" 倍。","Gram 行列式为 5 × "+b+"² = "+(5*b*b)+(b===1?"，仍生成原格。":"，只生成子格。")];
    }],
    artin: ["奇素数 p", [3,5,7,11,13,17,19], p => {
      const split = p%4===1;
      return ["p = "+p+" ≡ "+(p%4)+" (mod 4)，χ(p) = "+(split?"+1":"−1"),
        split?"分裂：两个因子相同，乘积 1/(1−T)²。":"惰性：两个符号相反，乘积 1/(1−T²)。"];
    }],
    leading: ["用来代入的子格指数", [1,2,3,4], m =>
      ["调节子输入值 "+3*m*m+"，反推群阶 4/"+m**2+" = "+["","4","1","4/9","1/4"][m],
       ["","使用了完整的自由格。","仍是整数，却与正确输入的结果不同。","非整数，必须检查输入。","非整数，必须检查输入。"][m]]],
    synthetic: ["改变首项系数", ["原值","三者都乘 2","只把 a 乘 2","只把 c 乘 2"], (_,i)=>{
      const [a,b,c]=[[6,2,2],[12,4,4],[12,2,2],[6,2,4]][i];
      return ["(a, b, c) = ("+[a,b,c].join(", ")+")，ab/c² = "+a*b/c**2,["基准值为 3。","分子分母都扩大四倍，无法察觉共同缩放。","分子扩大两倍，商也扩大两倍。","分母扩大四倍，商只剩四分之一。"][i]];
    }],
    verify: ["选择要核对的声明", ["EquivariantBSDRank","StrongBSD","NumberFieldBSD"], (_,i)=>
      ["能否区分 6h² 与 9h²？",["仅比较消失阶，两者都是 2。","能。归一化导数须等于明确的算术表达式。","能。所有许可算术数据给出同一个正数，归一化导数须等于它。"][i]]]
  };
  window.CourseLearning.register("arithmetic-reading", (root,{el,svg})=>{
    const topic=root.dataset.topic;
    const [prompt,options,compute]=panels[topic];
    const select=el("select",{style:"max-width:100%;padding:7px;font:inherit;color:var(--fg);background:var(--bg);border:1px solid var(--border);border-radius:6px"},
      options.map((v,i)=>el("option",{value:i},String(v))));
    const result=el("div",{"aria-live":"polite"});
    function render(){
      const i=select.selectedIndex, [answer,hint]=compute(options[i],i);
      result.replaceChildren(el("p",{},answer));
      if(topic==="height"){
        const a=i===1?1:0, b=Math.max(1,i);
        const chart=svg("svg",{viewBox:"0 0 360 176",role:"img","aria-label":answer,style:"display:block;width:100%;max-width:420px;margin:auto"});
        // Coordinates in the original P,Q basis, not orthonormal height coordinates.
        const xy=(x,y)=>[40+64*x+20*y,150-40*y];
        const poly=(m,n,color)=>svg("polygon",{points:[[0,0],[1,0],[1+m,n],[m,n]].map(v=>xy(...v).join(",")).join(" "),stroke:color,fill:color,"fill-opacity":0.14,"stroke-width":2});
        chart.append(poly(0,1,"var(--cl-gold)"),poly(a,b,"var(--accent)"));
        for(let j=0;j<=3;j++)for(let k=0;k<=3;k++){
          const [cx,cy]=xy(j,k);
          chart.append(svg("circle",{cx,cy,r:3,fill:"var(--fg)"}));
        }
        result.append(chart,el("small",{},"原基坐标示意 · 金色为原区域，主题色为所选区域。"));
      }
      result.append(topic==="verify"?el("details",{},[el("summary",{},"查看判据"),el("p",{},hint)]):el("p",{},hint));
    }
    root.replaceChildren(el("label",{className:"cl-control"},[el("span",{},prompt),select]),result);
    select.addEventListener("change",render);
    render();
  });
})();
