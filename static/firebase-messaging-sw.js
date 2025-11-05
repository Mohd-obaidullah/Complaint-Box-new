/* global importScripts, firebase */
// Firebase Messaging service worker for foreground/background notifications
importScripts('https://www.gstatic.com/firebasejs/12.5.0/firebase-app-compat.js');
importScripts('https://www.gstatic.com/firebasejs/12.5.0/firebase-messaging-compat.js');

// The web config is initialized in main page; in compat SW we need app init again.
// Update these with your actual Firebase web app config or inject via build.
self.firebaseConfig = self.firebaseConfig || {
  apiKey: "AIzaSyB3NyqqBJG8IQw5H38XIZvEyBIUPeTdddw",
  authDomain: "complaintbox09-9e105.firebaseapp.com",
  projectId: "complaintbox09-9e105",
  storageBucket: "complaintbox09-9e105.firebasestorage.app",
  messagingSenderId: "216881556675",
  appId: "1:216881556675:web:caa314aab341d8aa2a8676"
};

try {
  firebase.initializeApp(self.firebaseConfig);
  const messaging = firebase.messaging();
  messaging.onBackgroundMessage((payload) => {
    const notificationTitle = (payload.notification && payload.notification.title) || 'Notification';
    const notificationOptions = {
      body: (payload.notification && payload.notification.body) || '',
      icon: '/static/icons/icon-192.png'
    };
    self.registration.showNotification(notificationTitle, notificationOptions);
  });
} catch (e) {
  // SW init fail silently
}


