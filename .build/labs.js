// 每个演示只读写自己的控件，离线运行，不发送读者输入。
(() => {
  const number = (n, digits = 2) => Number(n.toFixed(digits));
  const probability = scores => {
    const weights = scores.map(x => Math.exp(x - Math.max(...scores)));
    const sum = weights.reduce((a, b) => a + b);
    return weights.map(w => w / sum);
  };
  const bars = (labels, ratios) => labels.map((label, i) =>
    [label, ratios[i], number(100 * ratios[i], 1) + '%']);
  const lessons = {
    descent: ['梯度下降 · 一步要走多远？','从 x=4 开始，损失为 x²，每步按 x ← x − 2ηx 更新。试试 η=0.5、1 和 1.1。',
      [['学习率 η',0,1.2,0.05,0.2],['步数',1,10,1,6]], (rate, steps) => {
        const xs = Array.from({length:steps+1}, (_, i) => 4 * (1 - 2 * rate) ** i);
        const max = Math.max(...xs.map(Math.abs));
        return ['最终损失 '+number(xs[steps] ** 2, 5)+'。条长表示离零的距离，负号代表跨到了另一侧。',
          xs.map((x,i) => ['第 '+i+' 步',Math.abs(x)/max,number(x,4)])];
      }],
    fit: ['过拟合 · 该保留哪一轮？','固定示意曲线。多训练几轮，看验证误差何时反弹。实际训练不一定如此。',
      [['训练轮次',1,10,1,3]], n => {
        const train = 0.8 * Math.exp(-0.35*n);
        const val = 0.17 + 0.018 * (n-5)**2;
        return [n>5?'验证误差已回升。回看第 5 轮的检查点。':'比较两条误差，寻找验证误差最低点。',
          [['训练误差',train,number(train,3)],['验证误差',val,number(val,3)]]];
      }],
    neuron: ['神经元 · 一道会移动的门','输入 x 先乘权重 w，再加偏置 b。ReLU 将负值截为零。',
      [['输入 x',-3,3,0.5,2],['权重 w',-2,2,0.5,1.5],['偏置 b',-3,3,0.5,-1]], (x,w,b) => {
        const z = x*w+b;
        return ['z = '+x+' × ('+w+') + ('+b+') = '+z+'，输出 '+Math.max(0,z)+'。条长取绝对值。',
          [['加权和',Math.abs(z)/9,z],['ReLU',Math.max(0,z)/9,Math.max(0,z)]]];
      }],
    tokens: ['分词 · 字数和费用','教学规则把连续英文、连续数字、单个汉字或标点各算一段，略过空格。真实 token 请用实验 04 的分词器核对。',
      [['试写一句话','AI 可以读 2 页吗？'],['输入单价（元 / 百万段）',0,50,1,10]], (text,price) => {
        const parts=text.match(/[a-zA-Z]+|[0-9]+|[^\s]/gu)||[];
        return [(parts.join(' · ')||'空输入')+'\n'+[...text].length+' 个字符，'+parts.length+' 段。按示意单价，千次输入 '+number(parts.length*price/1000,4)+' 元。',[]];
      }],
    temp: ['温度 · 下一个词会是什么？','给三个候选固定分数 3、2、1。先除以温度，再经 softmax 归一化。',
      [['温度',0.1,2,0.1,1]], t => ['“请提供…”之后的示意概率。低温更集中，不能保证事实正确。',
        bars(['发票','收据','地图'],probability([3/t,2/t,1/t]))]],
    attention: ['注意力 · 哪个位置权重更高？','把“北京 / 两晚 / 上限”的查询与键的缩放点积简化为三个分数，只调整第一个。这里没有读取真实模型。',
      [['北京的分数',-3,5,0.5,1]], x => ['权重之和约为 100%。权重大小不能单独解释最终决策。',
        bars(['北京','两晚','上限'],probability([x,1,2]))]],
    embed: ['向量 · 调整查询方向','二维示意。两个单位向量夹角越小，余弦相似度越高。条长按 −1 到 1 映射。',
      [['查询角度（度）',0,180,5,30]], a => ['分别对比位于 0°、70° 和 160° 的资料。',
        [0,70,160].map((angle,i) => {
          const cos=Math.cos((a-angle)*Math.PI/180);
          return [['住宿','出差','招聘'][i],(cos+1)/2,number(cos,3)];
        })]],
    rag: ['检索 · 多取一条会怎样？','问题为“北京住一晚上限多少？”排序固定，观察上下文和出处怎样变化。示意分数不来自真实检索。',
      [['取回条数 k',1,3,1,1]], k => {
        const docs=['员工手册：出差需审批','报销制度：北京每晚 600 元','旧版制度：北京每晚 500 元'];
        return ['提问 → 取前 '+k+' 块 → 仅据有效条款回答\n'+docs.slice(0,k).join('\n')+'\n'+
          ['证据不足，暂不作答。','可答 600 元，引用报销制度。','出现旧版冲突，核对生效日期后再答。'][k-1],
          bars(['相关度 1','相关度 2','相关度 3'].slice(0,k),[.92,.87,.61])];
      }],
    agent: ['Agent · 确认之前能走多远？','纸面模拟，不执行真实工具。把授权设为 0，再把步骤推进到最后。',
      [['步骤',1,4,1,2],['人工确认（0 否 / 1 是）',0,1,1,0]],(step,ok) =>
        [step===4&&!ok?'停在草稿，未获授权，无执行回执。':['只读查询','生成草稿 v1',ok?'已确认 v1':'等待确认', '模拟发送 v1 并记录回执'][step-1],
          [['完成阶段',Math.min(step,ok?4:3)/4,Math.min(step,ok?4:3)+'/4']]]],
    mcp: ['MCP · 跟踪一次只读调用','依次查看发起请求、转发、读取与返回。示意调用省略连接初始化与协议封装。',
      [['消息序号',1,4,1,1]], n => {
        const stages=['Host → Client：允许查询虚构笔记','Client → Server：调用 read_note，编号 07','Server：核对访问范围，读取记录','Server → Client → Host：返回内容和出处'];
        return [stages.slice(0,n).join('\n'),[]];
      }],
    cost: ['单位经济 · 多一个用户会怎样？','按月估算，假定单人变动成本已含分摊。收入为零时不计算毛利率。',
      [['付费人数',0,1000,1,100],['每人月价（元）',0,100,1,29],['每人变动成本（元）',0,100,1,12],['月固定成本（元）',0,10000,100,2000]],(users,price,variable,fixed) => {
        const revenue=users*price, cost=users*variable+fixed, scale=Math.max(revenue,cost,1);
        const each=price-variable;
        return ['本月结余 '+(revenue-cost)+' 元，毛利率'+(revenue?' '+number(100*each/price,1)+'%':'无定义')+'。'+
          (each>0?'至少 '+Math.ceil(fixed/each)+' 人可覆盖固定成本。':'增加用户不能带来正贡献。'),
          [['月收入',revenue/scale,revenue],['总成本',cost/scale,cost]]];
      }]
  };

  function element(parent,tag,text) {
    const node=document.createElement(tag);
    if (text!==undefined) node.textContent=text;
    parent.appendChild(node);
    return node;
  }
  for (const box of document.querySelectorAll('[data-lab]')) {
    const [title,description,fields,calculate]=lessons[box.dataset.lab];
    const heading=element(box,'strong',title);
    heading.id='lab-'+box.dataset.lab;
    box.setAttribute('role','group');
    box.setAttribute('aria-labelledby',heading.id);
    element(box,'p',description);
    const controls=fields.map(([label,min,max,step,initial])=>{
      const row=element(box,'div');
      row.className='lab-field';
      element(row,'span',label);
      function input(type) {
        const node=element(row,'input');
        node.type=type;
        node.setAttribute('aria-label',label);
        if(type==='text') {
          node.maxLength=120;
          node.value=min;
        } else Object.assign(node,{min,max,step,value:initial});
        return node;
      }
      if (typeof min==='string') {
        const field=input('text');
        field.oninput=render;
        return ()=>field.value;
      }
      const slider=input('range'), direct=input('number');
      slider.oninput=()=>{direct.value=slider.value;render();};
      direct.oninput=()=>{
        if(direct.value!=='' && direct.validity.valid) {
          slider.value=direct.value;
          render();
        }
      };
      direct.onchange=()=>{direct.value=slider.value;};
      return ()=>Number(slider.value);
    });
    const chart=element(box,'div'),output=element(box,'output');
    function render() {
      const [text,rows]=calculate(...controls.map(get=>get()));
      chart.replaceChildren();
      for(const [name,ratio,value] of rows) {
        const row=element(chart,'div');
        row.className='lab-bar';
        element(row,'span',name);
        const bar=element(row,'progress');
        bar.setAttribute('aria-label',name);
        bar.value=ratio;
        element(row,'b',value);
      }
      output.textContent=text;
    }
    render();
  }
})();
