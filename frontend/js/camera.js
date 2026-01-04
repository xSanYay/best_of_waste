/**
 * Genesis Bharat - Camera and Scanning Module
 */

let videoStream = null;
let videoElement = null;

// Start camera
async function startCamera() {
    try {
        const video = document.getElementById('video-preview');
        const placeholder = document.getElementById('camera-placeholder');

        if (!video) return;

        // Get camera stream
        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: 'environment', // Prefer back camera
                width: { ideal: 1280 },
                height: { ideal: 720 }
            }
        });

        videoStream = stream;
        videoElement = video;

        video.srcObject = stream;
        video.style.display = 'block';
        placeholder.style.display = 'none';

        await video.play();

    } catch (error) {
        console.error('Camera access failed:', error);
        alert('Camera access denied. Please enable camera permissions.');
    }
}

// Stop camera
function stopCamera() {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
    }

    if (videoElement) {
        videoElement.srcObject = null;
        videoElement.style.display = 'none';
    }

    const placeholder = document.getElementById('camera-placeholder');
    if (placeholder) {
        placeholder.style.display = 'block';
    }
}

// Capture photo from video
function capturePhoto() {
    if (!videoElement || !videoStream) {
        console.error('Camera not active');
        return null;
    }

    const canvas = document.createElement('canvas');
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;

    const ctx = canvas.getContext('2d');
    ctx.drawImage(videoElement, 0, 0);

    // Convert to blob
    return new Promise((resolve) => {
        canvas.toBlob((blob) => {
            resolve(blob);
        }, 'image/jpeg', 0.9);
    });
}

// Extract EXIF geotag from image
async function extractGeotag(file) {
    return new Promise((resolve) => {
        // Using simple EXIF extraction
        // In production, use exif-js library
        const reader = new FileReader();

        reader.onload = function (e) {
            const view = new DataView(e.target.result);

            // Check for JPEG
            if (view.getUint16(0, false) !== 0xFFD8) {
                resolve(null);
                return;
            }

            // Simple EXIF parsing (for demo)
            // In production, use a proper EXIF library
            resolve(null);
        };

        reader.onerror = () => resolve(null);
        reader.readAsArrayBuffer(file);
    });
}

// Get device location as fallback
async function getDeviceLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error('Geolocation not supported'));
            return;
        }

        navigator.geolocation.getCurrentPosition(
            (position) => {
                resolve({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy
                });
            },
            (error) => {
                console.warn('Location error:', error);
                resolve(null);
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 60000
            }
        );
    });
}

// Process image for upload
async function processImageForUpload(file) {
    // Get location from EXIF or device
    let location = await extractGeotag(file);

    if (!location) {
        location = await getDeviceLocation();
    }

    return {
        file: file,
        location: location
    };
}

// Resize image if too large
async function resizeImage(file, maxWidth = 1200, maxHeight = 1200) {
    return new Promise((resolve) => {
        const img = new Image();
        img.onload = () => {
            let { width, height } = img;

            // Calculate new dimensions
            if (width > maxWidth || height > maxHeight) {
                const ratio = Math.min(maxWidth / width, maxHeight / height);
                width = Math.round(width * ratio);
                height = Math.round(height * ratio);
            }

            // Create canvas and resize
            const canvas = document.createElement('canvas');
            canvas.width = width;
            canvas.height = height;

            const ctx = canvas.getContext('2d');
            ctx.drawImage(img, 0, 0, width, height);

            canvas.toBlob((blob) => {
                resolve(new File([blob], file.name, { type: 'image/jpeg' }));
            }, 'image/jpeg', 0.85);
        };

        img.src = URL.createObjectURL(file);
    });
}

// Export functions
window.CameraModule = {
    startCamera,
    stopCamera,
    capturePhoto,
    getDeviceLocation,
    processImageForUpload,
    resizeImage
};
