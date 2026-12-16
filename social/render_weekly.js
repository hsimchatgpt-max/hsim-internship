const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + process.cwd() + '/weekly_calendar.html');
  await p.pdf({ path: 'HSIM_Chandigarh_Weekly_Calendar.pdf', format: 'A4', printBackground: true, margin: {top:'12mm',bottom:'12mm',left:'12mm',right:'12mm'} });
  await b.close(); })();
