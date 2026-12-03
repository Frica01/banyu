// Login-only APK adapter. No game state, engine, WebSocket or storage access.
export function setupApkDownload(androidShell){
 const $=selector=>document.querySelector(selector);
 // The native shell already has its own verified updater; only the browser offers a download.
 const apkDownload=$('#androidDownload');
 if(apkDownload){
  apkDownload.hidden=androidShell;
  if(!androidShell){
   const dialog=$('#androidDownloadDialog'),link=$('#androidDownloadLink'),status=$('#androidDownloadStatus'),retry=$('#androidDownloadRetry');
   let generation=0,active=null;
   const reset=()=>{++generation;active?.abort();active=null;link.hidden=true;retry.hidden=true;};
   async function checkInstaller(){
    reset();const ticket=generation,controller=new AbortController();active=controller;
    status.textContent='正在检查安装包…';status.dataset.state='checking';
    const timer=setTimeout(()=>controller.abort(),8000);
    try{
     // Resolve from the public game entry, not the origin root or JS asset URL.
     // Nginx may serve /banyu, /banyu/ or /banyu/index.html.
     const base=new URL(location.href);
     base.search='';base.hash='';
     base.pathname=base.pathname.replace(/\/index\.html$/,'/');
     if(!base.pathname.endsWith('/'))base.pathname+='/';
     const url=new URL('downloads/BANYU.apk',base);
     if(url.origin!==location.origin)throw Error('下载地址异常');
     // Explicit HEAD is observable in DevTools; redirects are not treated as a local APK.
     const response=await fetch(url,{method:'HEAD',cache:'no-store',redirect:'manual',credentials:'omit',signal:controller.signal});
     if(ticket!==generation||!dialog.open)return;
     if(response.type==='opaqueredirect'||(response.status>=300&&response.status<400))throw Error('服务器下载发生跳转');
     if(response.status===404)throw Error('服务器未找到安装包（HTTP 404）');
     if(!response.ok)throw Error('服务器返回 HTTP '+response.status);
     const type=(response.headers.get('content-type')||'').split(';')[0].trim().toLowerCase();
     const rawSize=response.headers.get('content-length')||'',size=Number(rawSize);
     if(type!=='application/vnd.android.package-archive')throw Error('返回的不是 APK 文件（Content-Type 异常）');
     if(!/^\d+$/.test(rawSize)||!Number.isSafeInteger(size)||size<=0)throw Error('安装包大小异常（Content-Length）');
     status.textContent='安装包已就绪 · '+(size/1048576).toFixed(2)+' MB';
     // HEAD and browser download must use exactly the same URL.
     link.href=url.href;
     status.dataset.state='ready';link.hidden=false;
    }catch(error){
     if(ticket!==generation||!dialog.open)return;
     const reason=controller.signal.aborted?'检查超时（8 秒）':error instanceof TypeError?'网络请求失败':error.message;
     status.textContent=reason+'，请重试或使用备用下载。';
     status.dataset.state='error';retry.hidden=false;
    }finally{clearTimeout(timer);if(active===controller)active=null;}
   }
   apkDownload.addEventListener('click',()=>{if(dialog.open)return;dialog.showModal();void checkInstaller();});
   retry.addEventListener('click',()=>{if(dialog.open)void checkInstaller();});
   dialog.addEventListener('close',()=>{if(!dialog.open)reset();});
  }
 }
}
