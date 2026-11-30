"""Localised reply templates for Tamil, Marathi, Hindi, Bhojpuri and English.

Every spoken reply ends with a question. Bhojpuri text is written in
Devanagari and spoken with the Hindi voice.
"""

SUPPORTED = ("ta", "mr", "hi", "bho", "en")

# Speech language codes (Sarvam / Web Speech). Bhojpuri uses Hindi speech.
SPEECH_CODE = {"ta": "ta-IN", "mr": "mr-IN", "hi": "hi-IN", "bho": "hi-IN", "en": "en-IN"}

P = {
    "closing": {
        "ta": "வேற ஏதாவது கேள்வி இருக்கா?",
        "mr": "अजून काही प्रश्न आहे का?",
        "hi": "क्या कोई और सवाल है?",
        "bho": "अउरी कवनो सवाल बा का?",
        "en": "Any other question?",
    },
    "greeting": {
        "ta": "வணக்கம், நான் கிசான் குரல். உங்களுக்கு என்ன கேள்வி கேட்கணும்?",
        "mr": "नमस्कार, मी किसान कुरल. तुम्हाला काय विचारायचं आहे?",
        "hi": "नमस्ते, मैं किसान कुरल हूँ. आपको क्या पूछना है?",
        "bho": "प्रणाम, हम किसान कुरल हईं. रउआ का पूछे के बा?",
        "en": "Hello, I am Kisan Kural. What farming question do you want to ask?",
    },
    "label_line": {
        "ta": "மருந்து லேபிளைப் படிங்க, வேளாண் அலுவலரைக் கேளுங்க.",
        "mr": "कीटकनाशकाचे लेबल वाचा, कृषी अधिकाऱ्यांचा सल्ला घ्या.",
        "hi": "कीटनाशक का लेबल पढ़ें, कृषि अधिकारी से सलाह लें.",
        "bho": "दवाई के लेबल पढ़ीं, कृषि अधिकारी से सलाह लीं.",
        "en": "Read the pesticide label carefully and consult your local agriculture officer.",
    },
    "disease_cause": {
        "ta": "இது {cause} ஆக இருக்கலாம்.",
        "mr": "हा बहुधा {cause} आहे.",
        "hi": "यह शायद {cause} है.",
        "bho": "ई शायद {cause} बा.",
        "en": "This may be {cause}.",
    },
    "disease_describe": {
        "ta": "இலை எப்படி இருக்குன்னு சொல்லுங்க — புள்ளி, மஞ்சள், சுருள், ஓட்டை, வாடல்?",
        "mr": "पान कसं दिसतं ते सांगा — ठिपके, पिवळं, वळलेलं, छिद्र, सुकलेलं?",
        "hi": "पत्ता कैसा दिखता है बताइए — धब्बे, पीला, मुड़ा, छेद, मुरझाया?",
        "bho": "पतई कइसन लउकत बा बताईं — दाग, पियर, मुरकल, छेद, मुरझाइल?",
        "en": "Please describe the leaf — spots, yellowing, curling, holes, or wilting?",
    },
    "confirm": {
        "ta": "நீங்க கேட்டது: “{t}”. நீங்க இது தான் கேட்டீங்களா?",
        "mr": "तुम्ही विचारलं: “{t}”. तुम्ही हेच विचारलं का?",
        "hi": "आपने पूछा: “{t}”. क्या आपने यही पूछा?",
        "bho": "रउआ पूछनी: “{t}”. का रउआ इहे पूछनी ह?",
        "en": "You asked: “{t}”. Is that what you meant?",
    },
    "unclear": {
        "ta": "மன்னிக்கணும், புரியலை. நோய், விலை, வானிலை, நினைவூட்டல் — எதைப் பற்றி கேட்கணும்?",
        "mr": "माफ करा, समजलं नाही. रोग, भाव, हवामान की आठवण — कशाबद्दल विचारायचं आहे?",
        "hi": "माफ़ कीजिए, समझ नहीं आया. बीमारी, भाव, मौसम या रिमाइंडर — किस बारे में पूछना है?",
        "bho": "माफ करीं, समझ में ना आइल. रोग, भाव, मौसम कि याद — कवना बारे में पूछे के बा?",
        "en": "Sorry, I did not understand. Do you want help with crop disease, mandi price, weather, or a reminder?",
    },
    "too_quiet": {
        "ta": "குரல் சரியா கேட்கலை. கொஞ்சம் சத்தமா பேசுங்க, இல்லைன்னா சத்தம் குறைஞ்சதும் மறுபடி சொல்றீங்களா?",
        "mr": "आवाज नीट ऐकू आला नाही. थोडं मोठ्याने बोला, किंवा गोंगाट कमी झाल्यावर परत सांगाल का?",
        "hi": "आवाज़ साफ़ नहीं आई. थोड़ा ज़ोर से बोलिए, या शोर कम होने पर फिर से बोलेंगे?",
        "bho": "आवाज साफ ना आइल. तनी जोर से बोलीं, ना त हल्ला कम भइला पर फेर से बोलब?",
        "en": "I could not hear clearly. Please speak a little louder, or try again when it is quieter?",
    },
    "say_again": {
        "ta": "சரி, மறுபடி உங்க கேள்வியைச் சொல்றீங்களா?",
        "mr": "ठीक आहे, तुमचा प्रश्न परत सांगाल का?",
        "hi": "ठीक है, अपना सवाल फिर से बोलेंगे?",
        "bho": "ठीक बा, आपन सवाल फेर से बोलब?",
        "en": "Okay, please ask your question again?",
    },
    "callback_offer": {
        "ta": "மன்னிக்கணும், சரியா புரியலை. எங்க நிபுணர் இரண்டு மணி நேரத்துக்குள்ள உங்களுக்கு போன் பண்ணட்டுமா?",
        "mr": "माफ करा, नीट समजलं नाही. आमचे तज्ज्ञ दोन तासांत तुम्हाला फोन करू का?",
        "hi": "माफ़ कीजिए, ठीक से समझ नहीं आया. क्या हमारे विशेषज्ञ दो घंटे में आपको फ़ोन करें?",
        "bho": "माफ करीं, ठीक से ना बुझाइल. का हमनी के जानकार दू घंटा में रउआ के फोन करस?",
        "en": "Sorry, I still missed that. Would you like our farm advisor to call you back within two hours?",
    },
    "callback_done": {
        "ta": "சரி, இரண்டு மணி நேரத்துக்குள்ள {phone} எண்ணுக்கு போன் வரும். வேற ஏதாவது கேள்வி இருக்கா?",
        "mr": "ठीक आहे, दोन तासांत {phone} वर फोन येईल. अजून काही प्रश्न आहे का?",
        "hi": "ठीक है, दो घंटे में {phone} पर फ़ोन आएगा. क्या कोई और सवाल है?",
        "bho": "ठीक बा, दू घंटा में {phone} पर फोन आई. अउरी कवनो सवाल बा का?",
        "en": "Okay, you will receive a call on {phone} within two hours. Any other question?",
    },
    "callback_scheduled": {
        "ta": "சரி, {when} மணிக்கு {phone} எண்ணுக்கு போன் வரும். வேற ஏதாவது கேள்வி இருக்கா?",
        "mr": "ठीक आहे, {when} वाजता {phone} वर फोन येईल. अजून काही प्रश्न आहे का?",
        "hi": "ठीक है, {when} बजे {phone} पर फ़ोन आएगा. क्या कोई और सवाल है?",
        "bho": "ठीक बा, {when} बजे {phone} पर फोन आई. अउरी कवनो सवाल बा का?",
        "en": "Okay, we will call {phone} at {when}. Any other question?",
    },
    "ask_topic": {
        "ta": "மன்னிக்கணும். சரியான தலைப்பு எது — நோய், விலை, வானிலை, இல்லை நினைவூட்டல்?",
        "mr": "माफ करा. योग्य विषय कोणता — रोग, भाव, हवामान की आठवण?",
        "hi": "माफ़ कीजिए. सही विषय क्या है — बीमारी, भाव, मौसम या रिमाइंडर?",
        "bho": "माफ करीं. सही विषय का बा — रोग, भाव, मौसम कि याद?",
        "en": "Sorry about that. Which topic do you want — crop disease, mandi price, weather, or reminder?",
    },
    "correction_saved": {
        "ta": "சரி, இனிமே இதை {topic} கேள்வியா எடுத்துக்கறேன்.",
        "mr": "ठीक आहे, आता हे {topic} म्हणून समजेन.",
        "hi": "ठीक है, अब से इसे {topic} समझूँगा.",
        "bho": "ठीक बा, अब से एकरा के {topic} बुझब.",
        "en": "Got it, I will treat that as a {topic} question from now on.",
    },
    "price": {
        "ta": "இன்று {crop} விலை, ஒரு குவிண்டாலுக்கு: {list}.",
        "mr": "आजचा {crop} भाव, प्रति क्विंटल: {list}.",
        "hi": "आज {crop} का भाव, प्रति क्विंटल: {list}.",
        "bho": "आज {crop} के भाव, प्रति क्विंटल: {list}.",
        "en": "Today's {crop} price per quintal: {list}.",
    },
    "price_no_data": {
        "ta": "{district} மண்டியில் இன்று {crop} விலை பதிவு கிடைக்கவில்லை.",
        "mr": "{district} बाजारात आज {crop} चा भाव नोंदवलेला नाही.",
        "hi": "{district} मंडी में आज {crop} का भाव दर्ज नहीं मिला.",
        "bho": "{district} मंडी में आज {crop} के भाव दर्ज नइखे मिलल.",
        "en": "No live mandi price for {crop} was reported in {district} today.",
    },
    "demo_note": {
        "ta": "இது டெமோ தகவல்.",
        "mr": "ही डेमो माहिती आहे.",
        "hi": "यह डेमो जानकारी है.",
        "bho": "ई डेमो जानकारी बा.",
        "en": "This is sample demo data.",
    },
    "weather_intro": {
        "ta": "{district} வானிலை.",
        "mr": "{district} हवामान.",
        "hi": "{district} का मौसम.",
        "bho": "{district} के मौसम.",
        "en": "{district} weather.",
    },
    "weather_day": {
        "ta": "{label} {cond}, {tmax}° வரை, மழை {rain} மி.மீ.",
        "mr": "{label} {cond}, कमाल {tmax}°, पाऊस {rain} मि.मी.",
        "hi": "{label} {cond}, अधिकतम {tmax}°, बारिश {rain} मि.मी.",
        "bho": "{label} {cond}, {tmax}° तक, बरखा {rain} मि.मी.",
        "en": "{label} {cond}, up to {tmax}°C, rain {rain} mm.",
    },
    "alert_rain": {
        "ta": "எச்சரிக்கை: கனமழை வரலாம், மருந்து தெளிக்காதீங்க, வடிகால் சரிபாருங்க.",
        "mr": "सावधान: मुसळधार पाऊस येऊ शकतो, फवारणी करू नका, पाण्याचा निचरा पाहा.",
        "hi": "चेतावनी: भारी बारिश हो सकती है, छिड़काव न करें, पानी निकासी देखें.",
        "bho": "सावधान: भारी बरखा हो सकेला, दवाई मत छिड़कीं, पानी निकासी देखीं.",
        "en": "Alert: heavy rain is likely, avoid spraying and check field drainage.",
    },
    "alert_heat": {
        "ta": "எச்சரிக்கை: கடும் வெப்பம், மதியம் வயல் வேலை வேண்டாம், நிறைய தண்ணீர் குடிங்க.",
        "mr": "सावधान: कडक उष्णता, दुपारी शेतात काम टाळा, भरपूर पाणी प्या.",
        "hi": "चेतावनी: तेज़ गर्मी, दोपहर में खेत का काम न करें, पानी पीते रहें.",
        "bho": "सावधान: कड़ा गरमी बा, दुपहरिया में खेत में काम मत करीं, पानी पीयत रहीं.",
        "en": "Alert: intense heat expected, avoid midday field work and stay hydrated.",
    },
    "reminder_saved": {
        "ta": "சரி, {date} {time} மணிக்கு “{task}” நினைவூட்டுவேன். அந்த நேரத்தில் உங்களுக்கு போன் பண்ணட்டுமா?",
        "mr": "ठीक आहे, {date} {time} वाजता “{task}” ची आठवण करून देईन. त्या वेळी तुम्हाला फोन करू का?",
        "hi": "ठीक है, {date} {time} बजे “{task}” याद दिलाऊँगा. क्या उस समय आपको फ़ोन करूँ?",
        "bho": "ठीक बा, {date} {time} बजे “{task}” याद दिलाइब. का ओह घरी रउआ के फोन करीं?",
        "en": "Okay, I will remind you about “{task}” on {date} at {time}. Should we call you at that time?",
    },
    "safety": {
        "ta": "இது அவசரம். உடனே கிசான் கால் சென்டர் {cc} க்கு அழைங்க. உடம்பு சரியில்லைன்னா 108 க்கு அழைங்க.",
        "mr": "हे तातडीचं आहे. लगेच किसान कॉल सेंटर {cc} वर फोन करा. तब्येत बिघडली तर 108 वर फोन करा.",
        "hi": "यह ज़रूरी है. तुरंत किसान कॉल सेंटर {cc} पर फ़ोन करें. तबीयत बिगड़े तो 108 पर फ़ोन करें.",
        "bho": "ई जरूरी बा. तुरंते किसान कॉल सेंटर {cc} पर फोन करीं. तबियत खराब होखे त 108 पर फोन करीं.",
        "en": "This is urgent. Please call Kisan Call Center {cc} immediately, or dial 108 if anyone feels unwell.",
    },
    "safety_question": {
        "ta": "இப்பவே கால் சென்டருக்கு அழைக்கட்டுமா?",
        "mr": "आत्ताच कॉल सेंटरला फोन लावू का?",
        "hi": "क्या अभी कॉल सेंटर को फ़ोन लगाऊँ?",
        "bho": "का अबहीं कॉल सेंटर के फोन लगाईं?",
        "en": "Should I help connect you to the call center now?",
    },
    "photo_saved": {
        "ta": "படம் கிடைச்சுது, சேமிச்சுட்டேன்.",
        "mr": "फोटो मिळाला, जतन केला.",
        "hi": "फ़ोटो मिल गई, सेव कर ली.",
        "bho": "फोटो मिल गइल, रख लिहनी.",
        "en": "Photo received and saved.",
    },
    "photo_seen": {
        "ta": "படத்தில் தெரிவது: {desc}.",
        "mr": "फोटोत दिसतंय: {desc}.",
        "hi": "फ़ोटो में दिख रहा है: {desc}.",
        "bho": "फोटो में लउकत बा: {desc}.",
        "en": "Visible in the photo: {desc}.",
    },
}

