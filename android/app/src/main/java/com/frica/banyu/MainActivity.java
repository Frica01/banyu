package com.frica.banyu;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.res.Configuration;
import android.graphics.Color;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.view.*;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputConnection;
import android.view.inputmethod.InputMethodManager;
import android.webkit.*;
import android.widget.*;
import android.window.OnBackInvokedCallback;
import android.window.OnBackInvokedDispatcher;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.graphics.Insets;

/** Online game shell: no JavascriptInterface, native privilege bridge or TLS bypass. */
public final class MainActivity extends Activity {
    private static final int BG=Color.rgb(24,53,45);
    private WebView web;
    private FrameLayout root;
    private LinearLayout panel;
    private TextView status;
    private Button retry;
    private static final String GAME=GameEntry.startUrl(BuildConfig.DEBUG);
    private boolean ready, busyBack, destroyed, imeVisible, loadFailed;
    private int generation;
    private int edgeLeft, edgeTop, edgeRight, edgeBottom;
    private String lastEdgeInput="";
    private AlertDialog nativeDialog;
    private OnBackInvokedCallback modernBack;
    private ApkUpdater updater;

    private boolean allowed(Uri u) {
        return u!=null&&GameEntry.allowed(u.toString(),BuildConfig.DEBUG);
    }
    private boolean current(){return web!=null&&allowed(Uri.parse(web.getUrl()==null?"":web.getUrl()));}
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        configureWindow();
        root=new FrameLayout(this);root.setBackgroundColor(BG);
        ViewCompat.setOnApplyWindowInsetsListener(root,(v,i)->{
            Insets cut=i.getInsets(WindowInsetsCompat.Type.displayCutout()),gest=i.getInsets(WindowInsetsCompat.Type.mandatorySystemGestures()),ime=i.getInsets(WindowInsetsCompat.Type.ime());
            boolean was=imeVisible;imeVisible=i.isVisible(WindowInsetsCompat.Type.ime());
            // Edge-to-edge WebView: only the IME temporarily reduces height. Controls receive safe insets separately.
            Insets bars=i.getInsets(WindowInsetsCompat.Type.systemBars());
            edgeLeft=Math.max(cut.left,Math.max(gest.left,bars.left));edgeTop=Math.max(cut.top,Math.max(gest.top,bars.top));
            edgeRight=Math.max(cut.right,Math.max(gest.right,bars.right));edgeBottom=Math.max(cut.bottom,Math.max(gest.bottom,bars.bottom));
            v.setPadding(0,0,0,imeVisible?ime.bottom:0);
            if(panel!=null)panel.setPadding(Math.max(20,edgeLeft),Math.max(12,edgeTop),Math.max(20,edgeRight),imeVisible?12:Math.max(12,edgeBottom));
            pushEdgeInsets();
            if(was&&!imeVisible){if(ready&&current())web.evaluateJavascript("document.activeElement?.blur()",null);v.post(this::immersive);}
            return i;
        });
        setContentView(root);
        web=new WebView(this){
            @Override public InputConnection onCreateInputConnection(EditorInfo info){
                InputConnection c=super.onCreateInputConnection(info);
                info.imeOptions|=EditorInfo.IME_FLAG_NO_EXTRACT_UI|EditorInfo.IME_FLAG_NO_FULLSCREEN;
                return c;
            }
        };
        web.setBackgroundColor(BG);
        WebSettings s=web.getSettings();
        s.setUserAgentString(s.getUserAgentString()+" BanyuAndroid/1");
        s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);s.setSupportMultipleWindows(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setMediaPlaybackRequiresUserGesture(true);s.setBuiltInZoomControls(false);s.setDisplayZoomControls(false);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web,false);
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest req){
                if(!req.isForMainFrame())return false;
                if(allowed(req.getUrl()))return false;
                Toast.makeText(MainActivity.this,"已阻止离开伴屿入口",Toast.LENGTH_SHORT).show();return true;
            }
            @Override public void onPageStarted(WebView v,String url,android.graphics.Bitmap icon){
                generation++;ready=false;loadFailed=false;lastEdgeInput="";
                if(!allowed(Uri.parse(url))){v.stopLoading();failLoad("已阻止非游戏页面");}
                else showPanel("正在前往伴屿…");
            }
            @Override public void onPageFinished(WebView v,String url){
                if(!allowed(Uri.parse(url))||loadFailed)return;
                checkReady(v,generation,0);
            }
            private void checkReady(WebView v,int g,int attempt){
                if(destroyed||loadFailed||g!=generation||!current())return;
                v.evaluateJavascript("typeof window.banyuAndroidBack==='function'",value->{
                    if(destroyed||loadFailed||g!=generation||!current())return;
                    if("true".equals(value)){ready=true;pushEdgeInsets();panel.setVisibility(View.GONE);immersive();root.requestApplyInsets();}
                    else if(attempt<20)v.postDelayed(()->checkReady(v,g,attempt+1),250);
                    else failLoad("游戏网页尚未支持 Android 外壳，或未完整加载。请稍后重试，或检查更新。");
                });
            }
            @Override public void onReceivedError(WebView v,WebResourceRequest req,WebResourceError err){if(req.isForMainFrame())failLoad("无法连接游戏服务器，请检查网络后重试。");}
            @Override public void onReceivedHttpError(WebView v,WebResourceRequest req,WebResourceResponse res){if(req.isForMainFrame())failLoad("游戏服务器返回错误 "+res.getStatusCode());}
            @Override public void onReceivedSslError(WebView v,SslErrorHandler h,SslError e){h.cancel();failLoad("HTTPS 证书验证失败，连接已停止。");}
            @Override public boolean onRenderProcessGone(WebView v,RenderProcessGoneDetail detail){root.removeView(v);v.destroy();web=null;finish();return true;}
        });
        root.addView(web,new FrameLayout.LayoutParams(-1,-1));
        web.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{if(r-l!=or-ol||b-t!=ob-ot)pushEdgeInsets();});
        panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setGravity(Gravity.CENTER);panel.setBackgroundColor(BG);panel.setPadding(20,12,20,12);
        ImageView logo=new ImageView(this);logo.setImageResource(R.drawable.ic_launcher);int dp=(int)(64*getResources().getDisplayMetrics().density);panel.addView(logo,new LinearLayout.LayoutParams(dp,dp));
        TextView title=new TextView(this);title.setText("伴屿 · 随身伴屿");title.setTextColor(0xfff9edd5);title.setTextSize(22);panel.addView(title);
        status=new TextView(this);status.setTextColor(Color.WHITE);status.setGravity(Gravity.CENTER);status.setTextSize(15);panel.addView(status);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);panel.addView(actions);
        retry=new Button(this);retry.setText("重新连接");retry.setOnClickListener(v->loadGame());actions.addView(retry);
        Button update=new Button(this);update.setText("检查更新");update.setOnClickListener(v->updater.check());actions.addView(update);
        root.addView(panel,new FrameLayout.LayoutParams(-1,-1));
        updater=new ApkUpdater(this);
        if(Build.VERSION.SDK_INT>=33){modernBack=this::gameBack;getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT,modernBack);}
        loadGame();immersive();root.requestApplyInsets();
    }
    private void configureWindow(){
        WindowCompat.setDecorFitsSystemWindows(getWindow(),false);
        WindowManager.LayoutParams lp=getWindow().getAttributes();
        if(Build.VERSION.SDK_INT>=30)lp.layoutInDisplayCutoutMode=WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS;
        else if(Build.VERSION.SDK_INT>=28)lp.layoutInDisplayCutoutMode=WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        getWindow().setAttributes(lp);getWindow().setStatusBarColor(Color.TRANSPARENT);getWindow().setNavigationBarColor(Color.TRANSPARENT);
        if(Build.VERSION.SDK_INT>=29){getWindow().setStatusBarContrastEnforced(false);getWindow().setNavigationBarContrastEnforced(false);}
    }
    private void pushEdgeInsets(){
        if(destroyed||!ready||!current()||web.getWidth()<=0||web.getHeight()<=0)return;
        int w=web.getWidth(),h=web.getHeight();
        String args=w+","+h+","+edgeLeft+","+edgeTop+","+edgeRight+","+(imeVisible?0:edgeBottom);
        if(args.equals(lastEdgeInput))return;
        lastEdgeInput=args;
        // Trusted origin only, one-way numeric styles; no native JS interface.
        web.evaluateJavascript("(function(w,h,l,t,r,b){requestAnimationFrame(()=>{const e=document.documentElement,k=innerWidth/w;if(!Number.isFinite(k)||k<=0)return;for(const [n,v,m] of [['left',l,w],['top',t,h],['right',r,w],['bottom',b,h]])e.style.setProperty('--banyu-native-'+n,Math.ceil(Math.max(0,Math.min(v,m/3))*k)+'px');e.dataset.banyuEdge='1';});})("+args+")",null);
    }
    private void immersive(){
        androidx.core.view.WindowInsetsControllerCompat c=WindowCompat.getInsetsController(getWindow(),getWindow().getDecorView());
        c.setSystemBarsBehavior(androidx.core.view.WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        if(!imeVisible)c.hide(WindowInsetsCompat.Type.systemBars());
    }
    private void showPanel(String message){if(status==null)return;status.setText(message);retry.setEnabled(true);panel.setVisibility(View.VISIBLE);}
    private void failLoad(String message){generation++;loadFailed=true;ready=false;showPanel(message);}
    private void loadGame(){
        ready=false;loadFailed=false;generation++;
        showPanel("正在前往伴屿…");web.loadUrl(GAME);
    }
    private void confirmExit(){
        if(destroyed||isFinishing()||nativeDialog!=null&&nativeDialog.isShowing())return;
        nativeDialog=new AlertDialog.Builder(this).setTitle("退出伴屿？").setMessage("存档保留在服务器，当前应用身份保留在本机。")
          .setNeutralButton("检查更新",(d,w)->root.post(()->updater.check()))
          .setNegativeButton("继续游戏",null).setPositiveButton("退出",(d,w)->finish()).create();
        nativeDialog.setOnDismissListener(d->immersive());nativeDialog.show();
    }
    void gameBack(){
        if(destroyed||busyBack)return;
        if(imeVisible){((InputMethodManager)getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(web.getWindowToken(),0);if(ready&&current())web.evaluateJavascript("document.activeElement?.blur()",null);return;}
        if(!ready||!current()){confirmExit();return;}
        busyBack=true;final int g=generation;
        web.evaluateJavascript("typeof window.banyuAndroidBack==='function' ? window.banyuAndroidBack() : null",value->{
            busyBack=false;if(destroyed||g!=generation||!current())return;
            if("false".equals(value))confirmExit();
            else if(!"true".equals(value))Toast.makeText(this,"游戏返回处理未就绪，请稍后重试",Toast.LENGTH_SHORT).show();
        });
    }
    @Override public void onBackPressed(){gameBack();}
    @Override public void onWindowFocusChanged(boolean has){super.onWindowFocusChanged(has);if(has){immersive();if(root!=null)root.requestApplyInsets();}}
    @Override public void onConfigurationChanged(Configuration c){super.onConfigurationChanged(c);configureWindow();immersive();if(root!=null)root.requestApplyInsets();}
    @Override protected void onResume(){super.onResume();getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);if(web!=null){web.onResume();if(ready&&current()){lastEdgeInput="";pushEdgeInsets();web.evaluateJavascript("window.banyuAndroidResume?.()",null);}}immersive();if(root!=null)root.requestApplyInsets();}
    @Override protected void onPause(){if(web!=null){if(ready&&current())web.evaluateJavascript("window.banyuAndroidPause?.()",null);web.onPause();}CookieManager.getInstance().flush();getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);super.onPause();}
    @Override protected void onActivityResult(int req,int result,android.content.Intent data){super.onActivityResult(req,result,data);if(updater!=null)updater.onActivityResult(req);}
    @Override protected void onDestroy(){destroyed=true;if(updater!=null)updater.close();if(Build.VERSION.SDK_INT>=33&&modernBack!=null)getOnBackInvokedDispatcher().unregisterOnBackInvokedCallback(modernBack);if(web!=null){root.removeView(web);web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
