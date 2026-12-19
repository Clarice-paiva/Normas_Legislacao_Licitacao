// Renderiza uma página e imprime o texto visível e os links (para páginas com conteúdo carregado por script).
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36' });
  await p.goto(process.argv[2], { waitUntil: 'networkidle', timeout: 90000 });
  await p.waitForTimeout(4000);
  console.log(await p.evaluate(() => document.body.innerText));
  const links = await p.$$eval('a', as => as.map(a => (a.innerText || '').trim().replace(/\s+/g, ' ') + ' | ' + a.href));
  console.log('=====LINKS=====\n' + links.join('\n'));
  await b.close();
})();
