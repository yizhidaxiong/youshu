package com.youshu.ledger;

import com.getcapacitor.BridgeActivity;
import android.app.AlertDialog;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.ViewGroup;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebSettings;
import android.widget.LinearLayout;
import android.content.ContentValues;
import android.provider.MediaStore;
import android.os.Environment;
import android.media.MediaScannerConnection;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        try {
            WebSettings ws = getBridge().getWebView().getSettings();
            ws.setAllowFileAccessFromFileURLs(true);
            ws.setAllowUniversalAccessFromFileURLs(true);
            getBridge().getWebView().addJavascriptInterface(new Object() {
                @JavascriptInterface
                public void exitApp() {
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            finishAffinity();
                        }
                    });
                }

                @JavascriptInterface
                public void openInApp(final String url, final String title) {
                    final String target = url == null ? "" : url.trim();
                    if (!(target.startsWith("http://") || target.startsWith("https://"))) return;
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            try {
                                final WebView web = new WebView(MainActivity.this);
                                web.getSettings().setJavaScriptEnabled(true);
                                web.getSettings().setDomStorageEnabled(true);
                                web.getSettings().setUseWideViewPort(true);
                                web.getSettings().setLoadWithOverviewMode(true);
                                web.setWebViewClient(new WebViewClient());
                                web.setLayoutParams(new LinearLayout.LayoutParams(
                                    ViewGroup.LayoutParams.MATCH_PARENT, 1200));
                                web.loadUrl(target);
                                new AlertDialog.Builder(MainActivity.this)
                                    .setTitle(title == null || title.trim().isEmpty() ? "在线文档" : title)
                                    .setView(web)
                                    .setPositiveButton("关闭", null)
                                    .setNeutralButton("浏览器打开", new android.content.DialogInterface.OnClickListener() {
                                        public void onClick(android.content.DialogInterface d, int w) {
                                            try {
                                                Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(target));
                                                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                                                startActivity(i);
                                            } catch (Exception ignored) {}
                                        }
                                    })
                                    .setOnDismissListener(new android.content.DialogInterface.OnDismissListener() {
                                        public void onDismiss(android.content.DialogInterface d) {
                                            try { web.destroy(); } catch (Exception ignored) {}
                                        }
                                    })
                                    .show();
                            } catch (Exception ignored) {}
                        }
                    });
                }

                @JavascriptInterface
                public String httpGet(String url, String key) {
                    final String target = url == null ? "" : url.trim();
                    java.net.HttpURLConnection conn = null;
                    try {
                        java.net.URL u = new java.net.URL(target);
                        if (!"https".equalsIgnoreCase(u.getProtocol())) {
                            return "{\"code\":\"NETWORK_ERROR\",\"message\":\"仅支持 HTTPS 查询接口\"}";
                        }
                        String host = u.getHost() == null ? "" : u.getHost().toLowerCase();
                        if (!(host.equals("uapis.cn") || host.endsWith(".uapis.cn"))) {
                            return "{\"code\":\"NETWORK_ERROR\",\"message\":\"仅支持 uapis.cn 查询接口\"}";
                        }
                        conn = (java.net.HttpURLConnection) u.openConnection();
                        conn.setRequestMethod("GET");
                        conn.setConnectTimeout(8000);
                        conn.setReadTimeout(9000);
                        conn.setRequestProperty("Accept", "application/json");
                        conn.setRequestProperty("User-Agent", "Youshu/1.0");
                        String k = key == null ? "" : key.trim();
                        if (!k.isEmpty()) conn.setRequestProperty("Authorization", "Bearer " + k);
                        int code = conn.getResponseCode();
                        java.io.InputStream is = (code >= 200 && code < 400) ? conn.getInputStream() : conn.getErrorStream();
                        if (is == null) {
                            return "{\"code\":\"NETWORK_ERROR\",\"message\":\"HTTP " + code + "\"}";
                        }
                        java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                        byte[] buf = new byte[4096];
                        int n;
                        while ((n = is.read(buf)) != -1) bos.write(buf, 0, n);
                        is.close();
                        return new String(bos.toByteArray(), "UTF-8");
                    } catch (Exception ex) {
                        return "{\"code\":\"NETWORK_ERROR\",\"message\":\"网络请求失败，请检查网络后重试\"}";
                    } finally {
                        try { if (conn != null) conn.disconnect(); } catch (Exception ignored) {}
                    }
                }

                @JavascriptInterface
                public String fetchText(String url) {
                    final String target = url == null ? "" : url.trim();
                    java.net.HttpURLConnection conn = null;
                    try {
                        java.net.URL u = new java.net.URL(target);
                        if (!"https".equalsIgnoreCase(u.getProtocol())) return "";
                        String host = u.getHost() == null ? "" : u.getHost().toLowerCase();
                        if (!(host.equals("raw.githubusercontent.com") || host.equals("api.github.com"))) return "";
                        conn = (java.net.HttpURLConnection) u.openConnection();
                        conn.setRequestMethod("GET");
                        conn.setConnectTimeout(7000);
                        conn.setReadTimeout(8000);
                        conn.setRequestProperty("Accept", "application/json,text/plain,*/*");
                        conn.setRequestProperty("User-Agent", "Youshu/1.2");
                        int code = conn.getResponseCode();
                        if (code < 200 || code >= 300) return "";
                        java.io.InputStream is = conn.getInputStream();
                        java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
                        byte[] buf = new byte[4096];
                        int n, total = 0;
                        while ((n = is.read(buf)) != -1 && total < 400000) {
                            bos.write(buf, 0, n);
                            total += n;
                        }
                        is.close();
                        return new String(bos.toByteArray(), "UTF-8");
                    } catch (Exception ex) {
                        return "";
                    } finally {
                        try { if (conn != null) conn.disconnect(); } catch (Exception ignored) {}
                    }
                }

                @JavascriptInterface
                public String saveImage(String dataUrl, String name) {
                    try {
                        String s = dataUrl == null ? "" : dataUrl;
                        int comma = s.indexOf(',');
                        if (comma < 0) return "err";
                        byte[] bytes = android.util.Base64.decode(s.substring(comma + 1), android.util.Base64.DEFAULT);
                        String fn = (name == null || name.trim().isEmpty()) ? "youshu-share.png" : name.replaceAll("[^A-Za-z0-9._-]", "_");
                        if (!fn.toLowerCase().endsWith(".png")) fn = fn + ".png";
                        if (android.os.Build.VERSION.SDK_INT >= 29) {
                            ContentValues cv = new ContentValues();
                            cv.put(MediaStore.Images.Media.DISPLAY_NAME, fn);
                            cv.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
                            cv.put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/\u6709\u6570");
                            Uri uri = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                            if (uri == null) return "err";
                            java.io.OutputStream os = getContentResolver().openOutputStream(uri);
                            if (os == null) return "err";
                            os.write(bytes);
                            os.close();
                            return "ok";
                        }
                        java.io.File dir = new java.io.File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES), "\u6709\u6570");
                        if (!dir.exists()) dir.mkdirs();
                        java.io.File f = new java.io.File(dir, fn);
                        java.io.FileOutputStream fos = new java.io.FileOutputStream(f);
                        fos.write(bytes);
                        fos.close();
                        MediaScannerConnection.scanFile(MainActivity.this, new String[]{f.getAbsolutePath()}, new String[]{"image/png"}, null);
                        return "ok";
                    } catch (Exception ex) {
                        return "err";
                    }
                }

                @JavascriptInterface
                public void openUrl(String url) {
                    final String target = url == null ? "" : url.trim();
                    if (!(target.startsWith("http://") || target.startsWith("https://"))) return;
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            try {
                                Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(target));
                                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                                startActivity(i);
                            } catch (Exception ignored) {}
                        }
                    });
                }
            }, "YoushuAndroid");
        } catch (Exception ignored) {}
    }
}
