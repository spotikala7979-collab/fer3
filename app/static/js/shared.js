function showToast(msg) {
  const el = document.getElementById('copyToast');
  if (!el) return;
  el.textContent = msg; el.style.display = 'block';
  clearTimeout(el._t);
  el._t = setTimeout(() => { el.style.display = 'none'; }, 2000);
}

function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text).catch(()=>{});
  }
  const ta = document.createElement('textarea');
  ta.value = text;
  ta.style.position = 'fixed';
  ta.style.opacity = '0';
  document.body.appendChild(ta);
  ta.focus();
  ta.select();
  try { document.execCommand('copy'); } catch {}
  document.body.removeChild(ta);
}

function openCoin(symbol) {
  const copySymbol = String(symbol || '').trim().toUpperCase();
  const pair = copySymbol
    .replace(/^BINANCE:/, '')
    .replace(/\.P$/, '')
    .replace(/[^A-Z0-9]/g, '');
  const futuresSymbol = pair.endsWith('USDT') ? pair : `${pair}USDT`;

  copyText(futuresSymbol);
  showToast(futuresSymbol + ' kopyalandı');
  window.open(`https://www.tradingview.com/chart/rsEEPbkd/?symbol=BINANCE%3A${futuresSymbol}.P`,'_blank');
  setTimeout(()=>window.open(`https://www.coinglass.com/tv/Binance_${futuresSymbol}`,'_blank'),200);
}

function formatPercent(val, d=2) {
  const n = parseFloat(val);
  if (isNaN(n)) return '<span style="color:var(--m)">—</span>';
  const s = (n>=0?'+':'')+n.toFixed(d)+'%';
  const c = n>0?'var(--g)':n<0?'var(--r)':'var(--m)';
  return `<span style="color:${c};font-weight:700">${s}</span>`;
}

function setLiveStatus(live) {
  const dot = document.getElementById('liveDot');
  const val = document.getElementById('statusVal');
  if (dot) { dot.className = 'ldot' + (live?'':' offline'); }
  if (val) { val.textContent = live?'LIVE':'OFFLINE'; val.style.color = live?'var(--g)':'var(--r)'; }
}