DAY_WORDS = {
    0: {"ta": "இன்று", "mr": "आज", "hi": "आज", "bho": "आज", "en": "Today"},
    1: {"ta": "நாளை", "mr": "उद्या", "hi": "कल", "bho": "काल्ह", "en": "Tomorrow"},
    2: {"ta": "நாளை மறுநாள்", "mr": "परवा", "hi": "परसों", "bho": "परसों", "en": "Day after tomorrow"},
}

PART_OF_DAY = {
    "morning": {"ta": "காலை", "mr": "सकाळी", "hi": "सुबह", "bho": "भोरे", "en": "morning"},
    "afternoon": {"ta": "மதியம்", "mr": "दुपारी", "hi": "दोपहर", "bho": "दुपहरिया", "en": "afternoon"},
    "evening": {"ta": "மாலை", "mr": "संध्याकाळी", "hi": "शाम", "bho": "साँझ", "en": "evening"},
    "night": {"ta": "இரவு", "mr": "रात्री", "hi": "रात", "bho": "रात", "en": "night"},
}

CONDITIONS = {
    "sunny": {"ta": "வெயில்", "mr": "ऊन", "hi": "धूप", "bho": "घाम", "en": "Sunny"},
    "cloudy": {"ta": "மேகமூட்டம்", "mr": "ढगाळ", "hi": "बादल", "bho": "बादर", "en": "Cloudy"},
    "light_rain": {"ta": "லேசான மழை", "mr": "हलका पाऊस", "hi": "हल्की बारिश", "bho": "हल्का बरखा", "en": "Light rain"},
    "heavy_rain": {"ta": "கனமழை", "mr": "मुसळधार पाऊस", "hi": "भारी बारिश", "bho": "भारी बरखा", "en": "Heavy rain"},
    "hot": {"ta": "கடும் வெயில்", "mr": "कडक ऊन", "hi": "तेज़ गर्मी", "bho": "कड़ा घाम", "en": "Very hot"},
}

