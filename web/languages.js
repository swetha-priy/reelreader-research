const languages = {
  en: {
    name: 'English', placeholder: 'Write or paste a movie review here…',
    examples: ['The performances were terrific. I loved the warm, funny dialogue and the beautiful ending.', 'The plot was boring, the pacing was awful, and the ending was disappointing.', 'I loved the acting but hated the ending.']
  },
  te: {
    name: 'Telugu', placeholder: 'మీ సినిమా సమీక్షను ఇక్కడ రాయండి…',
    examples: ['నటన అద్భుతంగా ఉంది. సినిమా నాకు చాలా నచ్చింది!', 'కథ బోరింగ్‌గా ఉంది. ముగింపు నచ్చలేదు.', 'పాటలు బాగున్నాయి కానీ కథ నచ్చలేదు.'],
    positive: ['బాగుంది', 'బావుంది', 'బాగున్నాయి', 'బాగున్నాడు', 'బాగున్నారు', 'బాగున్నది', 'నచ్చింది', 'నచ్చాయి', 'నచ్చిందని', 'అద్భుతం', 'అద్భుతంగా', 'అద్భుతమైన', 'గొప్ప', 'మంచి', 'చక్కగా', 'చాలా బాగుంది', 'సూపర్', 'బోరింగ్ కాదు'],
    negative: ['బాగాలేదు', 'బాగోలేదు', 'బాగో లేదు', 'బాగా లేదు', 'నచ్చలేదు', 'నచ్చ లేదు', 'చెత్త', 'చెడ్డ', 'నిరాశ', 'నిరాశపరిచింది', 'బోరింగ్', 'బోరింగ్‌గా', 'విసుగ్గా', 'దారుణం', 'దారుణంగా', 'అద్భుతంగా లేదు', 'గొప్పగా లేదు', 'మంచిది కాదు']
  },
  hi: {
    name: 'Hindi', placeholder: 'अपनी फ़िल्म समीक्षा यहाँ लिखें…',
    examples: ['अभिनय शानदार था। मुझे कहानी बहुत पसंद आई।', 'कहानी उबाऊ थी और अंत निराशाजनक था।', 'अभिनय शानदार था लेकिन कहानी उबाऊ थी।'],
    positive: ['अच्छा','अच्छी','अच्छे','शानदार','बेहतरीन','मज़ेदार','मजेदार','बढ़िया','कमाल','लाजवाब','पसंद','खूबसूरत','बुरा नहीं','बुरी नहीं','उबाऊ नहीं'],
    negative: ['खराब','बेकार','घटिया','बुरा','बुरी','बुरे','उबाऊ','निराशाजनक','पसंद नहीं','नहीं पसंद','अच्छा नहीं','अच्छी नहीं','अच्छे नहीं','अच्छी नहीं लगी','मज़ा नहीं','निराश']
  }
};
const roman = {
  'te-Latn': {
    name: 'Telugu (English letters)', placeholder: 'Cinema ela undi? Example: Ee cinema chala bagundi.',
    examples: ['Ee cinema chala bagundi. Acting nachindi!', 'Naaku ee cinema nachaledu.', 'Acting bagundi kani ending nachaledu.'],
    markers: 'ee naaku naku chala chaala undi undhi ledu ledhu kadu kaadu kaani kani antha assalu katha cinemaaki',
    positive: ['bagundi','baagundi','bagundhi','baagundhi','bavundi','baavundi','bagunnayi','bagunnai','baga undi','baaga undi','baaga undhi','nachindi','nacchindi','nachindhi','nachchindi','nachayi','nachchayi','manchi','adbhutam','adbutham','adirindi','adhirindi','super ga undi','boring kaadu','boring kadu'],
    negative: ['bagaledu','baagaledu','bagaledhu','bagoledu','baagoledu','bagodhu','baaga ledu','baga ledu','baledu','baaledu','baledhu','nachaledu','nachaledhu','nacchaledu','nachchaledu','nachala','nachaled','chetta','chettha','darunam','daarunam','worst ga undi','boring ga undi','antha goppaga ledu','manchi cinema kaadu','manchi cinema kadu','good kaadu','good kadu']
  },
  'hi-Latn': {
    name: 'Hindi (English letters)', placeholder: 'Film kaisi lagi? Example: Mujhe film bahut acchi lagi.',
    examples: ['Mujhe film bahut acchi lagi!', 'Film acchi nahi thi.', 'Acting shandaar thi lekin kahani bekar thi.'],
    markers: 'mujhe muje bahut bohot bahot bohut thi tha hai hain nahi nahin nhi lagi laga kahani lekin bilkul maza mazaa',
    positive: ['accha','achha','acha','acchi','achhi','achi','acchhi','achhe','acche','pasand','shandaar','shaandaar','behtareen','badhiya','badia','badiya','mazedaar','zabardast','kamaal','kamal','lajawab','maza aaya','maza aya','kharaab nahi','bekar nahi','buri nahi','bura nahi'],
    negative: ['bekar','bekaar','kharab','kharaab','ghatiya','bakwas','bakwaas','bura','buri','ubau','nirashajanak','maza nahi aaya','maza nhi aya','nahi pasand','nahi achhi','nahi acchi','nahi acha']
  }
};
for (const [tag, data] of Object.entries(roman)) {
  if (tag === 'hi-Latn') {
    for (const word of ['accha','achha','acha','acchi','achhi','achi','acchhi','pasand','badhiya','good']) {
      for (const no of ['nahi','nahin','nhi']) data.negative.push(word+' '+no);
    }
  }
  // Match language-specific vocabulary before adding shared English sentiment.
  data.signals = new Set([data.markers, ...data.positive, ...data.negative].join(' ').split(' '));
  for (const word of ['film','cinema','acting','story','ending','super','boring','worst','good'])
    data.signals.delete(word);
  data.positive.push('good','excellent','great','super','amazing','loved','beautiful','wonderful','fantastic','brilliant','not bad');
  data.negative.push('bad','boring','worst','awful','terrible','poor','disappointing','not good');
  languages[tag] = data;
}
function reviewLanguage(selection, text) {
  const te = /\p{Script=Telugu}/u.test(text);
  const hi = /\p{Script=Devanagari}/u.test(text);
  if (selection === 'te' && text.trim() && !te) return 'te-Latn';
  if (selection === 'hi' && text.trim() && !hi) return 'hi-Latn';
  if (selection !== 'auto') return selection;
  if (te) return 'te';
  if (hi) return 'hi';
  const words = new Set(tokens(text));
  let best = 'en', highest = 0;
  for (const [tag, data] of Object.entries(roman)) {
    const hits = [...words].filter(word => data.signals.has(word)).length;
    if (hits > highest) { best = tag; highest = hits; }
  }
  return best;
}
function tokens(text) {
  return text.toLowerCase().normalize('NFC').replace(/[\u200c\u200d]/g, '').match(/[\p{L}\p{M}]+|[^\s]/gu) || [];
}
function nativePreview(text, lang) {
  const data = languages[lang];
  const phrases = [...data.positive.map(p => [tokens(p), 1]), ...data.negative.map(p => [tokens(p), -1])]
    .sort((a, b) => b[0].length - a[0].length);
  const words = tokens(text);
  let score = 0, matches = 0;
  for (let i = 0; i < words.length; i++) {
    const hit = phrases.find(([phrase]) => phrase.every((word, j) => words[i + j] === word));
    if (hit) { score += hit[1]; matches++; i += hit[0].length - 1; }
  }
  return [score > 0 ? 'Positive' : score < 0 ? 'Negative' : matches ? 'Mixed' : 'Unclear',
    matches ? 'Based on sentiment words in this '+data.name+' review.' : 'No recognized '+data.name+' sentiment words found.'];
}
