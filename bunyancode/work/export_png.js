const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
(async () => {
  const b = await chromium.launch(); const dir='logo';
  const jobs=[];
  for (const f of fs.readdirSync(dir).filter(f=>f.endsWith('.svg'))) {
    const base=f.replace('.svg',''); const W = f.includes('appicon')?1024: f.includes('mark')?2000:4000;
    jobs.push([f, `${dir}/png/${base}.png`, W]);
  }
  for (const s of [16,32,48,64,180,192,512]) jobs.push(['bunyancode-appicon-light.svg', `${dir}/favicon/icon-${s}.png`, s]);
  jobs.push(['bunyancode-mark-color.svg', `${dir}/favicon/favicon-mark-512.png`, 512]);
  for (const [f,out,W] of jobs) {
    const svg=fs.readFileSync(`${dir}/${f}`,'utf8'); const m=svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/); const w=+m[1],h=+m[2];
    const p=await b.newPage({viewport:{width:Math.ceil(w),height:Math.ceil(h)},deviceScaleFactor:W/w});
    await p.goto('file://'+path.resolve(dir,f)); await p.screenshot({path:out,omitBackground:true,clip:{x:0,y:0,width:w,height:h}}); await p.close();
  }
  await b.close(); console.log(jobs.length);
})();
