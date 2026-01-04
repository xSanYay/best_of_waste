/**
 * Genesis Bharat - Main Application JavaScript
 */

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// Language translations
const TRANSLATIONS = {
    kn: {
        dashboard: 'ಡ್ಯಾಶ್‌ಬೋರ್ಡ್',
        totalWeightSold: 'ಒಟ್ಟು ತೂಕ ಮಾರಾಟ',
        totalRevenue: 'ಒಟ್ಟು ಆದಾಯ',
        zabaanScore: 'ಜಬಾನ್ ಸ್ಕೋರ್',
        carbonCredits: 'ಕಾರ್ಬನ್ ಕ್ರೆಡಿಟ್‌ಗಳು',
        greenWallet: 'ಹಸಿರು ವಾಲೆಟ್',
        scanScrap: 'ಸ್ಕ್ರಾಪ್ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ',
        history: 'ಇತಿಹಾಸ',
        settings: 'ಸೆಟ್ಟಿಂಗ್‌ಗಳು',
        kg: 'ಕೆಜಿ',
        greenWarrior: 'ಹಸಿರು ಯೋಧ'
    },
    hi: {
        dashboard: 'डैशबोर्ड',
        totalWeightSold: 'कुल वजन बेचा',
        totalRevenue: 'कुल राजस्व',
        zabaanScore: 'ज़बान स्कोर',
        carbonCredits: 'कार्बन क्रेडिट',
        greenWallet: 'ग्रीन वॉलेट',
        scanScrap: 'स्क्रैप स्कैन करें',
        history: 'इतिहास',
        settings: 'सेटिंग्स',
        kg: 'किग्रा',
        greenWarrior: 'ग्रीन वॉरियर'
    },
    ta: {
        dashboard: 'டாஷ்போர்டு',
        totalWeightSold: 'விற்கப்பட்ட மொத்த எடை',
        totalRevenue: 'மொத்த வருவாய்',
        zabaanScore: 'ஜபான் ஸ்கோர்',
        carbonCredits: 'கார்பன் கிரெடிட்ஸ்',
        greenWallet: 'பச்சை பணப்பை',
        scanScrap: 'ஸ்கிராப் ஸ்கேன்',
        history: 'வரலாறு',
        settings: 'அமைப்புகள்',
        kg: 'கிகி',
        greenWarrior: 'பச்சை போர்வீரன்'
    },
    ml: {
        dashboard: 'ഡാഷ്‌ബോർഡ്',
        totalWeightSold: 'വിറ്റ മൊത്തം ഭാരം',
        totalRevenue: 'മൊത്തം വരുമാനം',
        zabaanScore: 'സബാൻ സ്കോർ',
        carbonCredits: 'കാർബൺ ക്രെഡിറ്റുകൾ',
        greenWallet: 'ഗ്രീൻ വാലറ്റ്',
        scanScrap: 'സ്ക്രാപ്പ് സ്കാൻ',
        history: 'ചരിത്രം',
        settings: 'ക്രമീകരണങ്ങൾ',
        kg: 'കിഗ്ര',
        greenWarrior: 'ഗ്രീൻ വാരിയർ'
    },
    mr: {
        dashboard: 'डॅशबोर्ड',
        totalWeightSold: 'एकूण वजन विकले',
        totalRevenue: 'एकूण महसूल',
        zabaanScore: 'जबान स्कोर',
        carbonCredits: 'कार्बन क्रेडिट्स',
        greenWallet: 'ग्रीन वॉलेट',
        scanScrap: 'स्क्रॅप स्कॅन करा',
        history: 'इतिहास',
        settings: 'सेटिंग्ज',
        kg: 'किलो',
        greenWarrior: 'ग्रीन वॉरियर'
    },
    te: {
        dashboard: 'డ్యాష్‌బోర్డ్',
        totalWeightSold: 'మొత్తం బరువు అమ్మారు',
        totalRevenue: 'మొత్తం ఆదాయం',
        zabaanScore: 'జబాన్ స్కోర్',
        carbonCredits: 'కార్బన్ క్రెడిట్లు',
        greenWallet: 'గ్రీన్ వాలెట్',
        scanScrap: 'స్క్రాప్ స్కాన్',
        history: 'చరిత్ర',
        settings: 'సెట్టింగులు',
        kg: 'కేజీ',
        greenWarrior: 'గ్రీన్ వారియర్'
    },
    en: {
        dashboard: 'Dashboard',
        totalWeightSold: 'Total Weight Sold',
        totalRevenue: 'Total Revenue',
        zabaanScore: 'Zabaan Score',
        carbonCredits: 'Carbon Credits',
        greenWallet: 'Green Wallet',
        scanScrap: 'Scan Scrap',
        history: 'History',
        settings: 'Settings',
        kg: 'kg',
        greenWarrior: 'Green Warrior'
    }
};

// Get current language
function getCurrentLanguage() {
    return localStorage.getItem('genesis_language') || 'hi';
}

// Get translation
function t(key) {
    const lang = getCurrentLanguage();
    return TRANSLATIONS[lang]?.[key] || TRANSLATIONS['en'][key] || key;
}

// Apply translations to page
function applyTranslations() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        el.textContent = t(key);
    });
}

// API Helper functions
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });

        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API Call failed:', error);
        throw error;
    }
}

// Analyze scrap image
async function analyzeScrap(imageFile, weight, latitude = null, longitude = null) {
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('weight_kg', weight);
    if (latitude) formData.append('latitude', latitude);
    if (longitude) formData.append('longitude', longitude);

    const response = await fetch(`${API_BASE_URL}/scrap/analyze`, {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        throw new Error('Analysis failed');
    }

    return await response.json();
}

// Create listing
async function createListing(imageFile, weight, sellerId, latitude = null, longitude = null) {
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('weight_kg', weight);
    formData.append('seller_id', sellerId);
    if (latitude) formData.append('latitude', latitude);
    if (longitude) formData.append('longitude', longitude);

    const response = await fetch(`${API_BASE_URL}/scrap/listing`, {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        throw new Error('Listing creation failed');
    }

    return await response.json();
}

// Get user location
function getUserLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error('Geolocation not supported'));
            return;
        }

        navigator.geolocation.getCurrentPosition(
            position => resolve({
                latitude: position.coords.latitude,
                longitude: position.coords.longitude
            }),
            error => reject(error),
            { enableHighAccuracy: true, timeout: 10000 }
        );
    });
}

// Format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0
    }).format(amount);
}

// Format weight
function formatWeight(kg) {
    if (kg >= 1000) {
        return `${(kg / 1000).toFixed(1)} T`;
    }
    return `${kg.toFixed(1)} ${t('kg')}`;
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = 'toast';
    toast.textContent = message;
    toast.style.borderColor = type === 'error' ? '#e74c3c' : 'var(--primary)';

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Generate WhatsApp share link
function getWhatsAppShareLink(certificateUrl, text) {
    const encodedText = encodeURIComponent(text);
    return `https://wa.me/?text=${encodedText}`;
}

// Initialize page
document.addEventListener('DOMContentLoaded', () => {
    applyTranslations();
});

// Export functions for use in other scripts
window.GenesisApp = {
    t,
    apiCall,
    analyzeScrap,
    createListing,
    getUserLocation,
    formatCurrency,
    formatWeight,
    showToast,
    getWhatsAppShareLink,
    getCurrentLanguage,
    applyTranslations,
    API_BASE_URL
};
