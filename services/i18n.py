TRANSLATIONS = {
    "Overview": "முகப்பு",
    "Food Assistance": "உணவு உதவி",
    "Education Support": "கல்வி உதவி",
    "Healthcare": "சுகாதார உதவி",
    "Volunteer Hub": "தன்னார்வலர் மையம்",
    "NGO Directory": "தொண்டு நிறுவனங்கள்",
    "Community Events": "சமூக நிகழ்வுகள்",
    "My Requests": "எனது கோரிக்கைகள்",
    "Notifications": "அறிவிப்புகள்",
    "Community Impact": "சமூக தாக்கம்",
    "FAQ Help": "உதவி",
    "Feedback": "கருத்து",
    "My Account": "எனது கணக்கு",
}
def tr(text, language="English"):
    return TRANSLATIONS.get(text, text) if language == "தமிழ்" else text