CROPS = {
    "tomato": {"ta": "தக்காளி", "mr": "टोमॅटो", "hi": "टमाटर", "bho": "टमाटर", "en": "Tomato"},
    "onion": {"ta": "வெங்காயம்", "mr": "कांदा", "hi": "प्याज़", "bho": "पियाज", "en": "Onion"},
    "brinjal": {"ta": "கத்தரிக்காய்", "mr": "वांगी", "hi": "बैंगन", "bho": "भंटा", "en": "Brinjal"},
    "chilli": {"ta": "மிளகாய்", "mr": "मिरची", "hi": "मिर्च", "bho": "मरिचा", "en": "Chilli"},
    "paddy": {"ta": "நெல்", "mr": "भात", "hi": "धान", "bho": "धान", "en": "Paddy"},
    "potato": {"ta": "உருளைக்கிழங்கு", "mr": "बटाटा", "hi": "आलू", "bho": "आलू", "en": "Potato"},
    "banana": {"ta": "வாழைப்பழம்", "mr": "केळी", "hi": "केला", "bho": "केरा", "en": "Banana"},
    "carrot": {"ta": "கேரட்", "mr": "गाजर", "hi": "गाजर", "bho": "गाजर", "en": "Carrot"},
    "cabbage": {"ta": "முட்டைகோஸ்", "mr": "कोबी", "hi": "पत्तागोभी", "bho": "पत्तागोभी", "en": "Cabbage"},
    "cauliflower": {"ta": "காலிஃபிளவர்", "mr": "फ्लॉवर", "hi": "फूलगोभी", "bho": "फूलगोभी", "en": "Cauliflower"},
    "beans": {"ta": "பீன்ஸ்", "mr": "फरसबी", "hi": "बीन्स", "bho": "बीन्स", "en": "Beans"},
    "okra": {"ta": "வெண்டைக்காய்", "mr": "भेंडी", "hi": "भिंडी", "bho": "भिंडी", "en": "Lady's Finger"},
    "garlic": {"ta": "பூண்டு", "mr": "लसूण", "hi": "लहसुन", "bho": "लहसुन", "en": "Garlic"},
    "ginger": {"ta": "இஞ்சி", "mr": "आले", "hi": "अदरक", "bho": "आदी", "en": "Ginger"},
    "turmeric": {"ta": "மஞ்சள்", "mr": "हळद", "hi": "हल्दी", "bho": "हरदी", "en": "Turmeric"},
    "coconut": {"ta": "தேங்காய்", "mr": "नारळ", "hi": "नारियल", "bho": "नरियर", "en": "Coconut"},
    "cotton": {"ta": "பருத்தி", "mr": "कापूस", "hi": "कपास", "bho": "कपास", "en": "Cotton"},
    "wheat": {"ta": "கோதுமை", "mr": "गहू", "hi": "गेहूँ", "bho": "गेहूँ", "en": "Wheat"},
    "maize": {"ta": "மக்காச்சோளம்", "mr": "मका", "hi": "मक्का", "bho": "मकई", "en": "Maize"},
    "groundnut": {"ta": "நிலக்கடலை", "mr": "भुईमूग", "hi": "मूंगफली", "bho": "मूंगफली", "en": "Groundnut"},
    "drumstick": {"ta": "முருங்கைக்காய்", "mr": "शेवगा", "hi": "सहजन", "bho": "सहजन", "en": "Drumstick"},
    "beetroot": {"ta": "பீட்ரூட்", "mr": "बीट", "hi": "चुकंदर", "bho": "चुकंदर", "en": "Beetroot"},
    "lemon": {"ta": "எலுமிச்சை", "mr": "लिंबू", "hi": "नींबू", "bho": "नेबू", "en": "Lemon"},
    "mango": {"ta": "மாம்பழம்", "mr": "आंबा", "hi": "आम", "bho": "आम", "en": "Mango"},
    "cucumber": {"ta": "வெள்ளரிக்காய்", "mr": "काकडी", "hi": "खीरा", "bho": "खीरा", "en": "Cucumber"},
    "radish": {"ta": "முள்ளங்கி", "mr": "मुळा", "hi": "मूली", "bho": "मुरई", "en": "Radish"},
    "coriander": {"ta": "கொத்தமல்லி", "mr": "कोथिंबीर", "hi": "धनिया", "bho": "धनिया", "en": "Coriander"},
    "pumpkin": {"ta": "பூசணிக்காய்", "mr": "भोपळा", "hi": "कद्दू", "bho": "कोंहड़ा", "en": "Pumpkin"},
    "bitter_gourd": {"ta": "பாகற்காய்", "mr": "कारले", "hi": "करेला", "bho": "करैला", "en": "Bitter Gourd"},
    "bottle_gourd": {"ta": "சுரைக்காய்", "mr": "दुधी भोपळा", "hi": "लौकी", "bho": "लौकी", "en": "Bottle Gourd"},
    "sugarcane": {"ta": "கரும்பு", "mr": "ऊस", "hi": "गन्ना", "bho": "ऊख", "en": "Sugarcane"},
}

