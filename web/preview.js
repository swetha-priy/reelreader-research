const pos = new Set('excellent terrific love loved wonderful moving beautiful great fantastic brilliant good enjoyed enjoyable fun funny warm amazing compelling masterpiece superb favorite best stellar'.split(' '));
const neg = new Set('terrible awful hate hated boring dull disappointing disappointed bad poor dreadful worst weak horrible slow tedious waste forgettable painful'.split(' '));
function preview(text) {
  let score = 0, matches = 0, negate = 0;
  for (const token of text.toLowerCase().replaceAll('’', "'").match(/[a-z']+|[.,;!?]/g) || []) {
    if (/^(not|no|never|hardly)$/.test(token) || token.endsWith("n't")) { negate = 3; continue; }
    if (/^[.,;!?]$/.test(token) || token === 'but') { negate = 0; continue; }
    const value = Number(pos.has(token)) - Number(neg.has(token));
    if (value) { matches++; score += value * (negate ? -1 : 1); }
    if (negate) negate--;
  }
  return [score > 0 ? 'Positive' : score < 0 ? 'Negative' : matches ? 'Mixed' : 'Unclear', matches ? 'Based on sentiment words in this review.' : 'No recognized sentiment words found.'];
}
