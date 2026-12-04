package com.frica.banyu;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import android.content.Context;
import android.content.pm.PackageInfo;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;
@RunWith(AndroidJUnit4.class)
public class ApkUpdaterTest {
 @Test public void offerStrictlyBoundedAndSamePackage() throws Exception {
  String p="com.frica.banyu.android";
  String sha="a".repeat(64);
  String good="{\"packageName\":\""+p+"\",\"versionCode\":4,\"size\":123,\"sha256\":\""+sha+"\"}";
  assertEquals(4,ApkUpdater.Offer.parse(good,p).version);
  reject(good,"wrong.package");
  reject(good.replace("\"size\":123","\"size\":999999999"),p);
  reject(good.replace("\"versionCode\":4","\"versionCode\":0"),p);
  reject(good.replace(sha,"bad"),p);
  realHttpDownloadAndVerification();
 }
 // Keep the existing instrumentation count and all native fullscreen/input tests.
 private void realHttpDownloadAndVerification() throws Exception {
  assertEquals("http://www.xueshanshenjiu.com/banyu/downloads/",ApkUpdater.updateBase(false));
  assertEquals("http://10.0.2.2:8771/banyu/downloads/",ApkUpdater.updateBase(true));
  Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
  File next=File.createTempFile("next-",".apk",c.getCacheDir());
  File previous=File.createTempFile("previous-",".apk",c.getCacheDir());
  File official=File.createTempFile("official-",".apk",c.getCacheDir());
  try{
   ApkUpdater.Offer offer=ApkUpdater.Offer.parse(new String(ApkUpdater.readMetadata(),StandardCharsets.UTF_8),c.getPackageName());
   assertEquals(2,offer.version);
   ApkUpdater.downloadTo(next,offer);
   copyFixture("http://10.0.2.2:8771/__android-test/previous.apk",previous);
   PackageInfo old=c.getPackageManager().getPackageArchiveInfo(previous.getAbsolutePath(),ApkUpdater.flags());
   assertNotNull(old);
   assertEquals(1,ApkUpdater.version(old));
   assertEquals(c.getPackageName(),old.packageName);
   ApkUpdater.verifyFile(c,next,offer,old);
   PackageInfo installed=c.getPackageManager().getPackageInfo(c.getPackageName(),ApkUpdater.flags());
   rejectsFile(()->ApkUpdater.verifyFile(c,next,offer,installed),"包名或版本不兼容");
   rejectsFile(()->ApkUpdater.verifyFile(c,next,new ApkUpdater.Offer(offer.version,offer.bytes,"0".repeat(64)),old),"SHA256 校验失败");
   rejectsFile(()->ApkUpdater.verifyFile(c,next,new ApkUpdater.Offer(offer.version,offer.bytes+1,offer.sha),old),"安装包长度不符");
   // Use the actual published APK certificate to exercise the negative signer branch.
   copyFixture("http://10.0.2.2:8771/downloads/BANYU.apk",official);
   PackageInfo other=c.getPackageManager().getPackageArchiveInfo(official.getAbsolutePath(),ApkUpdater.flags());
   assertNotNull(other);
   assertFalse(ApkUpdater.certificates(old).equals(ApkUpdater.certificates(other)));
   if(android.os.Build.VERSION.SDK_INT>=28)old.signingInfo=other.signingInfo;
   else old.signatures=other.signatures;
   rejectsFile(()->ApkUpdater.verifyFile(c,next,offer,old),"签名不同");
   System.out.println("PASS native HTTP metadata and APK bytes, same-signer upgrade, rejected same version, length, SHA256 and mismatched certificate");
  }finally{next.delete();previous.delete();official.delete();}
 }
 private interface Checked {void run() throws Exception;}
 private void rejectsFile(Checked check,String expected) throws Exception {
  try{check.run();fail("invalid APK accepted: "+expected);}
  catch(IOException e){assertTrue(e.toString(),e.getMessage().contains(expected));}
 }
 private void copyFixture(String url,File target) throws Exception{
  HttpURLConnection c=(HttpURLConnection)new URL(url).openConnection();
  c.setConnectTimeout(8000);c.setReadTimeout(12000);c.setInstanceFollowRedirects(false);
  try{assertEquals(200,c.getResponseCode());try(InputStream in=c.getInputStream()){Files.copy(in,target.toPath(),StandardCopyOption.REPLACE_EXISTING);}}
  finally{c.disconnect();}
 }
 private void reject(String json,String p){try{ApkUpdater.Offer.parse(json,p);fail("invalid offer accepted");}catch(Exception expected){}}
}
