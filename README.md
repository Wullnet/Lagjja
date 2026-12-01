# Lagjja – aplikacion nativ (iOS / Android) dhe web

I gjithë aplikacioni është një skedar: `www/index.html`. I njëjti skedar punon:

- **Në web** – hape në shfletues, ose vendose në çdo host me HTTPS (Vercel, Netlify, GitHub Pages).
  Nga HTTPS mund të instalohet në ekranin kryesor (iPhone: Shpërndaj → "Add to Home Screen";
  Android: ⋮ → "Install app").
- **Si aplikacion nativ** – përmes Capacitor, i cili e mbështjell faqen në një projekt Xcode dhe Android Studio.

## Çfarë të duhet

- Node.js 24 ose më i ri (kërkesë e Capacitor 9)
- Për iOS: një Mac me Xcode
- Për Android: Android Studio

## Hapat

Projektet nativ `ios/` dhe `android/` janë krijuar tashmë, me lejet për kamerën dhe GPS-in të shtuara.

```bash
npm install
npx cap sync           # kopjon www/ në të dy projektet
npx cap open ios       # hap Xcode → zgjidh pajisjen → Run
npx cap open android   # hap Android Studio → Run
```

Sa herë që ndryshon `www/index.html`, ekzekuto `npx cap sync`.

Lejet e përdorura: kamera (foto e problemit), fotot, dhe vendndodhja (GPS) – te
`ios/App/App/Info.plist` dhe `android/app/src/main/AndroidManifest.xml`.

Për ta publikuar në App Store / Google Play: ndrysho `appId` (`com.lagjja.app`) te
`capacitor.config.json` me domenin tënd, pastaj nënshkruaj aplikacionin në Xcode / Android Studio.

## Hapat e ardhshëm për versionin e plotë

- Njoftimet push: `@capacitor/push-notifications` (APNs për iOS, Firebase për Android).
- Të dhënat reale: backend (FastAPI + PostgreSQL/PostGIS sipas konceptit) në vend të të dhënave ilustruese në skedar.
- Ikona dhe splash nativ: `@capacitor/assets`.

Shifrat në këtë prototip janë ilustruese.

---

**English, in short:** `www/index.html` is the whole app. The `ios/` and `android/` projects are already generated with camera and location permissions. Run `npm install`, `npx cap sync`, then `npx cap open ios` / `npx cap open android` and press Run. Requires Node 24+ (Capacitor 9), Xcode on a Mac for iOS, Android Studio for Android.
