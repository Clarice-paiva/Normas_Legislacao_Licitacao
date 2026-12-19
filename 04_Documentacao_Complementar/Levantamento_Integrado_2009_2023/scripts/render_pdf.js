// Gera PDF documental de páginas oficiais em HTML (cópia derivada, não é PDF original publicado).
// Uso: node render_pdf.js lista.tsv   (cada linha: URL<TAB>caminho_saida.pdf)
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const lines = fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(Boolean);
  const b = await chromium.launch();
  const ctx = await b.newContext({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36' });
  for (const line of lines) {
    const [url, out] = line.split('\t');
    if (fs.existsSync(out)) { console.log('skip', out); continue; }
    const p = await ctx.newPage();
    try {
      const r = await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
      await p.waitForTimeout(1500);
      const stamp = new Date().toISOString().slice(0, 10);
      await p.pdf({ path: out, format: 'A4', printBackground: false, displayHeaderFooter: true,
        headerTemplate: `<div style="font-size:7px;width:100%;padding-left:20px">Cópia documental gerada a partir de página oficial em HTML (não é PDF original publicado). Fonte: ${url.replace(/&/g,'&amp;').replace(/</g,'&lt;')} — acesso em ${stamp}</div>`,
        footerTemplate: '<div style="font-size:7px;width:100%;text-align:center"><span class="pageNumber"></span>/<span class="totalPages"></span></div>',
        margin: { top: '40px', bottom: '30px', left: '20px', right: '20px' } });
      console.log(r.status(), out);
    } catch (e) { console.log('ERRO', url, e.message.slice(0, 100)); }
    await p.close();
  }
  await b.close();
})();
