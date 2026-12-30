package ai.kael.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import android.content.Context;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.FrameLayout;
import android.widget.Toast;
import android.net.Uri;

public class MainActivity extends Activity {
    private static final String PREFS = "kael_settings";
    private static final String SERVER = "server_url";
    private static final String DEFAULT_SERVER = "https://kael-ai.onrender.com";
    private SharedPreferences prefs;
    private FrameLayout root;
    private WebView webView;
    private ProgressBar progress;

    private int dp(float value) { return (int)(value * getResources().getDisplayMetrics().density + 0.5f); }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.rgb(8, 13, 29));
        getWindow().setNavigationBarColor(Color.rgb(8, 13, 29));
        prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
        String url = prefs.getString(SERVER, DEFAULT_SERVER);
        if (url == null || url.trim().isEmpty()) url = DEFAULT_SERVER;
        openApp(url);
    }

    private GradientDrawable rounded(int color, int radius) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color); d.setCornerRadius(dp(radius)); return d;
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private void showSetup() {
        root = new FrameLayout(this);
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{Color.rgb(8,13,29), Color.rgb(19,31,62), Color.rgb(13,20,42)}));
        LinearLayout panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(28), dp(34), dp(28), dp(30));
        panel.setBackground(rounded(Color.rgb(20,29,53), 26));
        FrameLayout.LayoutParams pp = new FrameLayout.LayoutParams(-1, -2, Gravity.CENTER);
        pp.setMargins(dp(22), dp(20), dp(22), dp(20));
        root.addView(panel, pp);

        TextView mark = text("K✦", 48, Color.rgb(112,190,255), true);
        mark.setGravity(Gravity.CENTER);
        panel.addView(mark, new LinearLayout.LayoutParams(-1, dp(76)));
        TextView title = text("KAEL AI", 27, Color.WHITE, true);
        title.setGravity(Gravity.CENTER);
        panel.addView(title);
        TextView subtitle = text("Your multimodal AI workspace", 14, Color.rgb(173,190,220), false);
        subtitle.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-1, -2);
        sp.bottomMargin = dp(28); panel.addView(subtitle, sp);

        TextView label = text("رابط خادم Kael-AI", 14, Color.WHITE, true);
        panel.addView(label);
        EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setTextColor(Color.WHITE);
        input.setHintTextColor(Color.rgb(143,160,190));
        input.setHint("https://your-kael-ai-server");
        input.setText(prefs.getString(SERVER, DEFAULT_SERVER));
        input.setPadding(dp(14), dp(12), dp(14), dp(12));
        input.setBackground(rounded(Color.rgb(10,17,35), 14));
        LinearLayout.LayoutParams ip = new LinearLayout.LayoutParams(-1, dp(54));
        ip.topMargin = dp(10); ip.bottomMargin = dp(18); panel.addView(input, ip);

        Button connect = new Button(this);
        connect.setText("اتصال وفتح Kael AI");
        connect.setTextColor(Color.WHITE);
        connect.setAllCaps(false);
        connect.setTextSize(16);
        connect.setBackground(rounded(Color.rgb(36,126,232), 14));
        panel.addView(connect, new LinearLayout.LayoutParams(-1, dp(54)));
        TextView note = text("يتطلب التطبيق خادماً منشوراً لمنصة Kael-AI. أدخل رابط Gradio أو رابط الاستضافة عبر HTTPS.", 12,
                Color.rgb(173,190,220), false);
        note.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams np = new LinearLayout.LayoutParams(-1, -2);
        np.topMargin = dp(18); panel.addView(note, np);

        connect.setOnClickListener(v -> {
            String value = input.getText().toString().trim();
            if (!validUrl(value)) {
                Toast.makeText(this, "أدخل رابطاً صحيحاً يبدأ بـ https://", Toast.LENGTH_LONG).show();
                return;
            }
            prefs.edit().putString(SERVER, value).apply();
            ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE))
                    .hideSoftInputFromWindow(input.getWindowToken(), 0);
            openApp(value);
        });
        setContentView(root);
    }

    private boolean validUrl(String value) {
        try {
            Uri uri = Uri.parse(value);
            return ("https".equalsIgnoreCase(uri.getScheme()) || "http".equalsIgnoreCase(uri.getScheme()))
                    && uri.getHost() != null && !uri.getHost().isEmpty();
        } catch (Exception e) { return false; }
    }

    private void openApp(String url) {
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(8,13,29));
        webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.getSettings().setDomStorageEnabled(true);
        webView.getSettings().setAllowFileAccess(false);
        webView.getSettings().setAllowContentAccess(false);
        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                String host = uri.getHost();
                if (host != null && (uri.getScheme().equals("https") || uri.getScheme().equals("http"))) return false;
                return true;
            }
            @Override public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                progress.setVisibility(View.VISIBLE);
            }
            @Override public void onPageFinished(WebView view, String url) { progress.setVisibility(View.GONE); }
        });
        root.addView(webView, new FrameLayout.LayoutParams(-1, -1));
        progress = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal);
        progress.setIndeterminate(true);
        FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(-1, dp(3), Gravity.TOP);
        root.addView(progress, lp);
        setContentView(root);
        webView.loadUrl(url);
    }

    private void showSettings() {
        EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setText(prefs.getString(SERVER, DEFAULT_SERVER));
        new AlertDialog.Builder(this).setTitle("إعدادات اتصال Kael AI").setView(input)
            .setPositiveButton("حفظ وإعادة الاتصال", (d, w) -> {
                String value = input.getText().toString().trim();
                if (validUrl(value)) {
                    prefs.edit().putString(SERVER, value).apply();
                    openApp(value);
                } else Toast.makeText(this, "الرابط غير صحيح", Toast.LENGTH_SHORT).show();
            })
            .setNegativeButton("إلغاء", null).show();
    }

    @Override public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else if (webView != null) showSettings();
        else super.onBackPressed();
    }
}
