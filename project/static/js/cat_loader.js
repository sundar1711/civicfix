/* VHNSNC Complaint Portal - Glowing College Emblem Loader Component */

document.addEventListener('DOMContentLoaded', () => {
    const loaderScreen = document.getElementById('logo-loader-screen');
    if (loaderScreen) {
        setTimeout(() => {
            loaderScreen.classList.add('hidden');
            setTimeout(() => {
                loaderScreen.style.display = 'none';
            }, 600);
        }, 1200);
    }
});
