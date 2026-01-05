// Firebase Configuration & Initialization
window.firebaseReady = (async () => {
    try {
        // Fetch config from backend (environment variables)
        const response = await fetch('/auth/firebase-config');
        if (!response.ok) throw new Error('Failed to fetch config');

        const config = await response.json();

        if (!config.apiKey) {
            console.warn("Firebase Config missing from server environment.");
            return;
        }

        firebase.initializeApp(config);

        // Initialize Auth
        window.auth = firebase.auth();
        console.log("Firebase initialized securely");
    } catch (e) {
        console.error("Firebase init failed: ", e);
    }
})();

// Recaptcha verifier holder
window.recaptchaVerifier = null;

// Initialize Recaptcha
window.initRecaptcha = async function (elementId) {
    // Wait for Firebase to initialize
    await window.firebaseReady;

    if (!window.recaptchaVerifier && firebase.auth) {
        window.recaptchaVerifier = new firebase.auth.RecaptchaVerifier(elementId, {
            'size': 'invisible',
            'callback': (response) => {
                // reCAPTCHA solved
                console.log("Recaptcha verified");
            }
        });
    }
};
