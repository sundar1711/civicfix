/* VHNSNC Complaint Portal - English & Tamil Bilingual Translations Dictionary */

const i18n_translations = {
    en: {
        title: "VHNSNC (Civic Fix) Complaint Portal",
        tagline: "Report. Track. Resolve.",
        loginBtn: "Login",
        registerBtn: "Register",
        logoutBtn: "Logout",
        heroBadge: "🏛️ Virudhunagar Hindu Nadars' Senthikumara Nadar College",
        heroHeading: "Campus Facility & Maintenance Portal",
        heroSub: "Report any campus issue in plain text. AI automatically classifies your complaint, calculates SLA target resolution time, detects duplicates, and assigns the best maintenance technician.",
        
        // Features
        feat1: "📷 Submit a complaint with photo, location & category in seconds",
        feat2: "🤖 AI instantly classifies and prioritizes your issue",
        feat3: "📧 Get email updates from submission to resolution",
        feat4: "💬 Ask our chatbot for your complaint status anytime",
        feat5: "🌐 Use the portal in English or Tamil",
        feat6: "📊 Admins get a live dashboard with reports & SLA tracking",
        
        // Complaint Form
        submitComplaintTitle: "+ Register a Campus Complaint",
        complaintTitleLabel: "Complaint Title",
        complaintTitleHolder: "e.g. Projector not working in 3rd BCA Classroom",
        descriptionLabel: "Detailed Description",
        descriptionHolder: "Describe the issue in your own words...",
        locationLabel: "Campus Location",
        locationHolder: "Building / Floor / Room Number (e.g. Main Block Room 204)",
        categoryLabel: "Category (AI Suggested)",
        priorityLabel: "Priority SLA",
        uploadLabel: "Upload Photo (Optional)",
        aiPreviewTitle: "✨ AI Instant Prediction & Auto-Assignment",
        submitBtn: "Submit Ticket Now",
        
        // User Dashboard
        myComplaintsTitle: "My Complaint History & Live Tracking",
        ticketId: "Ticket ID",
        date: "Date",
        category: "Category",
        priority: "Priority",
        location: "Location",
        status: "Status",
        assignedStaff: "Assigned Staff",
        action: "Action",
        confirmResolution: "Confirm & Rate Issue",
        
        // Admin Dashboard
        adminDashTitle: "Campus Maintenance Operations Center",
        totalComplaints: "Total Complaints",
        newTickets: "New Tickets",
        assignedTickets: "Assigned",
        inProgressTickets: "In Progress",
        waitingTickets: "Pending Confirmation",
        resolvedTickets: "Resolved & Confirmed",
        overdueTickets: "Overdue SLA",
        criticalTickets: "Critical Priority",
        downloadReport: "📥 Download Report (CSV)",
        forwardReport: "✉️ Forward Report via Email",
        addStaffBtn: "➕ Add Maintenance Staff",
        adminAssistantTitle: "🤖 Admin AI Natural Language Assistant",
        adminQueryHolder: "Ask a natural language query (e.g., 'Show all unresolved high priority electrical complaints')",
        searchBtn: "Ask AI",
        staffWorkloadTitle: "Maintenance Staff Workload & Management",
        
        // Chatbot
        botTitle: "VHNSNC AI Assistant",
        botSub: "Grounded Live DB Support",
        botHolder: "Ask about complaint status...",
        send: "Send",
        
        // Footer
        footerText: "© 2026 Virudhunagar Hindu Nadars' Senthikumara Nadar College (VHNSNC). All rights reserved."
    },
    ta: {
        title: "வ.இ.நா.செ.நா. (Civic Fix) புகார் போர்ட்டல்",
        tagline: "புகாரளி. கண்கானி. தீர்வு காண்பாய்.",
        loginBtn: "உள்நுழைவு",
        registerBtn: "பதிவு செய்க",
        logoutBtn: "வெளியேறு",
        heroBadge: "🏛️ விருதுநகர் இந்து நாடார்கள் செந்தில்குமார நாடார் கல்லூரி",
        heroHeading: "வளாக வசதி மற்றும் பராமரிப்பு போர்ட்டல்",
        heroSub: "வளாகத்தின் எந்தவொரு பிரச்சனையும் எளிய தமிழில் அல்லது ஆங்கிலத்தில் புகாரளிக்கவும். செயற்கை நுண்ணறிவு (AI) தானாகவே வகைப் பிரித்து, முன்னுரிமை வழங்கி, பராமரிப்பு பணியாளரை நியமிக்கும்.",
        
        // Features
        feat1: "📷 புகைப்படம் மற்றும் இடத்துடன் நொடிகளில் புகாரளிக்கவும்",
        feat2: "🤖 AI உடனடியாக உங்கள் புகாரை வகைப்படுத்தி முன்னுரிமை அளிக்கிறது",
        feat3: "📧 புகாரளிப்பது முதல் தீர்வு வரை மின்னஞ்சல் அறிவிப்புகள் பெறுக",
        feat4: "💬 உங்கள் புகார் நிலையை சாட்பாட்டிடம் எப்போது வேண்டுமானாலும் கேட்கலாம்",
        feat5: "🌐 போர்ட்டலை ஆங்கிலம் அல்லது தமிழில் பயன்படுத்தலாம்",
        feat6: "📊 நிர்வாகிகளுக்கு நேரலை வரைபடம் மற்றும் SLA கண்காணிப்பு உள்ளது",
        
        // Complaint Form
        submitComplaintTitle: "+ வளாக புகார் பதிவு செய்யவும்",
        complaintTitleLabel: "புகாரின் தலைப்பு",
        complaintTitleHolder: "எ.கா. 3ம் BCA வகுப்பறையில் புரொஜெக்டர் இயங்கவில்லை",
        descriptionLabel: "விரிவான விளக்கம்",
        descriptionHolder: "பிரச்சனையை உங்கள் சொந்த வார்த்தைகளில் விவரிக்கவும்...",
        locationLabel: "வளாக இடம்",
        locationHolder: "கட்டிடம் / தளம் / அறை எண் (எ.கா. முதன்மை கட்டிடம் அறை 204)",
        categoryLabel: "பிரிவு (AI பரிந்துரைத்தது)",
        priorityLabel: "முன்னுரிமை (SLA)",
        uploadLabel: "புகைப்படம் பதிவேற்றவும் (விருப்பத்தேர்வு)",
        aiPreviewTitle: "✨ AI உடனடி கணிப்பு & தானியங்கு நியமனம்",
        submitBtn: "புகாரைச் சமர்ப்பிக்கவும்",
        
        // User Dashboard
        myComplaintsTitle: "எனது புகார்கள் வரலாறு மற்றும் நேரலை கண்காணிப்பு",
        ticketId: "புகார் எண்",
        date: "தேதி",
        category: "பிரிவு",
        priority: "முன்னுரிமை",
        location: "இடம்",
        status: "நிலை",
        assignedStaff: "நியமிக்கப்பட்ட பணியாளர்",
        action: "செயல்பாடு",
        confirmResolution: "தீர்வை உறுதிசெய்க",
        
        // Admin Dashboard
        adminDashTitle: "வளாக பராமரிப்பு செயல்பாட்டு மையம்",
        totalComplaints: "மொத்த புகார்கள்",
        newTickets: "புதிய புகார்கள்",
        assignedTickets: "ஒதுக்கப்பட்டவை",
        inProgressTickets: "செயல்பாட்டில் உள்ளது",
        waitingTickets: "உறுதிப்படுத்தல் நிலுவையில்",
        resolvedTickets: "தீர்வு காணப்பட்டவை",
        overdueTickets: "காலதாமதமான புகார்கள்",
        criticalTickets: "அவசர புகார்கள்",
        downloadReport: "📥 அறிக்கையைப் பதிவிறக்குக (CSV)",
        forwardReport: "✉️ அறிக்கையை மின்னஞ்சல் செய்க",
        addStaffBtn: "➕ பணியாளரைச் சேர்க்கவும்",
        adminAssistantTitle: "🤖 நிர்வாகி AI இயற்கை மொழி உதவி மையம்",
        adminQueryHolder: "கேள்வி கேட்கவும் (எ.கா. 'கடந்த 24 மணிநேரத்தில் தீர்க்கப்படாத மின்சார புகார்களைக் காட்டு')",
        searchBtn: "AI இடம் கேள்",
        staffWorkloadTitle: "பராமரிப்பு ஊழியர்களின் பணிச்சுமை",
        
        // Chatbot
        botTitle: "வ.இ.நா.செ.நா. AI உதவி மையம்",
        botSub: "நேரலை தரவுத்தள ஆதரவு",
        botHolder: "புகார் நிலை பற்றி கேட்கவும்...",
        send: "அனுப்பு",
        
        // Footer
        footerText: "© 2026 விருதுநகர் இந்து நாடார்கள் செந்தில்குமார நாடார் கல்லூரி. அனைத்து உரிமைகளும் பாதுகாக்கப்பட்டவை."
    }
};

let currentLang = 'en';

function toggleLanguage() {
    currentLang = (currentLang === 'en') ? 'ta' : 'en';
    const langBtn = document.getElementById('lang-toggle-btn');
    if (langBtn) {
        langBtn.innerText = (currentLang === 'en') ? 'EN | TA' : 'தமிழ் | EN';
    }
    applyLanguage(currentLang);
}

function applyLanguage(lang) {
    const dict = i18n_translations[lang] || i18n_translations['en'];
    
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (dict[key]) {
            if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
                el.placeholder = dict[key];
            } else {
                el.innerText = dict[key];
            }
        }
    });
}
