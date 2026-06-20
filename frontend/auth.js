import { initializeApp } from 'https://www.gstatic.com/firebasejs/12.14.0/firebase-app.js';
import {
  getAuth,
  onAuthStateChanged,
  signOut,
} from 'https://www.gstatic.com/firebasejs/12.14.0/firebase-auth.js';

const firebaseConfig = {
  apiKey:            'AIzaSyB3Bh0qCkZSD9IFBK2GsN-_jMNpEO4gdo0',
  authDomain:        'social-platform-6b759.firebaseapp.com',
  projectId:         'social-platform-6b759',
  storageBucket:     'social-platform-6b759.firebasestorage.app',
  messagingSenderId: '7362063813',
  appId:             '1:7362063813:web:004d00f1f36b6d14bfafac',
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);

/**
 * Waits for Firebase auth state to initialize.
 * Resolves with the current user, or redirects to auth.html if not logged in.
 */
export function requireAuth() {
  return new Promise((resolve) => {
    const unsubscribe = onAuthStateChanged(auth, (user) => {
      unsubscribe();
      if (!user) {
        window.location.href = 'auth.html';
      } else {
        resolve(user);
      }
    });
  });
}

/**
 * Returns the current user's Firebase ID token.
 * requireAuth() must have resolved before this is called,
 * so auth.currentUser is always non-null here.
 * Reads currentUser directly — no onAuthStateChanged — to avoid
 * triggering auth-state events that could cause unintended re-renders.
 */
export async function getToken() {
  const user = auth.currentUser;
  if (!user) throw new Error('No authenticated user');
  return user.getIdToken();
}

/**
 * Signs the current user out and redirects to auth.html.
 */
export async function logout() {
  await signOut(auth);
  window.location.href = 'auth.html';
}
