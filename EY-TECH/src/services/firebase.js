// Firebase configuration for NBFC CRM system
import { initializeApp } from "firebase/app";
import { getFirestore } from "firebase/firestore";
import { getAuth } from "firebase/auth";
import { getAnalytics } from "firebase/analytics";

const firebaseConfig = {
  apiKey: "AIzaSyDQepYxBX1M6fIH1gV32jyp0nHKdyZl7VE",
  authDomain: "maxbot-9cb66.firebaseapp.com",
  projectId: "maxbot-9cb66",
  storageBucket: "maxbot-9cb66.firebasestorage.app",
  messagingSenderId: "125906531374",
  appId: "1:125906531374:web:29bff80b39069d9e49dbbf",
  measurementId: "G-CC315V013V"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize Firebase services
export const db = getFirestore(app);
export const auth = getAuth(app);
export const analytics = getAnalytics(app);

export default app;