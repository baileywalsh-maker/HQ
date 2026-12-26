// Live check with a throwaway room: two devices, one message, how long it took, and the words box.
const base = process.argv[2].replace(/\/$/, ''), room = [...crypto.getRandomValues(new Uint8Array(32))].map(b => b.toString(16).padStart(2, '0')).join('');
const open = () => new Promise((ok, no) => { const w = new WebSocket(base.replace(/^http/, 'ws') + '/room/' + room); w.onopen = () => ok(w); w.onerror = () => no(new Error('no connection')); });
try{
  const a = await open(), b = await open(), t = Date.now();
  const got = await new Promise((ok, no) => { b.onmessage = e => { if(e.data === 'hello') ok(Date.now() - t); }; a.send('hello'); setTimeout(() => no(new Error('message never came')), 8000); });
  console.log('message between two devices: ok, ' + got + ' ms');
  const pong = await new Promise(ok => { a.onmessage = e => { if(e.data === 'pong') ok('ok'); }; a.send('ping'); setTimeout(() => ok('none'), 5000); }); console.log('ping: ' + pong);
  await fetch(base + '/words/' + room, {method: 'POST', body: JSON.stringify({d: 'x'})}); console.log('words box: ' + ((await (await fetch(base + '/words/' + room)).json()).d === 'x' ? 'ok' : 'FAILED'));
  a.close(); b.close(); setTimeout(() => process.exit(0), 300);
}catch(e){ console.log('FAILED: ' + e.message); process.exit(0); }
