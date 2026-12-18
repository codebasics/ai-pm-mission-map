/* =====================================================================
   MISSION MAP TRACKER  ·  Excel as a mini database
   The same code builds the .xlsx in the browser (ExcelJS global) and in
   Node (to make the blank template). Column layout is fixed: the page
   reads it back, so do not reorder columns in Excel.
   ===================================================================== */
const TRACKER = (function(){
  const NAVY='FF0F1B3D', BLUE='FF3B82F6', SOFT='FFEAF2FF', GREY='FF6B7589', LINE='FFE3E8F2', GREEN='FF0E9F6E';
  const STEP={b:'Build',s:'Ship',w:'Show',p:'Prove'};
  const STAGES={pm:'Product manager',proj:'Project or program manager',ba:'Business analyst or consultant',tech:'Engineer or data professional',fresher:'Student or fresher',break:'Career break'};
  const GOALS={first:'First AI PM job',switch:'Switch into AI product management',grow:'AI in current PM role',free:'Freelance / own product'};
  const LEVELS=['None','Basic','Intermediate','Expert'];const LV_ALIAS={new:0,none:0,basic:1,intermediate:2,strong:2,expert:3};
  const ST={must:'Must do',refresh:'Refresh',skip:'Skip'};

  function head(ws,cols){
    ws.columns=cols.map(c=>({header:c[0],key:c[1],width:c[2]}));
    const r=ws.getRow(1);r.height=22;
    r.eachCell(c=>{c.font={bold:true,color:{argb:'FFFFFFFF'}};c.fill={type:'pattern',pattern:'solid',fgColor:{argb:NAVY}};c.alignment={vertical:'middle'}});
    ws.views=[{state:'frozen',ySplit:1}];
  }
  function yesNo(ws,col,from,to){for(let i=from;i<=to;i++)ws.getCell(col+i).dataValidation={type:'list',allowBlank:false,formulae:['"Yes,No"'],showErrorMessage:true,errorTitle:'Yes or No',error:'Pick Yes or No'}}
  function doneFormat(ws,ref){ws.addConditionalFormatting({ref,rules:[{type:'cellIs',operator:'equal',formulae:['"Yes"'],style:{fill:{type:'pattern',pattern:'solid',bgColor:{argb:'FFE6F6EF'}},font:{color:{argb:GREEN},bold:true}}}]})}
  function statusFormat(ws,ref){ws.addConditionalFormatting({ref,rules:[
    {type:'containsText',operator:'containsText',text:'Ahead',style:{fill:{type:'pattern',pattern:'solid',bgColor:{argb:'FFE6F6EF'}},font:{color:{argb:GREEN},bold:true}}},
    {type:'containsText',operator:'containsText',text:'Done',style:{fill:{type:'pattern',pattern:'solid',bgColor:{argb:'FFE6F6EF'}},font:{color:{argb:GREEN},bold:true}}},
    {type:'containsText',operator:'containsText',text:'Behind',style:{fill:{type:'pattern',pattern:'solid',bgColor:{argb:'FFFFEDE3'}},font:{color:{argb:'FFC2410C'},bold:true}}},
    {type:'containsText',operator:'containsText',text:'On track',style:{fill:{type:'pattern',pattern:'solid',bgColor:{argb:SOFT}},font:{color:{argb:'FF1D5FD6'},bold:true}}}]})}
  const pctFmt='0%';

  /* data = {version, prefs, profile, skills:{id:level}, skillNames:{id:name}, domainLabel,
     funds:[{id,name,gate,hours,st,done,doneOn,link}],
     missions:[{n,code,title,repo,items:[{key,step,task,done,doneOn}]}],
     blocks:[{label,start:Date,end:Date,hours,kind:'fund'|'mission',ref}] } */
  async function build(ExcelJS,data){
    const wb=new ExcelJS.Workbook();
    wb.creator='Codebasics Mission Map';wb.created=new Date();wb.calcProperties={fullCalcOnLoad:true};
    const P=data.prefs||{};
    const dash=wb.addWorksheet('Dashboard',{properties:{tabColor:{argb:BLUE}},views:[{showGridLines:false}]});
    const plan=wb.addWorksheet('Plan',{properties:{tabColor:{argb:'FF8B5CF6'}}});
    const wk=wb.addWorksheet('Weekly',{properties:{tabColor:{argb:'FF20C997'}}});
    const fund=wb.addWorksheet('Fundamentals',{properties:{tabColor:{argb:'FF94A3B8'}}});
    const mis=wb.addWorksheet('Missions',{properties:{tabColor:{argb:'FF10B981'}}});
    const sk=wb.addWorksheet('Skills',{properties:{tabColor:{argb:'FFF59E0B'}}});
    const prof=wb.addWorksheet('Profile',{properties:{tabColor:{argb:'FF64748B'}}});
    const help=wb.addWorksheet('Read Me',{views:[{showGridLines:false}]});

    /* Fundamentals */
    head(fund,[['ID','id',10],['Fundamental','name',40],['Camp','gate',10],['Hours','hours',9],['Plan status','st',13],['Done','done',9],['Done on','doneOn',13],['Link','link',50]]);
    data.funds.forEach(f=>fund.addRow({id:f.id,name:f.name,gate:f.gate,hours:f.hours,st:ST[f.st]||f.st,done:f.done?'Yes':'No',doneOn:f.doneOn||null,link:f.link?{text:f.link,hyperlink:f.link}:''}));
    const fN=data.funds.length+1;yesNo(fund,'F',2,fN);doneFormat(fund,'F2:F'+fN);fund.getColumn('doneOn').numFmt='dd mmm yyyy';
    fund.getColumn('id').font={color:{argb:GREY}};

    /* Missions */
    head(mis,[['Mission','m',9],['Item ID','key',10],['Step','step',9],['Task','task',70],['Done','done',9],['Done on','doneOn',13],['Mission kit','repo',55]]);
    data.missions.forEach(m=>m.items.forEach(it=>mis.addRow({m:m.code,key:it.key,step:it.step,task:it.task,done:it.done?'Yes':'No',doneOn:it.doneOn||null,repo:{text:m.repo,hyperlink:m.repo}})));
    const mN=mis.rowCount;yesNo(mis,'E',2,mN);doneFormat(mis,'E2:E'+mN);mis.getColumn('doneOn').numFmt='dd mmm yyyy';
    mis.getColumn('key').font={color:{argb:GREY}};mis.getColumn('task').alignment={wrapText:true,vertical:'top'};

    /* Plan with live formulas */
    head(plan,[['Block','label',30],['Starts','start',13],['Ends','end',13],['Hours','hours',9],['Progress','pct',11],['Expected by today','exp',17],['Status','status',14]]);
    data.blocks.forEach((b,i)=>{
      const r=i+2;
      const pctF=b.kind==='fund'
        ?`IFERROR(COUNTIFS(Fundamentals!C:C,${b.ref},Fundamentals!F:F,"Yes")/COUNTIFS(Fundamentals!C:C,${b.ref},Fundamentals!E:E,"<>Skip"),1)`
        :`IFERROR(COUNTIFS(Missions!A:A,"${b.ref}",Missions!E:E,"Yes")/COUNTIF(Missions!A:A,"${b.ref}"),0)`;
      plan.addRow({label:b.label,start:b.start,end:b.end,hours:b.hours,
        pct:{formula:pctF,result:b.pct||0},
        exp:{formula:`MAX(0,MIN(1,(TODAY()-B${r})/MAX(1,C${r}-B${r})))`,result:0},
        status:{formula:`IF(E${r}>=1,"Done",IF(TODAY()<B${r},IF(E${r}>0,"Ahead","Not started"),IF(E${r}+0.15<F${r},"Behind","On track")))`,result:'Not started'}});
    });
    const pN=plan.rowCount;['start','end'].forEach(k=>plan.getColumn(k).numFmt='dd mmm yyyy');['pct','exp'].forEach(k=>plan.getColumn(k).numFmt=pctFmt);
    statusFormat(plan,'G2:G'+pN);
    plan.addConditionalFormatting({ref:'E2:E'+pN,rules:[{type:'dataBar',minLength:0,maxLength:100,cfvo:[{type:'num',value:0},{type:'num',value:1}],color:{argb:'FF10B981'}}]});

    /* Weekly progress (planned vs done) */
    head(wk,[['Week','n',8],['Week starts','start',14],['Planned so far','planned',15],['Done this week','week',15],['Done so far','cum',13],['Gap','gap',9],['Status','status',13]]);
    (data.weeks||[]).forEach((w,i)=>{const r=i+2;
      wk.addRow({n:w.n,start:w.start,planned:w.planned,
        week:{formula:`COUNTIFS(Fundamentals!$G$2:$G$${fN},">="&B${r},Fundamentals!$G$2:$G$${fN},"<"&(B${r}+7))+COUNTIFS(Missions!$F$2:$F$${mN},">="&B${r},Missions!$F$2:$F$${mN},"<"&(B${r}+7))`,result:w.week||0},
        cum:{formula:`SUM($D$2:D${r})`,result:w.cum||0},
        gap:{formula:`E${r}-C${r}`,result:0},
        status:{formula:`IF(B${r}>TODAY(),"",IF(E${r}>=C${r},"On track","Behind"))`,result:''}});});
    const wN=wk.rowCount;wk.getColumn('start').numFmt='dd mmm yyyy';
    if(wN>1){wk.addConditionalFormatting({ref:'D2:D'+wN,rules:[{type:'dataBar',minLength:0,maxLength:100,cfvo:[{type:'num',value:0},{type:'max'}],color:{argb:'FF20C997'}}]});statusFormat(wk,'G2:G'+wN);}

    /* Skills */
    head(sk,[['Skill ID','id',12],['Skill','name',32],['Level','level',12]]);
    Object.keys(data.skillNames).forEach(id=>sk.addRow({id,name:data.skillNames[id],level:LEVELS[data.skills[id]||0]}));
    for(let i=2;i<=sk.rowCount;i++)sk.getCell('C'+i).dataValidation={type:'list',allowBlank:false,formulae:['"None,Basic,Intermediate,Expert"']};
    sk.getColumn('id').font={color:{argb:GREY}};

    /* Profile (key/value) */
    head(prof,[['Key','k',16],['Value','v',44],['What it means','d',40]]);
    [['map','AI Product Manager','Which Mission Map this tracker belongs to'],['name',P.name||'','Your name'],['stage',P.stage||'pm','Code: '+Object.keys(STAGES).join(' / ')],['goal',P.goal||'first','Code: '+Object.keys(GOALS).join(' / ')],
     ['hours',P.hours||12,'Hours per week'],['domain',P.domain||'retail','Mission domain code'],['start',P.start||'','Plan start date (YYYY-MM-DD)'],
     ['headline',(data.profile&&data.profile.headline)||'','From your LinkedIn PDF (optional)'],['years',(data.profile&&data.profile.years!=null)?data.profile.years:'','Years of experience (optional)'],
     ['version',data.version||'','Mission Map version'],['last_saved',new Date(),'Updated every time the page saves'],['target',P.target||'both','Target companies for DSA: product / both / startup']].forEach(r=>prof.addRow({k:r[0],v:r[1],d:r[2]}));
    prof.getCell('B12').numFmt='dd mmm yyyy hh:mm';prof.getColumn('k').font={color:{argb:GREY}};prof.getColumn('d').font={color:{argb:GREY},italic:true};

    /* Dashboard */
    dash.columns=[{width:3},{width:30},{width:18},{width:18},{width:18},{width:3}];
    dash.mergeCells('B2:E2');const t=dash.getCell('B2');t.value='AI Product Manager Mission Map · Tracker';t.font={bold:true,size:20,color:{argb:NAVY}};
    dash.mergeCells('B3:E3');dash.getCell('B3').value={formula:'IF(Profile!B3="","Your plan",Profile!B3&"\'s plan")&"  ·  "&Profile!B6&" hrs/week  ·  started "&TEXT(Plan!B2,"dd mmm yyyy")',result:(P.name?P.name+"'s plan":'Your plan')};dash.getCell('B3').font={size:12,color:{argb:GREY}};
    const tile=(cell,label,formula,result)=>{const c=dash.getCell(cell);c.value={formula,result};c.numFmt=pctFmt;c.font={bold:true,size:22,color:{argb:BLUE}};c.alignment={horizontal:'center'};
      const l=dash.getCell(cell.replace(/\d+/,m=>String(+m+1)));l.value=label;l.font={size:10,color:{argb:GREY}};l.alignment={horizontal:'center'};
      [c,l].forEach(x=>{x.fill={type:'pattern',pattern:'solid',fgColor:{argb:SOFT}}})};
    const FR=`Fundamentals!E2:E${fN}`,FD=`Fundamentals!F2:F${fN}`,MD=`Missions!E2:E${mN}`;
    const fTot=`COUNTIFS(${FR},"<>Skip")`,fDone=`COUNTIFS(${FD},"Yes",${FR},"<>Skip")`,mTot=`ROWS(${MD})`,mDone=`COUNTIF(${MD},"Yes")`;
    tile('B5','Overall progress',`IFERROR((${fDone}+${mDone})/(${fTot}+${mTot}),0)`,0);
    tile('C5','Fundamentals',`IFERROR(${fDone}/${fTot},0)`,0);
    tile('D5','Missions',`IFERROR(${mDone}/${mTot},0)`,0);
    tile('E5','Done this week',`COUNTIFS(${FD.replace('F2','G2').replace(':F',':G')},">="&(TODAY()-WEEKDAY(TODAY(),3)),${FD.replace('F2','G2').replace(':F',':G')},"<"&(TODAY()-WEEKDAY(TODAY(),3)+7))+COUNTIFS(Missions!F2:F${mN},">="&(TODAY()-WEEKDAY(TODAY(),3)),Missions!F2:F${mN},"<"&(TODAY()-WEEKDAY(TODAY(),3)+7))`,0);dash.getCell('E5').numFmt='0';
    dash.getCell('B8').value='Block';dash.getCell('C8').value='Progress';dash.getCell('D8').value='Ends';dash.getCell('E8').value='Status';
    ['B8','C8','D8','E8'].forEach(a=>{const c=dash.getCell(a);c.font={bold:true,color:{argb:'FFFFFFFF'}};c.fill={type:'pattern',pattern:'solid',fgColor:{argb:NAVY}}});
    data.blocks.forEach((b,i)=>{const r=9+i,s=i+2;
      dash.getCell('B'+r).value={formula:`Plan!A${s}`,result:b.label};
      dash.getCell('C'+r).value={formula:`Plan!E${s}`,result:0};dash.getCell('C'+r).numFmt=pctFmt;
      dash.getCell('D'+r).value={formula:`Plan!C${s}`,result:b.end};dash.getCell('D'+r).numFmt='dd mmm yyyy';
      dash.getCell('E'+r).value={formula:`Plan!G${s}`,result:'Not started'};
      ['B','C','D','E'].forEach(col=>dash.getCell(col+r).border={bottom:{style:'thin',color:{argb:LINE}}});});
    const last=8+data.blocks.length;
    dash.addConditionalFormatting({ref:`C9:C${last}`,rules:[{type:'dataBar',minLength:0,maxLength:100,cfvo:[{type:'num',value:0},{type:'num',value:1}],color:{argb:'FF10B981'}}]});
    statusFormat(dash,`E9:E${last}`);
    const n=last+2;dash.getCell('B'+n).value='Next up';dash.getCell('B'+n).font={bold:true,color:{argb:NAVY}};
    dash.mergeCells(`C${n}:E${n}`);dash.getCell('C'+n).value={formula:`IFERROR(INDEX(Missions!D:D,MATCH("No",Missions!E:E,0)),"All missions done. Time to apply!")`,result:''};dash.getCell('C'+n).alignment={wrapText:true};
    dash.getCell('B'+(n+2)).value='Tick tasks in the Mission Map page, or set Done = Yes in the Fundamentals and Missions sheets. Both stay in sync.';dash.getCell('B'+(n+2)).font={italic:true,size:10,color:{argb:GREY}};dash.getCell('B'+(n+2)).alignment={wrapText:true,vertical:'top'};dash.getRow(n+2).height=30;dash.mergeCells(`B${n+2}:E${n+2}`);

    /* Read Me */
    help.getColumn(2).width=100;
    [['How this tracker works',true],['This Excel file came with your AI Product Manager Mission Map page. It is your progress database. Keep both files together in OneDrive, Google Drive or Documents.'],[''],
     ['Connect it to the Mission Map page',true],['1. Open the AI Product Manager Mission Map page.'],['2. In the Tracker section, click "Connect my tracker" and pick this file (Chrome or Edge on a laptop).'],['3. Every tick you make is saved into this file automatically.'],['4. On Safari, Firefox or a phone: use "Download tracker" to save, and "Open tracker" to load it again.'],[''],
     ['Update it in Excel directly',true],['Set Done to Yes in the Fundamentals or Missions sheet. Next time you connect, the page picks it up.'],['Change your skill levels in the Skills sheet (None / Basic / Intermediate / Expert).'],[''],
     ['Please do not',true],['Rename the sheets or reorder the columns. The page reads them by position.'],[''],
     ['Privacy',true],['This file stays with you. Codebasics never sees it unless you share it.']].forEach((r,i)=>{const c=help.getCell('B'+(i+2));c.value=r[0];if(r[1])c.font={bold:true,size:13,color:{argb:NAVY}}});

    return wb;
  }

  /* Read a tracker workbook back into a plain object */
  async function read(ExcelJS,buffer){
    const wb=new ExcelJS.Workbook();await wb.xlsx.load(buffer);
    const need=['Fundamentals','Missions','Skills','Profile'];
    for(const n of need)if(!wb.getWorksheet(n))throw new Error('Not a Mission Map tracker (missing sheet '+n+')');
    const val=v=>{if(v&&typeof v==='object'){if(v.text!=null)return v.text;if(v.result!=null)return v.result;if(v instanceof Date)return v;if(v.richText)return v.richText.map(x=>x.text).join('')}return v};
    const out={prefs:{},profile:{},skills:{},progress:{}};
    wb.getWorksheet('Profile').eachRow((row,i)=>{if(i===1)return;const k=String(val(row.getCell(1).value)||'').trim();let v=val(row.getCell(2).value);if(!k)return;
      if(['name','stage','goal','domain','start','target'].includes(k)){if(v instanceof Date)v=v.toISOString().slice(0,10);out.prefs[k]=v==null?'':String(v)}
      if(k==='hours')out.prefs.hours=+v||12;if(k==='headline')out.profile.headline=v||'';if(k==='years'&&v!==''&&v!=null)out.profile.years=+v;if(k==='map')out.map=v;});
    wb.getWorksheet('Skills').eachRow((row,i)=>{if(i===1)return;const id=val(row.getCell(1).value);const l=LV_ALIAS[String(val(row.getCell(3).value)||'None').trim().toLowerCase()];if(id)out.skills[id]=l==null?0:l});
    const when=v=>{v=val(v);return v instanceof Date?v.getTime():(v?Date.parse(v)||Date.now():Date.now())};
    wb.getWorksheet('Fundamentals').eachRow((row,i)=>{if(i===1)return;const id=val(row.getCell(1).value);if(id&&String(val(row.getCell(6).value)).trim().toLowerCase()==='yes')out.progress['f:'+id]=when(row.getCell(7).value)});
    wb.getWorksheet('Missions').eachRow((row,i)=>{if(i===1)return;const k=val(row.getCell(2).value);if(k&&String(val(row.getCell(5).value)).trim().toLowerCase()==='yes')out.progress[k]=when(row.getCell(6).value)});
    out.blank=!out.prefs.name&&Object.keys(out.progress).length===0;
    return out;
  }
  return {build,read,STEP};
})();
if(typeof module!=='undefined')module.exports=TRACKER;
