package com.youshu.ledger;

import com.getcapacitor.BridgeActivity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebSettings;
import android.widget.LinearLayout;
import android.content.ContentValues;
import android.provider.MediaStore;
import android.os.Environment;
import android.media.MediaScannerConnection;
import androidx.annotation.NonNull;
import androidx.core.graphics.Insets;
import androidx.core.view.OnApplyWindowInsetsListener;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

public class MainActivity extends BridgeActivity {
    /** 状态栏 / 导航栏留白区域底色：与网页顶栏白色一致 */
    private static final int TOPBAR_BG = 0xFFFFFFFF;
    /** 页面主背景色：与网页 :root --bg 一致 */
    private static final int APP_BG = 0xFFF7F8FA;
    /** 页面当前是否深色主题（由网页 applyTheme 通过 YoushuAndroid.setSystemBarsTheme 同步） */
    private volatile boolean darkTheme = false;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setupSystemBars();
        try {
            final WebView webView = getBridge().getWebView();
            WebSettings ws = webView.getSettings();
            ws.setAllowFileAccessFromFileURLs(true);
            ws.setAllowUniversalAccessFromFileURLs(true);
            // 屏幕适配：文本缩放固定 100%，系统「大号字体」不再把页面文字放大到撑破卡片 / 裁切内容
            ws.setTextZoom(100);
            // 严格按 viewport meta 以 1:1 CSS 像素排版，禁用双指缩放，避免页面被放大后只显示一半
            ws.setUseWideViewPort(true);
            ws.setLoadWithOverviewMode(true);
            ws.setSupportZoom(false);
            ws.setBuiltInZoomControls(false);
            ws.setDisplayZoomControls(false);
            webView.setBackgroundColor(TOPBAR_BG);
            webView.setOverScrollMode(View.OVER_SCROLL_NEVER);
            webView.addJavascriptInterface(new Object() {
                @JavascriptInterface
                public void exitApp() {
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            finishAffinity();
                        }
                    });
                }

                /** 网页切换浅色 / 深色主题时同步原生系统栏配色，避免深色页面顶部出现浅色条。 */
                @JavascriptInterface
                public void setSystemBarsTheme(final boolean dark) {
                    if (dark == darkTheme) return;
                    runOnUiThread(new Runnable() {
                        @Override
                        public void run() {
                            applySystemBarsTheme(dark);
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

    /**
     * 系统栏 / 刘海 / 输入法统一适配。
     *
     * 旧版问题：
     *  - 运行主题继承 AppCompat 默认的 colorPrimaryDark（黑色），状态栏是一条黑色横条；
     *  - 部分 Android 15/16 设备或厂商系统强制「边到边」时，WebView 直接顶到屏幕最上方，
     *    页面顶栏被透明/黑色状态栏盖住，顶部内容被遮挡或看不见。
     *
     * 现在的策略：
     *  - Android 11+ 主动开启边到边（透明状态栏、透明导航栏、浅色图标），把系统栏、刘海、
     *    输入法的 inset 以 padding 形式加在内容根视图上：页面顶栏永远从状态栏正下方开始，
     *    状态栏区域由白色容器底色填充（与顶栏同色，视觉上是顶栏的延伸，不再有黑边）；
     *  - Android 10 及以下不开启边到边，保留系统自动占位，只把状态栏/导航栏染成浅色并改深色图标。
     */
    private void setupSystemBars() {
        Window window = getWindow();

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            WindowCompat.setDecorFitsSystemWindows(window, false);
            window.setStatusBarColor(Color.TRANSPARENT);
            window.setNavigationBarColor(Color.TRANSPARENT);
            window.setStatusBarContrastEnforced(false);
            window.setNavigationBarContrastEnforced(false);
            WindowManager.LayoutParams lp = window.getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS;
            window.setAttributes(lp);

            // 以 android.R.id.content（FrameLayout）作为安全区内缩容器：
            // 它的 padding 会把整个页面（WebView）推到状态栏 / 导航栏 / 输入法之上
            final View content = findViewById(android.R.id.content);
            ViewCompat.setOnApplyWindowInsetsListener(content, new OnApplyWindowInsetsListener() {
                @NonNull
                @Override
                public WindowInsetsCompat onApplyWindowInsets(@NonNull View v, @NonNull WindowInsetsCompat insets) {
                    Insets bars = insets.getInsets(
                            WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
                    Insets ime = insets.getInsets(WindowInsetsCompat.Type.ime());
                    int bottom = Math.max(bars.bottom, ime.bottom);
                    if (v.getPaddingLeft() != bars.left || v.getPaddingTop() != bars.top
                            || v.getPaddingRight() != bars.right || v.getPaddingBottom() != bottom) {
                        v.setPadding(bars.left, bars.top, bars.right, bottom);
                    }
                    // 已自行消费，避免 WebView 再按系统栏重复留白（双重间距）
                    return WindowInsetsCompat.CONSUMED;
                }
            });
            ViewCompat.requestApplyInsets(content);
        }
        applySystemBarsTheme(darkTheme);
    }

    /** 按页面当前主题（浅色 / 深色）刷新状态栏、导航栏与留白区域底色。 */
    private void applySystemBarsTheme(boolean dark) {
        darkTheme = dark;
        Window window = getWindow();
        WindowInsetsControllerCompat controller = WindowCompat.getInsetsController(window, window.getDecorView());
        int barBg = dark ? 0xFF1D1D21 : TOPBAR_BG;
        int pageBg = dark ? 0xFF131316 : APP_BG;

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            View content = findViewById(android.R.id.content);
            if (content != null) {
                content.setBackgroundColor(barBg);
                if (content instanceof ViewGroup && ((ViewGroup) content).getChildCount() > 0) {
                    ((ViewGroup) content).getChildAt(0).setBackgroundColor(barBg);
                }
            }
            WebView web = getBridge() != null ? getBridge().getWebView() : null;
            if (web != null) web.setBackgroundColor(dark ? pageBg : barBg);
            controller.setAppearanceLightStatusBars(!dark);
            controller.setAppearanceLightNavigationBars(!dark);
        } else {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                window.setStatusBarColor(barBg);
                controller.setAppearanceLightStatusBars(!dark);
            } else {
                window.setStatusBarColor(dark ? 0xFF1D1D21 : 0xFF1E293B);
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                window.setNavigationBarColor(pageBg);
                controller.setAppearanceLightNavigationBars(!dark);
            } else {
                window.setNavigationBarColor(dark ? 0xFF131316 : 0xFF1E293B);
            }
        }
    }
}
