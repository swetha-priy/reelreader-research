const $ = id => document.getElementById(id);
const input = $('review');
let generation = 0;
const picker = $('language');
let localModel = false;
function activeLanguage(){return reviewLanguage(picker.value,input.value);}
function updateMode(){
  const lang = activeLanguage();
  $('mode').textContent = 'Analysis mode · ' + (localModel && lang==='en' ? 'Trained Keras LSTM' : 'Word-based preview');
  input.lang = lang;
  input.placeholder = !input.value && picker.value==='auto' ? 'Try “Cinema chala bagundi” or “Film acchi nahi thi”…' : languages[lang].placeholder;
  $('languageHint').textContent = !input.value && picker.value==='auto' ? 'English, Telugu or Hindi · English letters welcome' : languages[lang].name + ' movie review';
}
picker.addEventListener('change', changed);
function changed(){updateMode();generation++;$('count').textContent=input.value.length.toLocaleString()+' / 5,000';$('verdict').textContent='Awaiting review';$('detail').textContent='Analyze a review to see its sentiment.';}
input.addEventListener('input',changed);
document.querySelectorAll('[data-example]').forEach(b=>b.onclick=()=>{input.value=languages[activeLanguage()].examples[b.dataset.example];changed();input.focus()});
$('info').onclick=()=>$('notes').showModal();$('close').onclick=()=>$('notes').close();

const ready=window.parent !== window ? Promise.resolve() : fetch('/api/status').then(r=>r.json()).then(s=>{localModel=s.model===true;updateMode();}).catch(()=>{});
$('form').onsubmit=async e=>{e.preventDefault();const text=input.value.trim();if(!text){input.focus();$('detail').textContent='Enter a review or choose a sample.';return;}const id=++generation;await ready;let result;
const lang=activeLanguage();try{if(localModel && lang==='en'){const r=await fetch('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});if(!r.ok)throw Error();const s=await r.json();result=[s.score>=0.5?'Positive':'Negative','Positive sentiment score: '+s.score.toFixed(3)];}else result=lang==='en'?preview(text):nativePreview(text,lang);}catch{result=['Analysis unavailable','Check the local model server and try again.'];}
if(id===generation){$('verdict').textContent=result[0];$('detail').textContent=result[1];}};
