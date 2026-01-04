// Firebase Configuration
const firebaseConfig = {
    apiKey: "AIzaSyAxLjStGj6GM7gvkgetE0G_rNFIMSDZuGA",
    authDomain: "hackathom-92583.firebaseapp.com",
    projectId: "hackathom-92583",
    storageBucket: "hackathom-92583.firebasestorage.app",
    messagingSenderId: "487174558228",
    appId: "1:487174558228:web:8a123df6b466d8c5c38d01",
    measurementId: "G-WDYHFX0C7J"
};

// Initialize Firebase
firebase.initializeApp(firebaseConfig);

// Initialize Auth
const auth = firebase.auth();
auth.languageCode = 'it'; // Will be updated based on user selection

// Recaptcha verifier holder
window.recaptchaVerifier = null;

// Initialize Recaptcha
function initRecaptcha(elementId) {
    if (!window.recaptchaVerifier) {
        window.recaptchaVerifier = new firebase.auth.RecaptchaVerifier(elementId, {
            'size': 'invisible',
            'callback': (response) => {
                // reCAPTCHA solved, allow signInWithPhoneNumber.
                console.log("Recaptcha verified");
            }
        });
    }
}
