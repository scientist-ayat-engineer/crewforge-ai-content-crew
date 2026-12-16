// Where the API lives.
//  - Vercel (frontend + API together) and the local backend: same origin, so API = "".
//  - Firebase Hosting serves only static files, so it calls the API deployed on Vercel.
//  - Opening the static files on a dev port (Live Server 5500) uses the local backend.
const VERCEL_API = "https://crewforge-ai-content-crew.vercel.app"; // replace after your first Vercel deploy
const host = location.hostname;
window.CREWFORGE_API = ["5500", "5501", "3000", "8080"].includes(location.port)
  ? "http://localhost:8000"
  : host.endsWith(".web.app") || host.endsWith(".firebaseapp.com")
    ? VERCEL_API
    : "";
