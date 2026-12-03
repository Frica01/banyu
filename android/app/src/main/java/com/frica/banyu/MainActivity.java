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
import java.net.URI;
import java.util.Locale;

/** Online game shell: no JavascriptInterface, native privilege bridge or TLS bypass. */
public final class MainActivity extends Activity {
    private static final int BG=Color.rgb(24,53,45);
    private WebView web;
    private FrameLayout root;
    private LinearLayout panel;
    private TextView status;
    private Button retry;
    private String game;
    private boolean ready, busyBack, destroyed, imeVisible, loadFailed;
    private int generation;
    private AlertDialog nativeDialog;
    private OnBackInvokedCallback modernBack;
    private ApkUpdater updater;

    // The game uses absolute /assets and /ws URLs: require an origin root.
    static String normalizeServer(String raw) {
        try {
            URI u=new URI(raw.trim());
            boolean debugHost=BuildConfig.DEBUG && "http".equalsIgnoreCase(u.getScheme()) && "10.0.2.2".equals(u.getHost()) && u.getPort()==8771;
            if(!"https".equalsIgnoreCase(u.getScheme())&&!debugHost)return null;
            if(u.getHost()==null||u.getRawUserInfo()!=null||u.getRawQuery()!=null||u.getRawFragment()!=null||u.getPort()==0||u.getPort()>65535)return null;
            if(u.getRawPath()!=null&&!u.getRawPath().isEmpty()&&!u.getRawPath().equals("/"))return null;
            return new URI(u.getScheme().toLowerCase(Locale.ROOT),null,u.getHost().toLowerCase(Locale.ROOT),u.getPort(),"/",null,null).toASCIIString();
        }catch(Exception e){return null;}
    }
    private static int port(Uri u){return u.getPort()==-1?("https".equals(u.getScheme())?443:80):u.getPort();}
    private boolean allowed(Uri u) {
        if(game==null||u==null||u.getHost()==null||u.getUserInfo()!=null)return false;
        Uri origin=Uri.parse(game);
        return origin.getScheme().equalsIgnoreCase(u.getScheme())&&origin.getHost().equalsIgnoreCase(u.getHost())&&port(origin)==port(u)
            &&("/".equals(u.getEncodedPath())||u.getEncodedPath()==null||u.getEncodedPath().isEmpty());
    }
    private boolean current(){return web!=null&&allowed(Uri.parse(web.getUrl()==null?"":web.getUrl()));}
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);
        game=normalizeServer(getPreferences(MODE_PRIVATE).getString("gameOrigin",""));
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        configureWindow();
        root=new FrameLayout(this);root.setBackgroundColor(BG);
        ViewCompat.setOnApplyWindowInsetsListener(root,(v,i)->{
            Insets cut=i.getInsets(WindowInsetsCompat.Type.displayCutout()),gest=i.getInsets(WindowInsetsCompat.Type.mandatorySystemGestures()),ime=i.getInsets(WindowInsetsCompat.Type.ime());
            boolean was=imeVisible;imeVisible=i.isVisible(WindowInsetsCompat.Type.ime());
            // Safe cutout/gesture margins; IME alone temporarily reduces available height.
            v.setPadding(Math.max(cut.left,gest.left),cut.top,Math.max(cut.right,gest.right),Math.max(cut.bottom,imeVisible?ime.bottom:gest.bottom));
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
                generation++;ready=false;loadFailed=false;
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
                    if("true".equals(value)){ready=true;panel.setVisibility(View.GONE);immersive();}
                    else if(attempt<20)v.postDelayed(()->checkReady(v,g,attempt+1),250);
                    else failLoad("游戏网页尚未支持 Android 外壳，或未完整加载。请确认地址及部署版本，再重试。");
                });
            }
            @Override public void onReceivedError(WebView v,WebResourceRequest req,WebResourceError err){if(req.isForMainFrame())failLoad("无法连接游戏服务器，请检查网络后重试。");}
            @Override public void onReceivedHttpError(WebView v,WebResourceRequest req,WebResourceResponse res){if(req.isForMainFrame())failLoad("游戏服务器返回错误 "+res.getStatusCode());}
            @Override public void onReceivedSslError(WebView v,SslErrorHandler h,SslError e){h.cancel();failLoad("HTTPS 证书验证失败，连接已停止。");}
            @Override public boolean onRenderProcessGone(WebView v,RenderProcessGoneDetail detail){root.removeView(v);v.destroy();web=null;finish();return true;}
        });
        root.addView(web,new FrameLayout.LayoutParams(-1,-1));
        panel=new LinearLayout(this);panel.setOrientation(LinearLayout.VERTICAL);panel.setGravity(Gravity.CENTER);panel.setBackgroundColor(BG);panel.setPadding(20,12,20,12);
        ImageView logo=new ImageView(this);logo.setImageResource(R.drawable.ic_launcher);int dp=(int)(64*getResources().getDisplayMetrics().density);panel.addView(logo,new LinearLayout.LayoutParams(dp,dp));
        TextView title=new TextView(this);title.setText("伴屿 · 随身伴屿");title.setTextColor(0xfff9edd5);title.setTextSize(22);panel.addView(title);
        status=new TextView(this);status.setTextColor(Color.WHITE);status.setGravity(Gravity.CENTER);status.setTextSize(15);panel.addView(status);
        LinearLayout actions=new LinearLayout(this);actions.setGravity(Gravity.CENTER);panel.addView(actions);
        retry=new Button(this);retry.setText("重新连接");retry.setOnClickListener(v->loadGame());actions.addView(retry);
        Button config=new Button(this);config.setText("游戏地址");config.setOnClickListener(v->configureServer());actions.addView(config);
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
    private void immersive(){
        androidx.core.view.WindowInsetsControllerCompat c=WindowCompat.getInsetsController(getWindow(),getWindow().getDecorView());
        c.setSystemBarsBehavior(androidx.core.view.WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        if(!imeVisible)c.hide(WindowInsetsCompat.Type.systemBars());
    }
    private void showPanel(String message){if(status==null)return;status.setText(message);retry.setEnabled(game!=null);panel.setVisibility(View.VISIBLE);}
    private void failLoad(String message){generation++;loadFailed=true;ready=false;showPanel(message);}
    private void loadGame(){
        ready=false;loadFailed=false;generation++;
        if(game==null){showPanel("首次使用：设置你已部署的 HTTPS 游戏根地址。");return;}
        showPanel("正在前往伴屿…");web.loadUrl(game);
    }
    private void configureServer(){
        if(destroyed||isFinishing()||nativeDialog!=null&&nativeDialog.isShowing())return;
        EditText input=new EditText(this);input.setSingleLine(true);input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_URI);
        input.setImeOptions(EditorInfo.IME_FLAG_NO_EXTRACT_UI|EditorInfo.IME_FLAG_NO_FULLSCREEN);input.setHint("https://你的游戏域名/");if(game!=null)input.setText(game);
        nativeDialog=new AlertDialog.Builder(this).setTitle("伴屿服务器").setMessage("仅接受 HTTPS 根地址。切换服务器不会迁移身份或删除原服务器存档。").setView(input).setNegativeButton("取消",null).setPositiveButton("连接",null).create();
        nativeDialog.setOnDismissListener(d->immersive());nativeDialog.show();
        nativeDialog.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);
        nativeDialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            String next=normalizeServer(input.getText().toString());if(next==null){input.setError("请输入有效的 HTTPS 根地址");return;}
            game=next;getPreferences(MODE_PRIVATE).edit().putString("gameOrigin",game).apply();nativeDialog.dismiss();loadGame();
        });
    }
    private void confirmExit(){
        if(destroyed||isFinishing()||nativeDialog!=null&&nativeDialog.isShowing())return;
        nativeDialog=new AlertDialog.Builder(this).setTitle("退出伴屿？").setMessage("存档保留在服务器，当前应用身份保留在本机。")
          .setNeutralButton("应用设置",(d,w)->root.post(()->new AlertDialog.Builder(this).setTitle("应用设置").setItems(new String[]{"游戏地址","检查 APK 更新"},(x,i)->{if(i==0)root.post(this::configureServer);else updater.check();}).setNegativeButton("取消",null).show()))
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
    @Override protected void onResume(){super.onResume();getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);if(web!=null){web.onResume();if(ready&&current())web.evaluateJavascript("window.banyuAndroidResume?.()",null);}immersive();if(root!=null)root.requestApplyInsets();}
    @Override protected void onPause(){if(web!=null){if(ready&&current())web.evaluateJavascript("window.banyuAndroidPause?.()",null);web.onPause();}CookieManager.getInstance().flush();getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);super.onPause();}
    @Override protected void onActivityResult(int req,int result,android.content.Intent data){super.onActivityResult(req,result,data);if(updater!=null)updater.onActivityResult(req);}
    @Override protected void onDestroy(){destroyed=true;if(updater!=null)updater.close();if(Build.VERSION.SDK_INT>=33&&modernBack!=null)getOnBackInvokedDispatcher().unregisterOnBackInvokedCallback(modernBack);if(web!=null){root.removeView(web);web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
