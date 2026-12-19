// Renderiza uma página com Chromium e lista os links (texto | href) depois do carregamento dinâmico.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36' });
  await p.goto(process.argv[2], { waitUntil: 'networkidle', timeout: 60000 });
  await p.waitForTimeout(3000);
  const links = await p.$$eval('a', as => as.map(a => (a.innerText || '').trim().replace(/\s+/g, ' ') + ' | ' + a.href));
  console.log(links.join('\n'));
  await b.close();
})();
