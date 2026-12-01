const fs = require('fs');
const vm = require('vm');
const root = require('path').resolve(__dirname, '../dist') + '/';
const dataContext = {window:{}};
vm.runInNewContext(fs.readFileSync(root+'data.js','utf8'),dataContext);
const data = dataContext.window.ATLAS_DATA;
const pages = ['home','atlas','overview/tao','overview/buddhist','overview/folk','overview/myth','temples','coverage','halls','texts','learn','sources','saved','identify',...data.deities.flatMap(x=>['deity/'+x.id,'relations/'+x.id]),...data.temples.map(x=>'temple/'+x.id),...data.articles.map(x=>'article/'+x.id)];
for(const narrow of [false,true]) {
  for(const page of pages) {
    const elements = new Map();
    function element(selector) {
      if(!elements.has(selector)) elements.set(selector,{innerHTML:'',textContent:'',value:'',dataset:{},open:false,listeners:{},classList:{add(){},remove(){},toggle(){}},addEventListener(name,handler){this.listeners[name]=handler;},setAttribute(){},appendChild(){},focus(){},close(){this.open=false;}});
      return elements.get(selector);
    }
    const context = {
      window:{ATLAS_DATA:data,matchMedia:()=>({matches:narrow}),scrollTo(){},addEventListener(){}},
      document:{querySelector:element,querySelectorAll:()=>[],createElement:()=>element('created'),addEventListener(){},title:''},
      location:{hash:'#'+page,href:'https://example.test/#'+page},
      localStorage:{getItem:()=>null},setTimeout,clearTimeout,navigator:{},console
    };
    vm.runInNewContext(fs.readFileSync(root+'app.js','utf8'),context,{timeout:2000});
    const html=element('#main').innerHTML;
    if(!html || html.includes('undefined') || html.includes('NaN')) throw new Error('Invalid rendered output '+page+' narrow='+narrow);
    for(const match of html.matchAll(/src="assets\/([^"]+)"/g)) if(!fs.existsSync(root+'assets/'+match[1])) throw new Error('Missing image '+match[1]);
    if(page==='coverage') {
      const input=element('#coverage-search');
      input.listeners.input({target:{value:'国清'}});
      let results=element('#coverage-results').innerHTML;
      if(!results.includes('天台国清寺') || results.includes('当阳玉泉寺')) throw new Error('Guoqing search failed');
      input.listeners.input({target:{value:'玉泉寺'}});
      results=element('#coverage-results').innerHTML;
      if(!results.includes('当阳玉泉寺') || results.includes('天台国清寺')) throw new Error('Yuquan search failed');
    }
  }
}
const sourceIds=new Set(data.sources.map(x=>x.id)), deityIds=new Set(data.deities.map(x=>x.id)), templeIds=new Set(data.temples.map(x=>x.id));
if(templeIds.size!==data.temples.length) throw new Error('Duplicate temple ID');
for(const temple of data.temples) {
 if(!temple.sources.length || !temple.sources.every(id=>sourceIds.has(id))) throw new Error('Invalid sources '+temple.id);
 if(!temple.deities.every(id=>deityIds.has(id))) throw new Error('Invalid deity '+temple.id);
}
if(data.templeBaseline.records.length!==163 || new Set(data.templeBaseline.records.map(x=>x.id)).size!==163) throw new Error('Invalid historical checklist');
for(const row of data.templeBaseline.records) if(row.templeId && !templeIds.has(row.templeId)) throw new Error('Invalid checklist link '+row.name);
console.log('Rendered '+pages.length+' routes at both layout breakpoints without data or template errors.');
