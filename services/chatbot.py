"""Predefined FAQ chatbot for the LifeLink community-welfare prototype.

No external AI service, API key, network request, or model inference is used.
"""
from __future__ import annotations

FAQ_QUESTIONS = [
    "What is LifeLink and how can it help me?",
    "How do I request food assistance?",
    "How can I get education support?",
    "What healthcare support does LifeLink provide?",
    "How do I become a volunteer?",
    "How can an NGO join LifeLink?",
    "How do I find NGOs in my area?",
    "How do I submit an assistance request?",
    "Where can I track my requests?",
    "What happens after I submit a request?",
    "What should I do in a medical emergency?",
    "How do I report incorrect information?",
]

ANSWERS = {
    FAQ_QUESTIONS[0]: (
        "LifeLink is a community-welfare platform that brings together people seeking "
        "support, volunteers and organisations. Its main areas are food assistance, "
        "education support, healthcare information and volunteering."
    ),
    FAQ_QUESTIONS[1]: (
        "Open Food Assistance from the navigation menu. Describe the type of support "
        "you need and enter your area. Submit the form, then visit My Requests to see "
        "the request recorded in this prototype."
    ),
    FAQ_QUESTIONS[2]: (
        "Open Education Support to submit a request for learning materials, donated "
        "books or tutoring support. You can also check the Events and NGO Directory "
        "sections for opportunities listed by organisations."
    ),
    FAQ_QUESTIONS[3]: (
        "The Healthcare section lets you submit a request and look for community "
        "health resources listed on LifeLink. It does not provide diagnosis, treatment "
        "or medical advice. For urgent medical help, contact local emergency services."
    ),
    FAQ_QUESTIONS[4]: (
        "Choose Volunteer Network to learn how to contribute. You can explore community "
        "activities in Events and contact an organisation using its published public "
        "contact details. Follow the organisation's own volunteer application process."
    ),
    FAQ_QUESTIONS[5]: (
        "Create an account using the NGO / Organisation account type. Then open NGO "
        "Directory and submit your organisation's name, services, operating area and "
        "public contact details. The entry remains pending until an administrator "
        "reviews it."
    ),
    FAQ_QUESTIONS[6]: (
        "Open NGO Directory to browse organisations entered in this LifeLink prototype. "
        "Check each organisation's displayed verification status and contact details "
        "directly. An empty directory means no organisation has been listed yet."
    ),
    FAQ_QUESTIONS[7]: (
        "Open Food Assistance, Education Support or Healthcare. Fill in the description "
        "and area fields, then select Submit assistance request. Avoid entering "
        "passwords, identity numbers or unnecessary sensitive information."
    ),
    FAQ_QUESTIONS[8]: (
        "Open My Requests from the navigation menu. Requests submitted through your "
        "account are shown there with their reference number and current status."
    ),
    FAQ_QUESTIONS[9]: (
        "Your submission is recorded in the prototype and can be viewed under My "
        "Requests. Submission does not mean that an organisation has approved the "
        "request or that assistance is guaranteed."
    ),
    FAQ_QUESTIONS[10]: (
        "LifeLink is not an emergency response service. If someone needs urgent medical "
        "help, contact local emergency services or go to the nearest emergency department. "
        "Do not wait for a response through this website."
    ),
    FAQ_QUESTIONS[11]: (
        "Use the public contact details of the organisation or the project administrator "
        "to report incorrect information. Include the name of the listing and what needs "
        "to be corrected, but do not send passwords or sensitive personal information."
    ),
}

