import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from app.core.config import settings

SUPPORTED_AI_LANGS = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "bn": "Bengali",
    "gu": "Gujarati",
    "pa": "Punjabi",
}

# Comprehensive Knowledge Base for Kisan Passport
KNOWLEDGE_BASE = {
    "en": {
        "about": "Kisan Passport is an offline-first agricultural transaction and farm-to-consumer traceability platform connecting smallholder farmers, Farmer Producer Organisations (FPOs), institutional buyers, and consumers. It implements: Record → Verify → Transact → Share → Connect → Build Identity.",
        "register": "To register:\n1. Farmers: Register in the mobile app with phone number, name, village, and district.\n2. FPOs: Register on the web portal with organization name, FPO code, and contact details.\n3. Buyers: Register on the web portal with company name, contact person, and plant delivery address.\n4. Admin: Institutional portal access via admin console.",
        "farm": "To register your farm in the app:\n1. Open 'Farms' tab.\n2. Click '+ Add Farm'.\n3. Enter Farm Name, Crop Type, Area (Acres/Guntha), Village, and District.\n4. Click 'Capture GPS' to geo-tag your plot coordinates.\n5. Click 'Save Farm Plot'.",
        "harvest": "To record a harvest:\n1. Open 'Harvest' tab.\n2. Click '+ Record Harvest'.\n3. Select your farm and enter Crop Name (e.g. Soybean), Variety (e.g. JS-335), and Quantity (Quintals).\n4. You can use the Voice Microphone icon to speak the crop name, variety, or notes.\n5. Tag your GPS location.\n6. Click 'Save & Sync'. If offline, it is saved locally in Room DB and automatically syncs when network returns.",
        "verification": "FPO verification workflow:\n1. Agronomists inspect submitted grain samples on-site.\n2. They verify GPS coordinates and crop health.\n3. They assign a quality grade: Grade A Premium (Moisture < 11%), Grade A Standard (11-12%), or Grade B (Processing).\n4. Verified produce is certified and ready for batch aggregation.",
        "batch": "A Batch is a consolidated consignment of verified harvests from multiple smallholders. It features:\n1. Strict double-allocation prevention (produce cannot be sold twice).\n2. Deterministic SHA-256 Merkle proof anchor.\n3. A unique public QR trace token.",
        "trace": "To track produce:\n1. Scan the Batch QR code or visit /trace/{token}.\n2. You will see privacy-preserving farmer origins (e.g. Ramesh P., Baramati), quality grades, and an immutable supply chain journey from field harvest to buyer acceptance.",
        "offline": "Kisan Passport is offline-first. Even with zero mobile signal in remote fields, farmers can record harvests. They are stored securely in Android Room SQLite with UUID idempotency keys. WorkManager syncs them automatically when connectivity is restored.",
        "payment": "Payments are recorded when institutional buyers purchase batches. FPOs reconcile payments against bank statement references (UTR/bank ref). Payouts are disbursed pro-rata to contributing farmers and appear in their Transactions screen."
    },
    "hi": {
        "about": "किसान पासपोर्ट एक ऑफलाइन-प्रथम डिजिटल कृषि लेनदेन और ट्रेसिबिलिटी प्लेटफॉर्म है, जो किसानों, एफपीओ (FPO), संस्थागत खरीदारों और उपभोक्ताओं को जोड़ता है। इसका उद्देश्य है: रिकॉर्ड करें → सत्यापित करें → व्यापार करें → साझा करें → डिजिटल पहचान बनाएं।",
        "register": "पंजीकरण के लिए:\n1. किसान: मोबाइल ऐप में मोबाइल नंबर, नाम, गांव और जिले के साथ पंजीकरण करें।\n2. एफपीओ: संगठन के नाम, एफपीओ कोड और संपर्क विवरण के साथ वेब पोर्टल पर पंजीकरण करें।\n3. खरीदार: कंपनी के नाम और डिलीवरी पते के साथ वेब पोर्टल पर पंजीकरण करें।",
        "farm": "अपने खेत को पंजीकृत करने के लिए:\n1. 'खेत' टैब खोलें।\n2. '+ खेत जोड़ें' पर क्लिक करें।\n3. खेत का नाम, फसल प्रकार, क्षेत्रफल (एकड़) और गांव/जिला भरें।\n4. जीपीएस स्थान टैग करें और सहेजें।",
        "harvest": "फसल की उपज दर्ज करने के लिए:\n1. 'फसल' टैब में '+ फसल दर्ज करें' पर क्लिक करें।\n2. फसल का नाम (उदा. सोयाबीन), वाण (JS-335), और मात्रा (क्विंटल) भरें।\n3. आप माइक बटन का उपयोग करके बोलकर भी नाम और वाण दर्ज कर सकते हैं।\n4. जीपीएस टैग करें और 'सहेजें और सिंक करें' पर क्लिक करें।",
        "verification": "एफपीओ सत्यापन प्रक्रिया:\n1. एफपीओ विशेषज्ञ मौके पर अनाज के नमूनों की जांच करते हैं।\n2. नमी और गुणवत्ता के आधार पर ग्रेड (Grade A Premium, Grade A Standard, Grade B) तय करते हैं।\n3. सत्यापित उपज को बैच बनाने के लिए अनुमोदित किया जाता है।",
        "batch": "बैच सत्यापित फसलों का एक समूह है। इसमें SHA-256 क्रिप्टोग्राफिक हैश और सार्वजनिक क्यूआर कोड होता है। एक ही फसल को दोबारा आवंटित नहीं किया जा सकता।",
        "trace": "उत्पाद को ट्रैक करने के लिए क्यूआर कोड स्कैन करें या /trace/{token} पर जाएं। वहां आपको सत्यापित किसान, गुणवत्ता ग्रेड और खेत से खरीदार तक की पूरी यात्रा दिखाई देगी।",
        "offline": "किसान पासपोर्ट पूरी तरह से ऑफलाइन काम करता है। नेटवर्क न होने पर भी उपज का रिकॉर्ड फोन में सुरक्षित रहता है और इंटरनेट आने पर स्वचालित रूप से सिंक हो जाता है।",
        "payment": "खरीदार द्वारा भुगतान करने के बाद एफपीओ बैंक स्टेटमेंट से मिलान करता है। इसके बाद किसानों को उनके हिस्से का भुगतान सीधे बैंक खाते में भेजा जाता है।"
    },
    "mr": {
        "about": "किसान पासपोर्ट हे ग्रामीण भागासाठी ऑफलाइन-प्रथम डिजिटल कृषी व्यवहार आणि ट्रेसेबिलिटी प्लॅटफॉर्म आहे. हे शेतकरी, शेतकरी उत्पादक कंपन्या (FPO), खरेदीदार आणि ग्राहकांना जोडते. नोंदवा → पडताळणी करा → व्यवहार करा → ओळख निर्माण करा.",
        "register": "नोंदणीसाठी:\n1. शेतकरी: मोबाईल ॲपमध्ये मोबाईल नंबर, नाव, गाव आणि जिल्ह्यासह नोंदणी करा.\n2. FPO: संस्था नाव, FPO कोड आणि संपर्कासह वेब पोर्टलवर नोंदणी करा.\n3. खरेदीदार: कंपनीचे नाव आणि डिलिव्हरी पत्त्यासह पोर्टलवर नोंदणी करा.",
        "farm": "शेत नोंदवण्यासाठी:\n1. 'शेत' टॅबवर जा.\n2. '+ शेत जोडा' वर क्लिक करा.\n3. शेताचे नाव, पीक प्रकार, क्षेत्र (एकर/गुंठा) आणि गाव/जिल्हा भरा.\n4. 'GPS टॅग करा' ने अचूक लोकेशन टॅग करा आणि सेव्ह करा.",
        "harvest": "पीक नोंदवण्यासाठी:\n1. 'पीक' टॅबमध्ये '+ हंगाम नोंदवा' वर क्लिक करा.\n2. पिकाचे नाव (उदा. सोयाबीन), वाण (JS-335), आणि प्रमाण (क्विंटल) टाका.\n3. तुम्ही माइक चिन्हावर बोलूनही पिकाचे नाव आणि वाण भरू शकता.\n4. 'ऑफलाइन साठवा आणि पाठवा' करा.",
        "verification": "FPO पडताळणी प्रक्रिया:\n1. कृषितज्ज्ञ शेतात जाऊन नमुन्यांची प्रत्यक्ष तपासणी करतात.\n2. दाण्यातील ओलावा तपासून ग्रेड देतात (Grade A Premium, Grade A Standard, Grade B).\n3. पडताळणीनंतर माल बॅच विक्रीसाठी तयार होतो.",
        "batch": "बॅच म्हणजे अनेक शेतकऱ्यांच्या प्रमाणित मालाचे एकत्रीकरण. यात SHA-256 डिजिटल हॅश आणि क्यूआर कोड असतो. कोणताही माल दोनदा विकला जाऊ शकत नाही.",
        "trace": "पिकाचा मागोवा घेण्यासाठी बॅचचा QR कोड स्कॅन करा किंवा /trace/{token} उघडा. तेथे शेतापासून ते खरेदीदारापर्यंतचा सर्व प्रवास दिसेल.",
        "offline": "किसान पासपोर्ट ऑफलाइन काम करतो. शेतात रेंज नसली तरी नोंद सेव्ह होते. नेटवर्क मिळताच ॲप आपोआप सर्व्हरशी सिंक होते.",
        "payment": "खरेदीदाराने पैसे जमा केल्यानंतर FPO बँक स्टेटमेंट जुळवते. शेतकऱ्यांच्या वाट्याची रक्कम थेट त्यांच्या खात्यात वर्ग होते आणि ॲपमध्ये दिसते."
    },
    "ta": {
        "about": "கிசான் பாஸ்போர்ட் என்பது விவசாயிகள், FPO அமைப்புகள், வாங்குபவர்கள் மற்றும் நுகர்வோரை இணைக்கும் ஆஃப்லைன்-முதல் வேளாண் பரிவர்த்தனை மற்றும் QR கண்காணிப்பு தளமாகும்.",
        "register": "விவசாயிகள் மொபைல் செயலியில் தொலைபேசி எண், பெயர், கிராமம் மற்றும் மாவட்டத்துடன் பதிவு செய்யலாம். FPO மற்றும் வாங்குபவர்கள் இணைய தளத்தில் பதிவு செய்யலாம்.",
        "farm": "'பண்ணைகள்' பிரிவில் '+' அழுத்தி பண்ணை பெயர், பயிர், பரப்பளவு மற்றும் GPS இடத்தை சேமிக்கவும்.",
        "harvest": "'அறுவடை' பிரிவில் '+' அழுத்தி பயிர், ரகம், அளவு மற்றும் GPS சேமிக்கவும். குரல் மூலம் உள்ளிட மைக் ஐகானைப் பயன்படுத்தலாம்.",
        "verification": "FPO ஆய்வாளர்கள் தானிய மாதிரியைச் சோதித்து ஈரப்பதம் மற்றும் தரம் (Grade A / B) சான்றளிக்கின்றனர்.",
        "batch": "சரிபார்க்கப்பட்ட அறுவடைகள் SHA-256 பாதுகாப்பு மற்றும் பொது QR குறியீட்டுடன் தொகுப்பாக உருவாக்கப்படுகின்றன.",
        "trace": "பேக்கேஜ் QR குறியீட்டை ஸ்கேன் செய்து அல்லது /trace/{token} வழியாக பண்ணை தோற்றம் மற்றும் தரத்தை அறியலாம்.",
        "offline": "இணையம் இல்லாதபோதும் அறுவடை பதிவுகள் போனில் சேமிக்கப்பட்டு இணையம் கிடைத்தவுடன் தானாக ஒத்திசைக்கப்படும்.",
        "payment": "வாங்குபவர் செலுத்தும் தொகை வங்கி UTR மூலம் சரிபார்க்கப்பட்டு விவசாயிகளுக்கு நேரடியாக வழங்கப்படுகிறது."
    },
    "te": {
        "about": "కిసాన్ పాస్‌పోర్ట్ అనేది రైతులు, FPOలు, కొనుగోలుదారులు మరియు వినియోగదారులను కలిపే ఆఫ్‌లైన్-ఫస్ట్ వ్యవసాయ లావాదేవీ మరియు QR ట్రేసబిలిటీ ప్లాట్‌ఫారమ్.",
        "register": "రైతులు మొబైల్ యాప్‌లో ఫోన్ నంబర్, పేరు, గ్రామం మరియు జిల్లాతో నమోదు చేసుకోవచ్చు.",
        "farm": "'పొలాలు' ట్యాబ్‌లో '+' క్లిక్ చేసి పొలం పేరు, పంట, విస్తీర్ణం మరియు GPS నమోదు చేయండి.",
        "harvest": "'పంటలు' ట్యాబ్‌లో పంట పేరు, రకం, పరిమాణం మరియు GPS నమోదు చేయండి. మైక్ ఉపయోగించి మాట్లాడవచ్చు.",
        "verification": "FPO నిపుణులు నమూనాలను పరిశీలించి తేమ మరియు నాణ్యత గ్రేడ్ (Grade A / B) ధృవీకరిస్తారు.",
        "batch": "ధృవీకరించబడిన పంటలు SHA-256 భద్రత మరియు QR కోడ్‌తో బ్యాచ్‌లుగా చేయబడతాయి.",
        "trace": "QR కోడ్ స్కాన్ చేసి లేదా /trace/{token} ద్వారా పంట మూలం మరియు నాణ్యతను చూడవచ్చు.",
        "offline": "ఇంటర్నెట్ లేకపోయినా పంట వివరాలు ఫోన్‌లో సేవ్ అయి నెట్‌వర్క్ వచ్చినప్పుడు సింక్ అవుతాయి.",
        "payment": "కొనుగోలుదారు చెల్లింపును FPO బ్యాంకు UTR తో సరిపోల్చి రైతుల ఖాతాల్లో జమ చేస్తుంది."
    },
    "kn": {
        "about": "ಕಿಸಾನ್ ಪಾಸ್‌ಪೋರ್ಟ್ ರೈತರು, FPOಗಳು, ಖರೀದಿದಾರರು ಮತ್ತು ಗ್ರಾಹಕರನ್ನು ಸಂಪರ್ಕಿಸುವ ಆಫ್‌ಲೈನ್-ಮೊದಲ ಕೃಷಿ ವಹಿವಾಟು ಮತ್ತು QR ಟ್ರೇಸಬಿಲಿಟಿ ವೇದಿಕೆಯಾಗಿದೆ.",
        "register": "ರೈತರು ಮೊಬೈಲ್ ಆ್ಯಪ್‌ನಲ್ಲಿ ಫೋನ್ ಸಂಖ್ಯೆ, ಹೆಸರು, ಗ್ರಾಮ ಮತ್ತು ಜಿಲ್ಲೆಯೊಂದಿಗೆ ನೋಂದಾಯಿಸಬಹುದು.",
        "farm": "'ಜಮೀನುಗಳು' ಟ್ಯಾಬ್‌ನಲ್ಲಿ '+' ಒತ್ತಿ ಜಮೀನಿನ ಹೆಸರು, ಬೆಳೆ, ವಿಸ್ತೀರ್ಣ ಮತ್ತು GPS ಉಳಿಸಿ.",
        "harvest": "'ಕೊಯ್ಲು' ಟ್ಯಾಬ್‌ನಲ್ಲಿ ಬೆಳೆ, ತಳಿ, ಪ್ರಮಾಣ ಮತ್ತು GPS ದಾಖಲಿಸಿ. ಧ್ವನಿ ಇನ್‌ಪುಟ್ ಬಳಸಬಹುದು.",
        "verification": "FPO ತಜ್ಞರು ಮಾದರಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಗುಣಮಟ್ಟದ ಗ್ರೇಡ್ (Grade A / B) ಪ್ರಮಾಣೀಕರಿಸುತ್ತಾರೆ.",
        "batch": "ಪರಿಶೀಲಿಸಿದ ಕೊಯ್ಲುಗಳನ್ನು SHA-256 ಮತ್ತು QR ಕೋಡ್‌ನೊಂದಿಗೆ ಬ್ಯಾಚ್ ಮಾಡಲಾಗುತ್ತದೆ.",
        "trace": "QR ಕೋಡ್ ಸ್ಕ್ಯಾನ್ ಮಾಡಿ ಅಥವಾ /trace/{token} ಮೂಲಕ ಬೆಳೆಯ ಮೂಲವನ್ನು ಪರಿಶೀಲಿಸಬಹುದು.",
        "offline": "ಇಂಟರ್ನೆಟ್ ಇಲ್ಲದಿದ್ದರೂ ದಾಖಲೆಗಳು ಫೋನ್‌ನಲ್ಲಿ ಉಳಿದು ನೆಟ್‌ವರ್ಕ್ ಬಂದಾಗ ಸಿಂಕ್ ಆಗುತ್ತವೆ.",
        "payment": "ಖರೀದಿದಾರರ ಪಾವತಿಯನ್ನು ಬ್ಯಾಂಕ್ UTR ಜೊತೆ ಹೊಂದಿಸಿ ರೈತರಿಗೆ ವಿತರಿಸಲಾಗುತ್ತದೆ."
    },
    "ml": {
        "about": "കർഷകർ, FPOകൾ, വാങ്ങുന്നവർ, ഉപഭോക്താക്കൾ എന്നിവരെ ബന്ധിപ്പിക്കുന്ന ഓഫ്‌ലൈൻ-ഫസ്റ്റ് കാർഷിക ഇടപാട് & QR ട്രേസബിലിറ്റി പ്ലാറ്റ്‌ഫോമാണ് കിസാൻ പാസ്‌പോർട്ട്.",
        "register": "കർഷകർക്ക് മൊബൈൽ ആപ്പിൽ ഫോൺ നമ്പർ, പേര്, ഗ്രാമം, ജില്ല എന്നിവ നൽകി രജിസ്റ്റർ ചെയ്യാം.",
        "farm": "'കൃഷിയിടങ്ങൾ' ടാബിൽ '+' അമർത്തി പേര്, വിള, വിസ്തീർണ്ണം, GPS എന്നിവ ചേർക്കുക.",
        "harvest": "'വിളവെടുപ്പ്' ടാബിൽ വിള, ഇനം, അളവ്, GPS എന്നിവ രേഖപ്പെടുത്തുക. വോയ്‌സ് മൈക്ക് ഉപയോഗിക്കാം.",
        "verification": "FPO ഉദ്യോഗസ്ഥർ സാമ്പിളുകൾ പരിശോധിച്ച് ഗ്രേഡ് (Grade A / B) നൽകുന്നു.",
        "batch": "പരിശോധിച്ച വിളകൾ SHA-256 സുരക്ഷയും QR കോഡുമായി ബാച്ചുകളാക്കുന്നു.",
        "trace": "QR കോഡ് സ്കാൻ ചെയ്തോ /trace/{token} വഴിയോ വിളയുടെ ഉത്ഭവം പരിശോധിക്കാം.",
        "offline": "ഇന്റർനെറ്റ് ഇല്ലാതെ തന്നെ വിവരങ്ങൾ ഫോണിൽ സേവ് ആകുകയും നെറ്റ്‌വർക്ക് ലഭിക്കുമ്പോൾ സിങ്ക് ആകുകയും ചെയ്യും.",
        "payment": "വാങ്ങുന്നയാളുടെ പേയ്‌മെന്റ് ബാങ്ക് UTR വഴി പരിശോധിച്ച് കർഷകർക്ക് നൽകുന്നു."
    },
    "bn": {
        "about": "কিসান পাসপোর্ট হলো কৃষক, FPO, ক্রেতা এবং ভোক্তাদের সংযুক্তকারী অফলাইন-প্রথম কৃষি লেনদেন ও QR ট্রেসেবিলিটি প্ল্যাটফর্ম।",
        "register": "কৃষকরা মোবাইল অ্যাপে ফোন নম্বর, নাম, গ্রাম ও জেলা দিয়ে নিবন্ধন করতে পারেন।",
        "farm": "'খামার' ট্যাবে '+' চাপুন এবং জমির নাম, ফসল, আয়তন ও GPS সংরক্ষণ করুন।",
        "harvest": "'ফসল' ট্যাবে ফসলের নাম, জাত, পরিমাণ ও GPS লিখুন। ভয়েস মাইক ব্যবহার করা যাবে।",
        "verification": "FPO পরিদর্শকরা নমুনা পরীক্ষা করে মান গ্রেড (Grade A / B) প্রদান করেন।",
        "batch": "যাচাইকৃত ফসল SHA-256 ও QR কোডসহ ব্যাচে একত্রিত করা হয়।",
        "trace": "QR কোড স্ক্যান করে বা /trace/{token} এ গিয়ে ফসলের উৎস ও মান দেখা যায়।",
        "offline": "ইন্টারনেট না থাকলেও তথ্য ফোনে সংরক্ষিত থাকে এবং নেটওয়ার্ক ফিরলে স্বয়ংক্রিয়ভাবে সিঙ্ক হয়।",
        "payment": "ক্রেতার পেমেন্ট ব্যাংক UTR দিয়ে যাচাই করে কৃষকদের অ্যাকাউন্টে পাঠানো হয়।"
    },
    "gu": {
        "about": "કિસાન પાસપોર્ટ એ ખેડૂતો, FPO, ખરીદદારો અને ગ્રાહકોને જોડતું ઓફલાઇન-ફર્સ્ટ કૃષિ વ્યવહાર અને QR ટ્રેસેબિલિટી પ્લેટફોર્મ છે.",
        "register": "ખેડૂતો મોબાઇલ એપમાં ફોન નંબર, નામ, ગામ અને જિલ્લા સાથે નોંધણી કરી શકે છે.",
        "farm": "'ખેતરો' ટેબમાં '+' દબાવી ખેતરનું નામ, પાક, વિસ્તાર અને GPS સાચવો.",
        "harvest": "'લણણી' ટેબમાં પાક, જાત, જથ્થો અને GPS નોંધો. બોલીને નોંધવા માઇક વાપરી શકો છો.",
        "verification": "FPO નિરીક્ષકો નમૂના તપાસી ગુણવત્તા ગ્રેડ (Grade A / B) આપે છે.",
        "batch": "ચકાસાયેલ પાક SHA-256 અને QR કોડ સાથે બેચમાં એકત્રિત થાય છે.",
        "trace": "QR કોડ સ્કેન કરીને અથવા /trace/{token} પર પાકનું મૂળ અને ગુણવત્તા જોઈ શકાય છે.",
        "offline": "ઇન્ટરનેટ વગર પણ રેકોર્ડ ફોનમાં સચવાય છે અને નેટવર્ક આવતા આપમેળે સિંક થાય છે.",
        "payment": "ખરીદદારની ચુકવણી બેંક UTR સાથે મેળવી ખેડૂતોના ખાતામાં જમા કરાય છે."
    },
    "pa": {
        "about": "ਕਿਸਾਨ ਪਾਸਪੋਰਟ ਕਿਸਾਨਾਂ, FPO, ਖਰੀਦਦਾਰਾਂ ਅਤੇ ਖਪਤਕਾਰਾਂ ਨੂੰ ਜੋੜਨ ਵਾਲਾ ਆਫਲਾਈਨ-ਪਹਿਲ ਖੇਤੀਬਾੜੀ ਲੈਣ-ਦੇਣ ਅਤੇ QR ਟਰੇਸੇਬਿਲਟੀ ਪਲੇਟਫਾਰਮ ਹੈ।",
        "register": "ਕਿਸਾਨ ਮੋਬਾਈਲ ਐਪ ਵਿੱਚ ਫੋਨ ਨੰਬਰ, ਨਾਮ, ਪਿੰਡ ਅਤੇ ਜ਼ਿਲ੍ਹੇ ਨਾਲ ਰਜਿਸਟਰ ਕਰ ਸਕਦੇ ਹਨ।",
        "farm": "'ਖੇਤ' ਟੈਬ ਵਿੱਚ '+' ਦਬਾ ਕੇ ਖੇਤ ਦਾ ਨਾਮ, ਫਸਲ, ਰਕਬਾ ਅਤੇ GPS ਸੇਵ ਕਰੋ।",
        "harvest": "'ਫਸਲ' ਟੈਬ ਵਿੱਚ ਫਸਲ, ਕਿਸਮ, ਮਾਤਰਾ ਅਤੇ GPS ਦਰਜ ਕਰੋ। ਬੋਲ ਕੇ ਦਰਜ ਕਰਨ ਲਈ ਮਾਈਕ ਵਰਤੋ।",
        "verification": "FPO ਨਿਰੀਖਕ ਨਮੂਨੇ ਦੀ ਜਾਂਚ ਕਰਕੇ ਗ੍ਰੇਡ (Grade A / B) ਦਿੰਦੇ ਹਨ।",
        "batch": "ਤਸਦੀਕਸ਼ੁਦਾ ਫਸਲਾਂ SHA-256 ਅਤੇ QR ਕੋਡ ਨਾਲ ਬੈਚ ਵਿੱਚ ਇਕੱਠੀਆਂ ਕੀਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ।",
        "trace": "QR ਕੋਡ ਸਕੈਨ ਕਰਕੇ ਜਾਂ /trace/{token} ਰਾਹੀਂ ਫਸਲ ਦਾ ਮੂਲ ਅਤੇ ਗੁਣਵੱਤਾ ਦੇਖੀ ਜਾ ਸਕਦੀ ਹੈ।",
        "offline": "ਇੰਟਰਨੈੱਟ ਤੋਂ ਬਿਨਾਂ ਵੀ ਰਿਕਾਰਡ ਫੋਨ ਵਿੱਚ ਸੇਵ ਰਹਿੰਦੇ ਹਨ ਅਤੇ ਨੈੱਟਵਰਕ ਆਉਣ 'ਤੇ ਸਿੰਕ ਹੋ ਜਾਂਦੇ ਹਨ।",
        "payment": "ਖਰੀਦਦਾਰ ਦੇ ਭੁਗਤਾਨ ਨੂੰ ਬੈਂਕ UTR ਨਾਲ ਮਿਲਾ ਕੇ ਕਿਸਾਨਾਂ ਦੇ ਖਾਤੇ ਵਿੱਚ ਭੇਜਿਆ ਜਾਂਦਾ ਹੈ।"
    },
}


