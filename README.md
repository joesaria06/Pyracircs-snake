# Pyracircs snake (Android APK)

A lightweight, offline-first Android WebView wrapper for **Pyracircs snake**, configured with a GitHub Actions workflow that builds a signed, installable APK in the cloud — no heavy local Android SDK installs required.

## Quick start (Get your APK)

1. Create a new GitHub repository and push this folder:
   ```bash
   cd pyracircs-snake
   git init -b main
   git add .
   git commit -m "Initial commit: Pyracircs snake Android app"
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. Open the **Actions** tab on GitHub and wait ~1–2 minutes for **Build Pyracircs snake APK** to finish.
3. Download **`Pyracircs-snake-apk`** from the workflow run's **Artifacts** section.
4. Extract and tap **`Pyracircs-snake.apk`** on your Android phone to install (allow "Install unknown apps" if prompted).

> **Tip:** Tag a release (`git tag v1.0.0 && git push origin v1.0.0`) to automatically publish a GitHub Release with `Pyracircs-snake.apk` attached directly (no zip extraction needed).

## Optional: Permanent release signing key

Without secrets, GitHub Actions signs the APK with the temporary debug key so your first build works immediately. For permanent updates (installing newer versions over the old one without uninstalling), generate a release keystore once and add these 4 repository secrets under **Settings → Secrets and variables → Actions**:

```bash
keytool -genkeypair -v -keystore pyracircs-release.jks \
  -keyalg RSA -keysize 2048 -validity 10000 -alias pyracircs
base64 -w 0 pyracircs-release.jks > keystore.b64
```

| Secret name | Value |
| --- | --- |
| `KEYSTORE_BASE64` | Contents of `keystore.b64` |
| `KEYSTORE_PASSWORD` | Keystore password you chose |
| `KEY_ALIAS` | `pyracircs` |
| `KEY_PASSWORD` | Key password you chose |

Keep `pyracircs-release.jks` safe and never commit it to git (it's already in `.gitignore`).

## Project layout

- `app/src/main/assets/index.html` — The complete game (edit this to tweak gameplay/UI)
- `app/src/main/java/com/pyracircs/snake/MainActivity.java` — Native Android WebView shell (offline, portrait lock, haptics, dark status bar, double-back exit)
- `app/src/main/res/mipmap-*` — App launcher icons & adaptive foreground icons
- `.github/workflows/build-apk.yml` — Cloud APK builder
