// renders the basemap once with MapLibre; writes base.png and the route in pixel coords (px.json)
const puppeteer=require(require.resolve('puppeteer-core',{paths:[process.cwd()]})),fs=require('fs'),{execFile}=require('child_process');
const chrome=process.env.CHROME||require('child_process').execSync('ls -d /opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell | tail -1').toString().trim();
const coords=JSON.parse(fs.readFileSync('route.json')).routes[0].geometry.coordinates;
(async()=>{
 const b=await puppeteer.launch({executablePath:chrome,args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--no-sandbox']});
 const p=await b.newPage();await p.setViewport({width:900,height:700});
 await p.setRequestInterception(true);
 p.on('request',r=>{const u=r.url();if(!u.startsWith('https://tiles.openfreemap.org/'))return r.continue();
  // fetched by curl so the proxy CA is verified
  execFile('curl',['-sf','--compressed','-m','60',u],{encoding:'buffer',maxBuffer:5e7},(e,o)=>e?r.abort():r.respond({status:200,headers:{'access-control-allow-origin':'*'},contentType:u.endsWith('.png')?'image/png':u.includes('/styles/')||u.endsWith('.json')||u.endsWith('/planet')?'application/json':'application/x-protobuf',body:o}));});
 p.on('pageerror',e=>console.log(e.message));
 await p.setContent('<div id="m" style="width:900px;height:700px"></div><style>body{margin:0}</style>');
 await p.addStyleTag({path:'node_modules/maplibre-gl/dist/maplibre-gl.css'});
 await p.addScriptTag({path:'node_modules/maplibre-gl/dist/maplibre-gl.js'});
 const px=await p.evaluate(c=>new Promise(res=>{
  const xs=c.map(x=>x[0]),ys=c.map(x=>x[1]);
  const m=new maplibregl.Map({container:'m',style:'https://tiles.openfreemap.org/styles/liberty',attributionControl:false,preserveDrawingBuffer:true,fadeDuration:0,
   bounds:[[Math.min(...xs),Math.min(...ys)],[Math.max(...xs),Math.max(...ys)]],fitBoundsOptions:{padding:70}});
  m.once('idle',()=>res(c.map(x=>{const q=m.project(x);return[q.x,q.y]})));
 }),coords);
 await p.screenshot({path:'base.png'});fs.writeFileSync('px.json',JSON.stringify(px));await b.close();
})();
