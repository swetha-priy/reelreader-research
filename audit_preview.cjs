// Run the same JavaScript functions as the website.
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const read = name => fs.readFileSync(path.join(__dirname,name),'utf8');
const classify = vm.runInNewContext(read('web/languages.js') + '\n' + read('web/preview.js') +
  '\n((text, lang) => (lang === "en" ? preview(text) : nativePreview(text, lang))[0])');
const rows = ['# Browser preview challenge results', '', 'Each pair has one positive and one negative review. A pair passes only when both labels match. Mixed and Unclear count as misses.', '', '| Language | Pairs passed | Individual labels correct |', '|---|---:|---:|'];
const detail = [];
for (const [lang,pairs] of Object.entries(JSON.parse(read('probes.json')))) {
  let correct=0, passed=0;
  for (const [positive,negative] of pairs) {
    const p=classify(positive,lang), n=classify(negative,lang);
    correct+=Number(p==='Positive')+Number(n==='Negative');
    passed+=Number(p==='Positive' && n==='Negative');
    detail.push([lang,positive,p,negative,n]);
  }
  rows.push('| '+[lang,passed+'/'+pairs.length,correct+'/'+(2*pairs.length)].join(' | ')+' |');
}
rows.push('', 'These hand-authored probes diagnose specific phrases. They do not estimate accuracy on naturally occurring reviews.', '', '| Language | Positive input | Prediction | Negative input | Prediction |','|---|---|---|---|---|',...detail.map(row=>'| '+row.join(' | ')+' |'));
fs.writeFileSync(path.join(__dirname,'Preview_Audit.md'),rows.join('\n')+'\n');