CROP_KEYWORDS = {
    "tomato": ["tomato", "tamatar", "thakkali", "takkali", "தக்காளி", "டொமேட்டோ", "டொமாட்டோ", "டொமட்டோ",
               "टमाटर", "टोमॅटो", "टोमैटो", "टोमाटो", "टमाटो"],
    "onion": ["onion", "pyaz", "pyaaz", "kanda", "vengaya", "vengaayam", "piyaj", "வெங்காய",
              "ஆனியன்", "அனியன்", "ஓனியன்", "प्याज", "कांद", "पियाज", "ओनियन", "अनियन", "ऑनियन"],
    "brinjal": ["brinjal", "eggplant", "baingan", "vangi", "vanga", "kathirikai", "kathiri", "bhanta",
                "கத்தரி", "கத்திரி", "பிரிஞ்சால்", "பிரிஞ்சல்", "எக்பிளான்ட்",
                "बैंगन", "वांग", "भंट", "ब्रिंजल", "ब्रिन्जल"],
    "chilli": ["chilli", "chili", "chillies", "mirchi", "mirch", "milagai", "marcha", "மிளகா",
               "சில்லி", "சிலி", "मिर्च", "मिरच", "मरिच", "चिली", "चिल्ली"],
    "paddy": ["paddy", "rice", "nel", "dhan", "dhaan", "bhat", "arisi", "நெல்", "அரிசி",
              "பேடி", "பாடி", "ரைஸ்", "धान", "भात", "चावल", "पैडी", "राइस"],
    "potato": ["potato", "potatoes", "aloo", "alu", "batata", "urulai", "uralai", "உருளை",
               "பொட்டேட்டோ", "பொட்டட்டோ", "ஆலூ", "आलू", "बटाटा", "पोटैटो"],
    "banana": ["banana", "vazhai", "vaazhai", "kela", "kera", "வாழை", "பனானா", "केला", "केळी", "केरा"],
    "carrot": ["carrot", "gajar", "கேரட்", "गाजर", "कैरट"],
    "cabbage": ["cabbage", "muttaikose", "kose", "kobi", "pattagobhi", "முட்டைகோஸ்", "கோஸ்", "கேபேஜ்",
                "पत्तागोभी", "कोबी", "बंदगोभी"],
    "cauliflower": ["cauliflower", "gobi", "gobhi", "flower", "காலிஃபிளவர்", "காலிபிளவர்", "फूलगोभी", "फ्लॉवर"],
    "beans": ["beans", "bean", "பீன்ஸ்", "फरसबी", "बीन्स"],
    "okra": ["okra", "bhindi", "bhendi", "ladies finger", "vendakkai", "vendai", "வெண்டை", "ஓக்ரா",
             "भिंडी", "भेंडी"],
    "garlic": ["garlic", "poondu", "lahsun", "lasun", "பூண்டு", "கார்லிக்", "लहसुन", "लसूण"],
    "ginger": ["ginger", "inji", "adrak", "ale", "இஞ்சி", "ஜிஞ்சர்", "अदरक", "आले", "आदी"],
    "coconut": ["coconut", "thengai", "nariyal", "naral", "தேங்காய்", "கோக்கனட்", "नारियल", "नारळ", "नरियर"],
    "cotton": ["cotton", "paruthi", "kapas", "kapus", "பருத்தி", "காட்டன்", "कपास", "कापूस"],
    "wheat": ["wheat", "godhumai", "gahu", "gehun", "gehu", "கோதுமை", "वीட்", "गेहूं", "गहू"],
    "maize": ["maize", "corn", "makka", "cholan", "மக்காச்சோளம்", "சோளம்", "मक्का", "मका", "मकई"],
    "groundnut": ["groundnut", "peanut", "kadalai", "moongfali", "bhuimug", "நிலக்கடலை", "கடலை",
                  "मूंगफली", "भुईमूग"],
    "drumstick": ["drumstick", "murungai", "shevga", "sahjan", "முருங்கை", "शेवगा", "सहजन"],
    "beetroot": ["beetroot", "beet", "பீட்ரூட்", "बीट", "चुकंदर"],
    "lemon": ["lemon", "lime", "elumichai", "nimbu", "limbu", "எலுமிச்ச", "லெமன்", "नींबू", "लिंबू", "नेबू"],
    "mango": ["mango", "maambazham", "maangai", "aam", "amba", "மாம்பழ", "மாங்காய்", "மேங்கோ", "आम", "आंबा"],
    "cucumber": ["cucumber", "vellari", "kheera", "khira", "kakdi", "வெள்ளரி", "खीरा", "काकडी"],
    "radish": ["radish", "mullangi", "mooli", "mula", "முள்ளங்கி", "मूली", "मुळा", "मुरई"],
    "coriander": ["coriander", "kothamalli", "dhaniya", "kothimbir", "கொத்தமல்லி", "மல்லி", "धनिया", "कोथिंबीर"],
    "pumpkin": ["pumpkin", "poosani", "kaddu", "bhopla", "பூசணி", "कद्दू", "भोपळा", "कोंहड़ा"],
    "bitter_gourd": ["bitter gourd", "paagarkai", "pagarkai", "karela", "karle", "பாகற்காய்", "பாவக்காய்",
                     "करेला", "कारले", "करैला"],
    "bottle_gourd": ["bottle gourd", "suraikkai", "sorakkai", "lauki", "dudhi", "சுரைக்காய்", "लौकी", "दुधी"],
    "sugarcane": ["sugarcane", "karumbu", "ganna", "oos", "கரும்பு", "गन्ना", "ऊस", "ऊख"],
}

