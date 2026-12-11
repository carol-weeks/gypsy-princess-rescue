/* The Gypsy Princess Rescue Android WebView app. GPL-3.0-or-later. */
package com.carolweeks.gypsyprincessrescue;

import android.app.Activity;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.IOException;
import java.io.InputStream;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class MainActivity extends Activity {
    private static final String HOST = "appassets.gypsyprincess.local";
    private WebView web;
    private TextToSpeech tts;
    /** Host of the worldwide scoreboard from www/online.js; the only outside address the app may reach. */
    private String scoreHost = "";

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        web = new WebView(this);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setTextZoom(Math.round(getResources().getConfiguration().fontScale * 100));
        scoreHost = readScoreHost();
        web.setWebViewClient(new AssetClient());
        web.addJavascriptInterface(new SpeechBridge(), "AppNative");
        setContentView(web);
        tts = new TextToSpeech(this, result -> {
            if (result == TextToSpeech.SUCCESS) tts.setLanguage(Locale.getDefault());
        });
        if (state != null) web.restoreState(state);
        else web.loadUrl("https://" + HOST + "/www/index.html");
    }

    @Override protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        web.saveState(out);
    }

    @Override protected void onPause() {
        if (tts != null) tts.stop();
        if (web != null) web.onPause();
        super.onPause();
    }

    @Override protected void onDestroy() {
        if (tts != null) tts.shutdown();
        if (web != null) web.destroy();
        super.onDestroy();
    }

    private String readScoreHost() {
        try (InputStream in = getAssets().open("www/online.js")) {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            String text = new String(out.toByteArray(), StandardCharsets.UTF_8);
            Matcher m = Pattern.compile("ONLINE_SCOREBOARD_URL\\s*=\\s*\"https://([^/\":]+)").matcher(text);
            return m.find() ? m.group(1) : "";
        } catch (IOException e) {
            return "";
        }
    }

    private class SpeechBridge {
        @JavascriptInterface public void speak(String text, float rate, boolean urgent) {
            if (tts == null) return;
            tts.setSpeechRate(Math.max(0.5f, Math.min(2.0f, rate)));
            tts.speak(text, urgent ? TextToSpeech.QUEUE_FLUSH : TextToSpeech.QUEUE_ADD, null, "realm-story");
        }
        @JavascriptInterface public void stop() { if (tts != null) tts.stop(); }
    }

    private class AssetClient extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
            String host = req.getUrl().getHost();
            // Let the worldwide scoreboard through over HTTPS; block every other outside address.
            if (!scoreHost.isEmpty() && scoreHost.equals(host) && "https".equals(req.getUrl().getScheme())) return null;
            if (!HOST.equals(host))
                return new WebResourceResponse("text/plain", "utf-8", 403, "Blocked", null, null);
            String path = req.getUrl().getPath();
            if (path == null || path.contains(".."))
                return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, null);
            try {
                InputStream in = getAssets().open(path.substring(1));
                return new WebResourceResponse(mime(path), "utf-8", in);
            } catch (IOException e) {
                return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, null);
            }
        }

        @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest req) {
            return !HOST.equals(req.getUrl().getHost());
        }

        private String mime(String path) {
            if (path.endsWith(".html")) return "text/html";
            if (path.endsWith(".js")) return "application/javascript";
            if (path.endsWith(".css")) return "text/css";
            if (path.endsWith(".webmanifest")) return "application/manifest+json";
            if (path.endsWith(".ogg")) return "audio/ogg";
            return "application/octet-stream";
        }
    }
}
