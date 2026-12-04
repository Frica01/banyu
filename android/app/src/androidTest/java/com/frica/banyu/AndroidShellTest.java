package com.frica.banyu;

import android.content.pm.ActivityInfo;
import android.graphics.Bitmap;
import android.view.accessibility.AccessibilityNodeInfo;
import android.accessibilityservice.AccessibilityServiceInfo;
import android.app.UiAutomation;
import java.io.ByteArrayOutputStream;
import android.os.Build;
import android.view.*;
import android.webkit.WebView;
import android.widget.FrameLayout;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import androidx.lifecycle.Lifecycle;
import java.io.FileOutputStream;
import java.io.FileInputStream;
import android.os.ParcelFileDescriptor;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class AndroidShellTest {
    private WebView web(MainActivity a){
        FrameLayout content=a.findViewById(android.R.id.content);
        return (WebView)((FrameLayout)content.getChildAt(0)).getChildAt(0);
    }
    private String js(ActivityScenario<MainActivity> sc,String expression) throws Exception {
        CountDownLatch done=new CountDownLatch(1);
        AtomicReference<String> value=new AtomicReference<>();
        long started=android.os.SystemClock.elapsedRealtime();
        sc.onActivity(a->web(a).evaluateJavascript(expression,v->{value.set(v);done.countDown();}));
        boolean returned=done.await(8,TimeUnit.SECONDS);
        long elapsed=android.os.SystemClock.elapsedRealtime()-started;
        if(expression.contains("banyuDiagnostics().ready")||!returned||elapsed>=1000)
            android.util.Log.i("BANYU_DIAG","JS elapsed="+elapsed+"ms returned="+returned+" expression="+expression+" value="+value.get());
        if(!returned){
            try{
                Bitmap image=InstrumentationRegistry.getInstrumentation().getUiAutomation().takeScreenshot();
                if(image!=null){try(FileOutputStream out=InstrumentationRegistry.getInstrumentation().getTargetContext().openFileOutput("android-js-timeout.png",0)){image.compress(Bitmap.CompressFormat.PNG,100,out);}finally{image.recycle();}}
            }catch(Exception e){android.util.Log.w("BANYU_DIAG","timeout capture failed",e);}
        }
        assertTrue("Javascript response timed out",returned);
        return value.get();
    }
    private void await(ActivityScenario<MainActivity> sc,String expression,long seconds) throws Exception {
        long deadline=android.os.SystemClock.elapsedRealtime()+seconds*1000;
        do {
            if("true".equals(js(sc,expression)))return;
            Thread.sleep(200);
        }while(android.os.SystemClock.elapsedRealtime()<deadline);
        fail("Waiting for actual WebView state: "+expression);
    }
    // Deliver a real Android input event instead of invoking the Activity handler.
    private String shell(String command) throws Exception {
        try(ParcelFileDescriptor p=InstrumentationRegistry.getInstrumentation().getUiAutomation().executeShellCommand(command);
            FileInputStream in=new FileInputStream(p.getFileDescriptor());
            ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1)out.write(b,0,n);
            return out.toString("UTF-8");
        }
    }
    private void systemBack() throws Exception { shell("input keyevent 4"); }
    private void assertFocusedApp() throws Exception {
        String pkg=InstrumentationRegistry.getInstrumentation().getTargetContext().getPackageName();
        long deadline=android.os.SystemClock.elapsedRealtime()+10000;
        String focus="";
        do {
            String dump=shell("dumpsys window");
            focus=java.util.Arrays.stream(dump.split("\\r?\\n")).filter(line->line.contains("mCurrentFocus=")).findFirst().orElse("");
            if(focus.contains(pkg+"/"))return;
            Thread.sleep(250);
        }while(android.os.SystemClock.elapsedRealtime()<deadline);
        fail("Expected app focused window, actual: "+focus);
    }
    private void back(ActivityScenario<MainActivity> sc,String layer) throws Exception {
        String before=js(sc,"banyuImmersiveDiagnostics().backCount");
        systemBack();
        await(sc,"banyuImmersiveDiagnostics().backCount>"+before+"&&banyuImmersiveDiagnostics().lastBack==='"+layer+"'",15);
    }
    private void snapshot(ActivityScenario<MainActivity> sc,String name)throws Exception{
        // DOM state changes precede the WebView surface being composited.
        CountDownLatch drawn=new CountDownLatch(1);
        sc.onActivity(a->web(a).postVisualStateCallback(1,new WebView.VisualStateCallback(){
            @Override public void onComplete(long id){drawn.countDown();}
        }));
        assertTrue("WebView visual state was not committed",drawn.await(10,TimeUnit.SECONDS));
        Thread.sleep(750);
        assertFocusedApp();
        Bitmap image=InstrumentationRegistry.getInstrumentation().getUiAutomation().takeScreenshot();
        assertNotNull(image);
        try(FileOutputStream out=InstrumentationRegistry.getInstrumentation().getTargetContext().openFileOutput(name+".png",0)){
            assertTrue(image.compress(Bitmap.CompressFormat.PNG,100,out));
        }finally{image.recycle();}
    }
    private void verifyLandscape(ActivityScenario<MainActivity> sc) throws Exception{
        sc.onActivity(a->{
            WebView w=web(a);
            assertTrue(w.getWidth()>w.getHeight());
            assertTrue(w.getWidth()>0&&w.getHeight()>0);
            FrameLayout parent=(FrameLayout)w.getParent();
            assertEquals("WebView fills root width",parent.getWidth(),w.getWidth());
            assertEquals("WebView fills root height without IME",parent.getHeight(),w.getHeight());
            assertEquals(0,parent.getPaddingLeft());assertEquals(0,parent.getPaddingTop());
            assertEquals(0,parent.getPaddingRight());assertEquals(0,parent.getPaddingBottom());
            assertEquals(0,w.getLeft());assertEquals(0,w.getTop());
            assertTrue(w.getSettings().getUserAgentString().contains("BanyuAndroid/"));
            assertFalse(w.getSettings().getAllowFileAccess());
            if(Build.VERSION.SDK_INT>=30){
                WindowInsets in=a.getWindow().getDecorView().getRootWindowInsets();
                assertNotNull(in);
                assertFalse(in.isVisible(WindowInsets.Type.statusBars()));
                assertFalse(in.isVisible(WindowInsets.Type.navigationBars()));
            }
        });
        await(sc,"document.documentElement.dataset.banyuEdge==='1'&&['left','right','top','bottom'].every(k=>/^\\d+px$/.test(document.documentElement.style.getPropertyValue('--banyu-native-'+k)))",15);
        assertEquals("true",js(sc,"(()=>{const e=document.documentElement;const lobby=document.querySelector('#lobby'),world=document.querySelector('#world');const v=lobby.hidden?world:lobby,b=v.getBoundingClientRect();return Math.abs(b.width-innerWidth)<=2&&Math.abs(b.height-innerHeight)<=2})()"));
    }
    @Test public void fixedEntryAndStrictNavigation(){
        assertEquals("https://www.frica01.cn/banyu/",GameEntry.startUrl(false));
        assertEquals("http://10.0.2.2:8771/banyu/",GameEntry.startUrl(true));
        for(String s:new String[]{GameEntry.PRODUCTION,"https://www.frica01.cn/banyu","https://www.frica01.cn/banyu/index.html?room=demo#login","https://www.frica01.cn:443/banyu/"})
            assertTrue(s,GameEntry.allowed(s,false));
        for(String s:new String[]{"https://www.frica01.cn/","https://www.frica01.cn/road-fury-xi/","https://www.frica01.cn.evil.test/banyu/","https://www.frica01.cn:8080/banyu/","https://user@www.frica01.cn/banyu/","https://www.frica01.cn/banyu/../","https://www.frica01.cn/banyu/%2e%2e/","http://www.frica01.cn/banyu/","https://frica01.cn/banyu/","https://www.frica01.com/banyu/","https://www.xueshanshenjiu.com/banyu/","http://www.xueshanshenjiu.com/banyu/","https://www.frica01.cn:/banyu/","file:///banyu/","javascript:alert(1)",GameEntry.DEBUG})
            assertFalse(s,GameEntry.allowed(s,false));
        assertTrue(GameEntry.allowed(GameEntry.DEBUG,true));
        assertFalse(GameEntry.allowed(GameEntry.PRODUCTION,true));
        assertFalse(GameEntry.allowed("http://10.0.2.2:8771/",true));
        assertTrue(android.security.NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted("10.0.2.2"));
        assertFalse(android.security.NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted("example.com"));
        assertFalse(android.security.NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted("www.frica01.cn"));
        assertFalse(android.security.NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted("www.frica01.com"));
        assertFalse(android.security.NetworkSecurityPolicy.getInstance().isCleartextTrafficPermitted("www.xueshanshenjiu.com"));
    }
    @Test public void realWebViewLandscapeBackAndResume() throws Exception{
        UiAutomation automation=InstrumentationRegistry.getInstrumentation().getUiAutomation();
        AccessibilityServiceInfo info=automation.getServiceInfo();
        info.flags|=AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS|AccessibilityServiceInfo.FLAG_INCLUDE_NOT_IMPORTANT_VIEWS;
        automation.setServiceInfo(info);
        // A stale v1 server setting must not block or redirect automatic startup.
        InstrumentationRegistry.getInstrumentation().getTargetContext().getSharedPreferences("MainActivity",0)
            .edit().putString("gameOrigin","https://example.com/").commit();
        try(ActivityScenario<MainActivity> sc=ActivityScenario.launch(MainActivity.class)){
            await(sc,"typeof window.banyuAndroidBack==='function'&&typeof banyuDiagnostics==='function'",120);
            assertEquals("\"http://10.0.2.2:8771/banyu/\"",js(sc,"location.href"));
            sc.onActivity(a->{
                java.util.ArrayList<View> matches=new java.util.ArrayList<>();
                a.findViewById(android.R.id.content).findViewsWithText(matches,"游戏地址",View.FIND_VIEWS_WITH_TEXT);
                assertTrue("No manual server configuration",matches.isEmpty());
            });
            await(sc,"banyuImmersiveDiagnostics().mode==='android-shell'&&!banyuImmersiveDiagnostics().rotated&&document.querySelector('#fullscreen').hidden",30);
            for(int orientation:new int[]{ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE,ActivityInfo.SCREEN_ORIENTATION_REVERSE_LANDSCAPE}){
                sc.onActivity(a->a.setRequestedOrientation(orientation));
                Thread.sleep(1800);
                verifyLandscape(sc);
                await(sc,"!banyuImmersiveDiagnostics().rotated&&banyuImmersiveDiagnostics().guard===null",15);
            }
            snapshot(sc,"android-login");
            js(sc,"(()=>{document.querySelector('#soloMode').click();const n=document.querySelector('#name');n.value='原生验收';n.dispatchEvent(new Event('input',{bubbles:true}));n.focus();return true;})()");
            await(sc,"banyuImmersiveDiagnostics().editing",10);
            // The editor must blur without losing typed text. IME may consume the first OS back.
            sc.onActivity(MainActivity::gameBack);
            await(sc,"!banyuImmersiveDiagnostics().editing&&document.querySelector('#name').value==='原生验收'",15);
            js(sc,"document.querySelector('#join').click()");
            await(sc,"banyuDiagnostics().ready&&banyuDiagnostics().connection.connected&&banyuDiagnostics().zoomAllowed",120);
            js(sc,"(()=>{const b=document.querySelector('#guideClose');if(b&&b.getClientRects().length)b.click();return true})()");
            snapshot(sc,"android-home");
            js(sc,"document.querySelector('#worldMap').click()");
            await(sc,"document.querySelector('#mapDialog').open",10);
            back(sc,"dialog");
            await(sc,"!document.querySelector('#mapDialog').open",10);
            // Actual app lifecycle: preserve identity and reconnect through the existing WebSocket path.
            String token=js(sc,"localStorage.getItem('banyu-solo-room-v1')");
            assertNotEquals("null",token);
            sc.moveToState(Lifecycle.State.CREATED);
            Thread.sleep(1500);
            sc.moveToState(Lifecycle.State.RESUMED);
            await(sc,"banyuDiagnostics().connection.connected&&banyuDiagnostics().zoomAllowed",60);
            assertEquals(token,js(sc,"localStorage.getItem('banyu-solo-room-v1')"));
            verifyLandscape(sc);
            back(sc,"lobby-confirm");
            await(sc,"document.querySelector('#actionDialog').open",10);
            snapshot(sc,"android-return-confirm");
            js(sc,"document.querySelector('#actionConfirm').click()");
            await(sc,"!document.querySelector('#lobby').hidden&&!banyuDiagnostics().connection.connected",30);
            assertEquals(token,js(sc,"localStorage.getItem('banyu-solo-room-v1')"));
            back(sc,"exit");
            // Assert the actual native dialog is displayed, not a stale game frame.
            long deadline=android.os.SystemClock.elapsedRealtime()+10000;
            boolean shown=false;
            do {
                for(android.view.accessibility.AccessibilityWindowInfo win:automation.getWindows()){
                    AccessibilityNodeInfo node=win.getRoot();
                    if(node!=null&&InstrumentationRegistry.getInstrumentation().getTargetContext().getPackageName().contentEquals(node.getPackageName())&&!node.findAccessibilityNodeInfosByText("退出伴屿？").isEmpty()){shown=true;break;}
                }
                if(shown)break;
                Thread.sleep(200);
            }while(android.os.SystemClock.elapsedRealtime()<deadline);
            assertTrue("Native exit confirmation missing",shown);
            snapshot(sc,"android-native-exit");
        }
    }
}
