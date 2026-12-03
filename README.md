# expo-dev-launcher: one unanswered request blocks every later URL (Android)

A blank app (`npx create-expo-app@latest --template blank@sdk-58`) with `expo-dev-client` added. Nothing else is changed.

On Android, if the development client opens a server URL that accepts the connection but never answers,
the launcher stays in its "loading" state forever. It then ignores every later URL, including a working
dev server, until the app is force-stopped.

`never-responds.py` plays that server: it accepts TCP connections and never sends a byte. In real use the
same thing happens when a dev server's address is still reachable but the server has stopped answering
(a stale QR code, a suspended machine, a VPN or port forward that accepts and drops).

## Steps

Tested with Expo SDK 58.1.1, expo-dev-launcher 58.1.0, react-native 0.88.1, Android emulator (API 36).

1. Install and build the development client on an Android emulator:

   ```sh
   npm install
   npx expo run:android --no-bundler
   ```

   With more than one device connected, add `--device <emulator name>`, and add `-s <serial>` to the `adb` commands below.

2. In one terminal, start Metro: `npx expo start --port 8195`
3. In another terminal, start the server that never answers: `python3 never-responds.py 8197`
4. Open the working server once, to see that the app loads:

   ```sh
   adb shell am start -a android.intent.action.VIEW -d 'devlauncherrepro://expo-development-client/?url=http%3A%2F%2F10.0.2.2%3A8195'
   ```

   Metro logs `Android Bundled`.

5. Open the server that never answers:

   ```sh
   adb shell am start -a android.intent.action.VIEW -d 'devlauncherrepro://expo-development-client/?url=http%3A%2F%2F10.0.2.2%3A8197'
   ```

   `never-responds.py` logs a connection. The app screen goes blank (the previous app was torn down).

6. Open the working server again (the command from step 4), after a few seconds or after several minutes.

**Expected:** the app loads from Metro, or the first load fails with an error after a while so the next URL can load.

**Actual:** nothing happens. Metro gets no request, no error is shown, and nothing is logged. Every later URL is
ignored the same way until `adb shell am force-stop com.example.devlauncherrepro`.

## Why

`DevLauncherController.loadApp` returns early while `appIsLoading` is true. The flag is cleared when the
load finishes or fails. The manifest request uses `OkHttpClientProvider.getOkHttpClient()`, whose connect,
read and write timeouts are all 0 (no timeout), so a request to a server that never answers never finishes
and never fails.
