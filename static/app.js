const $ = (id) => document.getElementById(id);
const fmt = (v) => v === null || v === undefined ? '—' : String(v);

async function loadSymbols() {
  const select = $('symbol');
  try {
    const response = await fetch('/api/symbols', {cache: 'no-store'});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'MT5 unavailable');
    select.replaceChildren();
    for (const symbol of data.symbols || []) {
      const option = document.createElement('option');
      option.value = symbol;
      option.textContent = symbol;
      select.append(option);
    }
    if (!select.options.length) throw new Error('No broker symbols are available.');
    $('message').textContent = 'Pair loaded. Press GET SIGNAL.';
  } catch (error) {
    select.replaceChildren(new Option('MT5 not connected', ''));
    $('message').textContent = error.message;
  }
}

async function getSignal() {
  const symbol = $('symbol').value;
  if (!symbol) {
    $('message').textContent = 'Connect MT5 and select a pair first.';
    return;
  }
  $('get-signal').disabled = true;
  $('message').textContent = 'Checking latest completed M1 candles…';
  try {
    const response = await fetch('/api/one-minute-signal', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      cache: 'no-store',
      body: JSON.stringify({symbol})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Signal request failed');
    $('signal').textContent = data.signal;
    $('signal').className = 'signal ' + data.signal.toLowerCase();
    $('entry').textContent = fmt(data.entry);
    $('sl').textContent = fmt(data.sl);
    $('tp').textContent = fmt(data.tp);
    $('message').textContent = data.signal === 'WAIT'
      ? 'No clear M1 setup. Levels are withheld until conditions align.'
      : `${data.symbol} · ${data.timeframe} · Signal only`;
  } catch (error) {
    $('signal').textContent = 'WAIT';
    $('signal').className = 'signal wait';
    $('entry').textContent = $('sl').textContent = $('tp').textContent = '—';
    $('message').textContent = error.message;
  } finally {
    $('get-signal').disabled = false;
  }
}

$('get-signal').addEventListener('click', getSignal);
loadSymbols();