class AIAssistantService:
    def __init__(self):
        self.gemini_client = None
        if settings.GEMINI_API_KEY:
            try:
                from google import genai
                self.gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
            except Exception as e:
                print(f"[AI Assistant] Notice: Google GenAI initialization: {e}")

    def query(
        self,
        message: str,
        language: str = "en",
        farmer_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        lang_code = (language or "en").split("-")[0].lower()
        lang = lang_code if lang_code in SUPPORTED_AI_LANGS else "en"
        text = message.strip()

        is_harvest_intent, harvest_draft = self.parse_harvest_intent(text, farmer_context)
        if is_harvest_intent:
            return self.format_harvest_response(harvest_draft, lang)

        answer = self.answer_knowledge_query(text, lang)
        return {
            "type": "INFORMATION",
            "reply": answer,
            "language": lang,
            "draft_harvest": None,
            "ready_for_confirmation": False
        }

    def parse_harvest_intent(
        self,
        text: str,
        farmer_context: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
        harvest_keywords = [
            "harvest", "harvested", "crop", "quintal", "qtl", "kg", "ton", "yield",
            "कापणी", "काढणी", "पीक", "क्विंटल", "सोयाबीन", "गहू", "हरभरा", "कापूस", "उत्पादन",
            "फसल", "कटाई", "पैदावार", "அறுவடை", "பயிர்", "சோயா", "పంట", "కోత", "సోయాబీన్",
            "ಕೊಯ್ಲು", "ಬೆಳೆ", "ಸೋಯಾಬೀನ್", "വിള", "വിളവെടുപ്പ്", "ফসল", "কুইন্টাল",
            "પાક", "લણણી", "ફસલ", "ਕਟਾਈ", "ਕੁਇੰਟਲ"
        ]
        text_lower = text.lower()
        has_harvest_word = any(k in text_lower for k in harvest_keywords)

        qty_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:quintals?|qtl|क्विंटल|kg|किलो|ton|टन|কুইন্টাল|குவிண்டால்|క్వింటాల్|ಕ್ವಿಂಟಾಲ್|ക്വിന്റൽ|કિલો|ਕੁਇੰਟਲ)?', text_lower)

        crops_map = {
            "soybean": ("Soybean", "JS-335"),
            "सोयाबीन": ("Soybean", "JS-335"),
            "சோயாபீன்": ("Soybean", "JS-335"),
            "సోయాబీన్": ("Soybean", "JS-335"),
            "ಸೋಯಾಬೀನ್": ("Soybean", "JS-335"),
            "സോയാബീൻ": ("Soybean", "JS-335"),
            "সয়াবিন": ("Soybean", "JS-335"),
            "સોયાબીન": ("Soybean", "JS-335"),
            "ਸੋਇਆਬੀਨ": ("Soybean", "JS-335"),
            "wheat": ("Wheat", "Lokwan"),
            "गहू": ("Wheat", "Lokwan"),
            "गेहूं": ("Wheat", "Lokwan"),
            "கோதுமை": ("Wheat", "Lokwan"),
            "గోధుమ": ("Wheat", "Lokwan"),
            "ಗೋಧಿ": ("Wheat", "Lokwan"),
            "ഗോതമ്പ്": ("Wheat", "Lokwan"),
            "গম": ("Wheat", "Lokwan"),
            "ઘઉં": ("Wheat", "Lokwan"),
            "ਕਣਕ": ("Wheat", "Lokwan"),
            "cotton": ("Cotton", "Bt Cotton"),
            "कापूस": ("Cotton", "Bt Cotton"),
            "कपास": ("Cotton", "Bt Cotton"),
            "gram": ("Gram", "Chana Vijay"),
            "हरभरा": ("Gram", "Chana Vijay"),
            "चना": ("Gram", "Chana Vijay"),
            "onion": ("Onion", "Nashik Red"),
            "कांदा": ("Onion", "Nashik Red"),
            "प्याज": ("Onion", "Nashik Red"),
            "sugarcane": ("Sugarcane", "Co-86032"),
            "ऊस": ("Sugarcane", "Co-86032"),
            "गन्ना": ("Sugarcane", "Co-86032"),
            "maize": ("Maize", "Pioneer"),
            "मका": ("Maize", "Pioneer"),
            "मक्का": ("Maize", "Pioneer"),
        }

        detected_crop = None
        detected_variety = None
        for crop_key, (c_name, v_name) in crops_map.items():
            if crop_key in text_lower:
                detected_crop = c_name
                detected_variety = v_name
                break

        variety_match = re.search(r'(?:variety|वाण|किस्म)\s*[:=]?\s*([a-zA-Z0-9\-_]+)', text, re.IGNORECASE)
        if variety_match:
            detected_variety = variety_match.group(1).strip()

        if detected_crop or (qty_match and has_harvest_word):
            qty = float(qty_match.group(1)) if qty_match else None
            farm_name = farmer_context.get("farm_name", "Primary Farm Plot") if farmer_context else "Primary Farm Plot"
            farm_id = farmer_context.get("farm_id", 1) if farmer_context else 1

            draft = {
                "farm_id": farm_id,
                "farm_name": farm_name,
                "crop_name": detected_crop or "Soybean",
                "variety": detected_variety or "JS-335",
                "quantity": qty,
                "measurement_unit": "Quintals",
                "harvest_date": datetime.utcnow().strftime("%Y-%m-%d"),
                "notes": text.strip()
            }
            return True, draft

        return False, None

    def format_harvest_response(self, draft: Dict[str, Any], lang: str) -> Dict[str, Any]:
        qty = draft.get("quantity")
        crop = draft.get("crop_name")
        variety = draft.get("variety")

        if qty is None:
            if lang == "mr":
                msg = f"मी आपल्या {crop} ({variety}) पिकाची नोंद तयार करत आहे. कृपया एकूण उत्पादन प्रमाण (उदा. 40 क्विंटल) सांगा."
            elif lang == "hi":
                msg = f"मैं आपकी {crop} ({variety}) फसल का विवरण दर्ज कर रहा हूँ। कृपया उत्पादित मात्रा (जैसे 40 क्विंटल) बताएं।"
            else:
                msg = f"I am preparing the harvest record for {crop} ({variety}). Please tell me the quantity harvested (e.g. 40 Quintals)."

            return {
                "type": "HARVEST_DRAFT",
                "reply": msg,
                "language": lang,
                "draft_harvest": draft,
                "ready_for_confirmation": False,
                "missing_fields": ["quantity"]
            }

        if lang == "mr":
            msg = f"मी खालील पीक नोंद तयार केली आहे:\n\n• पीक: {crop}\n• वाण: {variety}\n• प्रमाण: {qty} क्विंटल\n• तारीख: {draft['harvest_date']}\n\nकृपया माहिती तपासून 'नक्की करा (Confirm)' वर क्लिक करा."
        elif lang == "hi":
            msg = f"मैंने फसल का विवरण तैयार किया है:\n\n• फसल: {crop}\n• किस्म: {variety}\n• मात्रा: {qty} क्विंटल\n• तारीख: {draft['harvest_date']}\n\nकृपया विवरण की पुष्टि करें और 'Confirm' पर क्लिक करें।"
        else:
            msg = f"I have prepared your harvest record:\n\n• Crop: {crop}\n• Variety: {variety}\n• Quantity: {qty} Quintals\n• Date: {draft['harvest_date']}\n\nPlease review the details above and click 'Confirm & Submit' to save this harvest."

        return {
            "type": "HARVEST_DRAFT",
            "reply": msg,
            "language": lang,
            "draft_harvest": draft,
            "ready_for_confirmation": True,
            "missing_fields": []
        }

    def answer_knowledge_query(self, query: str, lang: str) -> str:
        q_lower = query.lower()
        kb = KNOWLEDGE_BASE.get(lang, KNOWLEDGE_BASE["en"])
        lang_name = SUPPORTED_AI_LANGS.get(lang, "English")

        if self.gemini_client:
            try:
                system_instruction = f"""You are the Kisan Passport Assistant.
You help smallholder farmers, FPOs, and buyers understand the Kisan Passport platform.
Answer politely and clearly in {lang_name} ({lang}).
Platform Facts:
- Offline-first: Android app records harvests offline using Room DB and syncs via WorkManager.
- Farmers register plots with point GPS and log harvests.
- FPOs verify grain sample quality (Grade A Premium, Grade A Standard, Grade B) and aggregate into batches with SHA-256 Merkle proofs and real scannable QR codes.
- Double-allocation is strictly prohibited.
- Buyers create purchase orders, track logistics (carrier, vehicle, waybill), and verify upon arrival with intake lab remarks.
- Payments are reconciled against bank statements (UTR) and disbursed pro-rata to farmers.
- Consumers scan QR codes (/trace/{{token}}) for origin verification with privacy preservation.
Keep answers helpful and direct."""
                response = self.gemini_client.models.generate_content(
                    model=settings.AI_MODEL,
                    contents=f"{system_instruction}\n\nUser Question: {query}"
                )
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                print(f"[AI Assistant] GenAI query error, falling back to built-in KB: {e}")

        if any(w in q_lower for w in ["what is", "about", "काय आहे", "काय करतो", "kya hai", "परिचय"]):
            return kb["about"]
        if any(w in q_lower for w in ["register", "नोंदणी", "पंजीकरण", "खाते", "account"]):
            return kb["register"]
        if any(w in q_lower for w in ["farm", "शेत", "जमीन", "plot", "gps", "खेत"]):
            return kb["farm"]
        if any(w in q_lower for w in ["harvest", "पीक", "कापणी", "काढणी", "फसल", "उपज"]):
            return kb["harvest"]
        if any(w in q_lower for w in ["verify", "verification", "पडताळणी", "सत्यापन", "grade", "दर्जा"]):
            return kb["verification"]
        if any(w in q_lower for w in ["batch", "बॅच", "aggregate", "sha-256", "एकत्रीकरण"]):
            return kb["batch"]
        if any(w in q_lower for w in ["trace", "qr", "ट्रेस", "क्यूआर", "मागोवा"]):
            return kb["trace"]
        if any(w in q_lower for w in ["offline", "इंटरनेट", "नेटवर्क", "सिंक", "sync"]):
            return kb["offline"]
        if any(w in q_lower for w in ["payment", "पैसे", "रक्कम", "भुगतान", "बँक", "bank", "disburse"]):
            return kb["payment"]

        if lang == "mr":
            return f"किसान पासपोर्ट मदतनीस:\n{kb['about']}\n\nतुम्ही शेत नोंदणी, पीक नोंदणी, FPO पडताळणी किंवा पेमेंट बद्दल विचारू शकता."
        elif lang == "hi":
            return f"किसान पासपोर्ट सहायक:\n{kb['about']}\n\nआप खेत पंजीकरण, फसल प्रविष्टि, एफपीओ सत्यापन या भुगतान के बारे में पूछ सकते हैं।"
        elif lang in kb:
            return kb["about"]
        return f"Kisan Passport Assistant:\n{kb['about']}\n\nYou can ask about farm registration, harvest logging, FPO verification, QR traceability, or payment settlements."


ai_service = AIAssistantService()