# Only matched in price queries so "மஞ்சள் புள்ளி" (yellow spot) in disease queries stays a symptom.
PRICE_ONLY_CROP_KEYWORDS = {
    "turmeric": ["turmeric", "haldi", "halad", "manjal", "மஞ்சள்", "हल्दी", "हळद", "हरदी"],
}

TOPICS = {
    "disease": {"ta": "பயிர் நோய்", "mr": "पीक रोग", "hi": "फसल रोग", "bho": "फसल रोग", "en": "Crop disease"},
    "price": {"ta": "மண்டி விலை", "mr": "बाजार भाव", "hi": "मंडी भाव", "bho": "मंडी भाव", "en": "Mandi price"},
    "weather": {"ta": "வானிலை", "mr": "हवामान", "hi": "मौसम", "bho": "मौसम", "en": "Weather"},
    "reminder": {"ta": "நினைவூட்டல்", "mr": "आठवण", "hi": "रिमाइंडर", "bho": "याद", "en": "Reminder"},
}

EXTRA_DISTRICTS = {
    "Chennai": {"state": "Tamil Nadu", "words": ["chennai", "சென்னை", "चेन्नई"],
                "names": {"ta": "சென்னை", "mr": "चेन्नई", "hi": "चेन्नई", "bho": "चेन्नई"}},
    "Madurai": {"state": "Tamil Nadu", "words": ["madurai", "மதுரை", "मदुरै"],
                "names": {"ta": "மதுரை", "mr": "मदुरै", "hi": "मदुरै", "bho": "मदुरै"}},
    "Tiruchirappalli": {"state": "Tamil Nadu", "words": ["trichy", "tiruchy", "tiruchirappalli", "திருச்சி"],
                        "names": {"ta": "திருச்சி", "mr": "तिरुचिरापल्ली", "hi": "तिरुचिरापल्ली", "bho": "तिरुचिरापल्ली"}},
    "Thanjavur": {"state": "Tamil Nadu", "words": ["thanjavur", "tanjore", "தஞ்சாவூர்", "தஞ்சை"],
                  "names": {"ta": "தஞ்சாவூர்", "mr": "तंजावूर", "hi": "तंजावुर", "bho": "तंजावुर"}},
    "Vellore": {"state": "Tamil Nadu", "words": ["vellore", "வேலூர்", "वेल्लोर"],
                "names": {"ta": "வேலூர்", "mr": "वेल्लोर", "hi": "वेल्लोर", "bho": "वेल्लोर"}},
    "Tirunelveli": {"state": "Tamil Nadu", "words": ["tirunelveli", "nellai", "திருநெல்வேலி", "நெல்லை"],
                    "names": {"ta": "திருநெல்வேலி", "mr": "तिरुनेलवेली", "hi": "तिरुनेलवेली", "bho": "तिरुनेलवेली"}},
    "Pune": {"state": "Maharashtra", "words": ["pune", "पुणे", "पुना"],
             "names": {"ta": "புனே", "mr": "पुणे", "hi": "पुणे", "bho": "पुणे"}},
    "Nagpur": {"state": "Maharashtra", "words": ["nagpur", "नागपूर", "नागपुर"],
               "names": {"ta": "நாக்பூர்", "mr": "नागपूर", "hi": "नागपुर", "bho": "नागपुर"}},
    "Kolhapur": {"state": "Maharashtra", "words": ["kolhapur", "कोल्हापूर", "कोल्हापुर"],
                 "names": {"ta": "கோலாப்பூர்", "mr": "कोल्हापूर", "hi": "कोल्हापुर", "bho": "कोल्हापुर"}},
    "Gaya": {"state": "Bihar", "words": ["gaya", "गया"],
             "names": {"ta": "கயா", "mr": "गया", "hi": "गया", "bho": "गया"}},
    "Bhagalpur": {"state": "Bihar", "words": ["bhagalpur", "भागलपुर"],
                  "names": {"ta": "பாகல்பூர்", "mr": "भागलपूर", "hi": "भागलपुर", "bho": "भागलपुर"}},
}

