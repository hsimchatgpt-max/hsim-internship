const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + process.cwd() + '/posting_calendar.html');
  await p.pdf({ path: 'HSIM_Chandigarh_Posting_Calendar.pdf', format: 'A4', landscape: true, printBackground: true, margin: {top:'10mm',bottom:'10mm',left:'10mm',right:'10mm'} });
  await b.close(); })();
