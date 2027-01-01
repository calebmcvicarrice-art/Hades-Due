package com.elysiumorbust.game;

import android.app.Activity;
import android.content.res.AssetManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** The whole screen is one web view that plays the game out of the app's own files. */
public class MainActivity extends Activity {
    // a made up address: every request for it is answered from assets/, nothing goes online. Saves belong to this address, so never change it
    private static final String HOST = "game.elysiumorbust.invalid", START = "https://" + HOST + "/index.html";
    private WebView web;

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) { WindowManager.LayoutParams p = w.getAttributes(); p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES; w.setAttributes(p); }
        open();
    }

    private void open() {
        web = new WebView(this);
        web.setBackgroundColor(0xff0b0807);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false); web.setHorizontalScrollBarEnabled(false);
        web.setHapticFeedbackEnabled(false); web.setOnLongClickListener(v -> !(typing()));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);                    // the saved run, the unlocks and the settings
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);                              // a big system font must not push the buttons off the screen
        s.setAllowFileAccess(false); s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        web.setWebViewClient(new Files());
        setContentView(web);
        whole();
        web.loadUrl(START);
    }

    // a long press may still paste a seed or a shared run into a text box
    private boolean typing() { return web.getHitTestResult().getType() == WebView.HitTestResult.EDIT_TEXT_TYPE; }

    private final class Files extends WebViewClient {
        private final Map<String, String> kinds = new HashMap<>();
        Files() { kinds.put("html", "text/html"); kinds.put("js", "text/javascript"); kinds.put("txt", "text/plain"); }

        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) {
            Uri u = q.getUrl(); String scheme = u.getScheme(), path = u.getPath();
            if ("data".equals(scheme) || "blob".equals(scheme)) return null;
            if (!HOST.equals(u.getHost()) || path == null || path.contains("..")) return nothing();
            path = path.substring(1);
            try {
                String kind = kinds.get(path.substring(path.lastIndexOf('.') + 1));
                Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-store");    // it is on the phone already
                return new WebResourceResponse(kind == null ? "application/octet-stream" : kind, "utf-8", 200, "OK", h, getAssets().open(path, AssetManager.ACCESS_STREAMING));
            } catch (IOException e) { return nothing(); }
        }
        private WebResourceResponse nothing() { return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<>(), new ByteArrayInputStream(new byte[0])); }

        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest q) { return !HOST.equals(q.getUrl().getHost()); }

        // the phone ran out of memory and closed the picture: start it again, the run is saved
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            if (v == web) { setContentView(new View(MainActivity.this)); v.destroy(); web = null; if (!isFinishing()) open(); }
            return true;
        }
    }

    private void whole() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getDecorView().getWindowInsetsController();
            if (c != null) { c.hide(WindowInsets.Type.systemBars()); c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); }
        } else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }

    @Override public void onWindowFocusChanged(boolean on) { super.onWindowFocusChanged(on); if (on) whole(); }
    @Override protected void onPause() { super.onPause(); if (web != null) { web.onPause(); web.pauseTimers(); } }      // no music and no battery use in the background
    @Override protected void onResume() { super.onResume(); if (web != null) { web.resumeTimers(); web.onResume(); } }
    @Override protected void onDestroy() { if (web != null) { web.destroy(); web = null; } super.onDestroy(); }
    // back never throws the game away, it only steps out of it
    @SuppressWarnings("deprecation") @Override public void onBackPressed() { moveTaskToBack(true); }
}