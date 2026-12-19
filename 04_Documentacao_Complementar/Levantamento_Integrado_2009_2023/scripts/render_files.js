// Renderiza uma página com Chromium e lista os arquivos para download com o texto do bloco em que aparecem.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36' });
  const out = [];
  for (const url of process.argv.slice(2)) {
    try {
      await p.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
      await p.waitForTimeout(1500);
      const r = await p.$$eval('a', as => as.filter(a => /\/files\//.test(a.href)).map(a => {
        let e = a, txt = '';
        for (let i = 0; i < 6 && e; i++) { e = e.parentElement; txt = (e && e.innerText || '').trim(); if (txt.length > 40) break; }
        return { href: a.href, bloco: txt.replace(/\s+/g, ' ').slice(0, 400) };
      }));
      out.push({ pagina: url, arquivos: r });
    } catch (err) { out.push({ pagina: url, erro: String(err).slice(0, 200) }); }
  }
  console.log(JSON.stringify(out, null, 1));
  await b.close();
})();