TAMIL_ANSWERS = {
    FAQ_QUESTIONS[0]: "LifeLink என்பது உணவு உதவி, கல்வி உதவி, சுகாதாரத் தகவல்கள் மற்றும் தன்னார்வச் சேவைகளை ஒருங்கிணைக்கும் சமூக நலத் தளமாகும்.",
    FAQ_QUESTIONS[1]: "வழிசெலுத்தல் பட்டியில் Food Assistance என்பதைத் தேர்ந்தெடுக்கவும். தேவையான உதவியை விவரித்து உங்கள் பகுதியை உள்ளிட்டு கோரிக்கையைச் சமர்ப்பிக்கவும். பின்னர் My Requests பகுதியில் பார்க்கலாம்.",
    FAQ_QUESTIONS[2]: "Education Support பகுதியைத் திறந்து புத்தகங்கள், கல்விப் பொருட்கள் அல்லது பயிற்சி உதவிக்கான கோரிக்கையைச் சமர்ப்பிக்கவும். Events மற்றும் NGO Directory பகுதிகளையும் பார்க்கலாம்.",
    FAQ_QUESTIONS[3]: "Healthcare பகுதியில் சமூக சுகாதார வளங்கள் பற்றிய தகவல்களையும் கோரிக்கை வசதியையும் பெறலாம். இது மருத்துவ ஆலோசனை அல்லது நோயறிதல் சேவை அல்ல. அவசரநிலையில் உடனடியாக உள்ளூர் அவசர சேவையைத் தொடர்புகொள்ளவும்.",
    FAQ_QUESTIONS[4]: "Volunteer Network பகுதியைப் பார்க்கவும். Events பகுதியில் சமூக நிகழ்வுகளைப் பார்வையிட்டு, நிறுவனத்தின் அதிகாரப்பூர்வ தொடர்பு விவரங்கள் மூலம் தன்னார்வ வாய்ப்புகளை விசாரிக்கலாம்.",
    FAQ_QUESTIONS[5]: "NGO / Organisation கணக்கை உருவாக்கி, NGO Directory பகுதியில் நிறுவனத்தின் பெயர், சேவைகள், செயல்படும் பகுதி மற்றும் பொதுத் தொடர்பு விவரங்களைச் சமர்ப்பிக்கவும். நிர்வாகி சரிபார்த்த பிறகே அது அங்கீகரிக்கப்படும்.",
    FAQ_QUESTIONS[6]: "NGO Directory பகுதியில் பட்டியலிடப்பட்டுள்ள நிறுவனங்களைப் பார்க்கலாம். ஒவ்வொரு நிறுவனத்தின் சரிபார்ப்பு நிலையையும் தொடர்பு விவரங்களையும் நேரடியாக உறுதிப்படுத்தவும்.",
    FAQ_QUESTIONS[7]: "Food Assistance, Education Support அல்லது Healthcare பகுதியைத் திறந்து விவரங்களையும் பகுதியையும் நிரப்பி Submit assistance request என்பதைத் தேர்ந்தெடுக்கவும். கடவுச்சொல் அல்லது முக்கியமான தனிப்பட்ட தகவல்களைப் பகிர வேண்டாம்.",
    FAQ_QUESTIONS[8]: "வழிசெலுத்தல் பட்டியில் My Requests என்பதைத் திறக்கவும். உங்கள் கணக்கில் சமர்ப்பித்த கோரிக்கைகளின் எண் மற்றும் நிலையை அங்கே பார்க்கலாம்.",
    FAQ_QUESTIONS[9]: "உங்கள் கோரிக்கை இந்த முன்மாதிரி செயலியில் பதிவு செய்யப்படும்; My Requests பகுதியில் பார்க்கலாம். பதிவு செய்ததால் உதவி உறுதி செய்யப்படாது அல்லது கோரிக்கை அங்கீகரிக்கப்பட்டதாகாது.",
    FAQ_QUESTIONS[10]: "LifeLink அவசர உதவி சேவை அல்ல. உடனடி மருத்துவ உதவி தேவைப்பட்டால் உள்ளூர் அவசர சேவையைத் தொடர்புகொள்ளவும் அல்லது அருகிலுள்ள அவசர சிகிச்சைப் பிரிவுக்குச் செல்லவும்.",
    FAQ_QUESTIONS[11]: "தவறான தகவலைப் பற்றி திட்ட நிர்வாகியிடம் அல்லது நிறுவனத்தின் பொதுத் தொடர்பு முகவரியில் தெரிவிக்கவும். கடவுச்சொல் அல்லது முக்கியமான தனிப்பட்ட தகவல்களை அனுப்ப வேண்டாம்.",
}


def get_faq_answer(question: str, language: str = "English") -> str:
    """Return a fixed, reviewed answer for one of the predefined questions."""
    if question not in ANSWERS:
        return "Please choose one of the questions in the list so I can show the relevant information."
    if language == "தமிழ்":
        return TAMIL_ANSWERS.get(question, ANSWERS[question])
    return ANSWERS[question]
