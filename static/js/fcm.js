// FCM web client bootstrap: initializes Firebase Messaging, registers SW, and saves token

// Only run for logged-in users and when a VAPID key is configured
const isLoggedIn = Boolean(window.APP_CONTEXT && window.APP_CONTEXT.loggedIn);
const vapidKey = (typeof window.FIREBASE_VAPID_KEY !== 'undefined') ? window.FIREBASE_VAPID_KEY : '';

if (isLoggedIn && vapidKey) {
  (async () => {
    try {
      // Dynamically import Firebase modules
      const [{ initializeApp }, { getMessaging, getToken, isSupported, onMessage }] = await Promise.all([
        import('https://www.gstatic.com/firebasejs/12.5.0/firebase-app.js'),
        import('https://www.gstatic.com/firebasejs/12.5.0/firebase-messaging.js')
      ]);

      // Firebase config is duplicated here to ensure this module is self-contained
      const firebaseConfig = {
        apiKey: 'AIzaSyB3NyqqBJG8IQw5H38XIZvEyBIUPeTdddw',
        authDomain: 'complaintbox09-9e105.firebaseapp.com',
        projectId: 'complaintbox09-9e105',
        storageBucket: 'complaintbox09-9e105.firebasestorage.app',
        messagingSenderId: '216881556675',
        appId: '1:216881556675:web:caa314aab341d8aa2a8676'
      };

      // Abort if messaging isn't supported (e.g., in some browsers/incognito)
      const supported = await isSupported().catch(() => false);
      if (!supported) return;

      // Register service worker (must be under /static for current file placement)
      if (!('serviceWorker' in navigator)) return;
      const swRegistration = await navigator.serviceWorker.register('/static/firebase-messaging-sw.js', { scope: '/static/' });

      // Initialize Firebase and Messaging
      const app = initializeApp(firebaseConfig);
      const messaging = getMessaging(app);

      // Request permission if needed
      const permission = await Notification.requestPermission();
      if (permission !== 'granted') return;

      // Get current FCM token
      const token = await getToken(messaging, { vapidKey, serviceWorkerRegistration: swRegistration }).catch(() => null);
      if (!token) return;

      // Send token to backend for the logged-in user
      await fetch('/fcm/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token })
      }).catch(() => {});

      // Foreground message handler: show a simple toast-like alert fallback
      onMessage(messaging, (payload) => {
        try {
          const title = payload?.notification?.title || 'Notification';
          const body = payload?.notification?.body || '';
          // Best-effort UI hint; real apps should render a toast.
          if (document.hasFocus()) {
            // No-op; we could integrate with your existing dropdown if desired
            // Optionally reload notifications list to reflect new server-side rows
            if (typeof window.loadNotifications === 'function') {
              window.loadNotifications();
            }
          } else if (swRegistration?.showNotification) {
            swRegistration.showNotification(title, { body });
          }
        } catch (_) {}
      });
    } catch (_) {
      // Silent fail to avoid disrupting the app
    }
  })();
}