DISTRICT_NAMES = {
    "Coimbatore": {"ta": "கோயம்புத்தூர்", "mr": "कोइंबतूर", "hi": "कोयंबटूर", "bho": "कोयंबटूर"},
    "Erode": {"ta": "ஈரோடு", "mr": "इरोड", "hi": "इरोड", "bho": "इरोड"},
    "Salem": {"ta": "சேலம்", "mr": "सेलम", "hi": "सेलम", "bho": "सेलम"},
    "Nashik": {"ta": "நாசிக்", "mr": "नाशिक", "hi": "नासिक", "bho": "नासिक"},
    "Patna": {"ta": "பாட்னா", "mr": "पाटणा", "hi": "पटना", "bho": "पटना"},
    "Muzaffarpur": {"ta": "முசாபர்பூர்", "mr": "मुझफ्फरपूर", "hi": "मुज़फ़्फ़रपुर", "bho": "मुजफ्फरपुर"},
    **{k: v["names"] for k, v in EXTRA_DISTRICTS.items()},
}

DISTRICT_KEYWORDS = {
    "Coimbatore": ["coimbatore", "kovai", "கோவை", "கோயம்புத்தூர்", "कोयंबटूर"],
    "Erode": ["erode", "ஈரோடு", "इरोड"],
    "Salem": ["salem", "சேலம்", "सेलम"],
    "Nashik": ["nashik", "nasik", "नाशिक", "नासिक"],
    "Patna": ["patna", "पटना", "पाटणा"],
    "Muzaffarpur": ["muzaffarpur", "मुजफ्फरपुर", "मुज़फ़्फ़रपुर", "मुझफ्फरपूर"],
    **{k: v["words"] for k, v in EXTRA_DISTRICTS.items()},
}

DEFAULT_DISTRICT = {"ta": "Coimbatore", "mr": "Nashik", "hi": "Patna", "bho": "Muzaffarpur", "en": "Coimbatore"}


def lang_or_default(lang):
    return lang if lang in SUPPORTED else "ta"


def t(key, lang, **kwargs):
    lang = lang_or_default(lang)
    return P[key][lang].format(**kwargs)
