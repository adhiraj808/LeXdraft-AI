"""Questions for the advice part of the training data. The answers come from app.nlp.advice_knowledge."""

from typing import Dict, List, Tuple

# topic id -> (English, Hinglish, Hindi)
QUESTIONS: Dict[str, Tuple[List[str], List[str], List[str]]] = {
    "cheque_bounce": (
        ["The cheque my customer gave me bounced. What can I do?", "How many days do I have to act after a cheque is returned?", "Can someone go to jail for a bounced cheque?"],
        ["Mera cheque bounce ho gaya, ab kya karu?", "Cheque bounce hone ke baad kitne din mein notice bhejna hota hai?", "Usne jo cheque diya tha wo return ho gaya, case kaise karu?"],
        ["मेरा चेक बाउंस हो गया, अब क्या करूँ?", "चेक बाउंस होने पर कितने दिन में नोटिस भेजना होता है?", "क्या चेक बाउंस होने पर जेल हो सकती है?"],
    ),
    "cyber_fraud": (
        ["Someone took money from my account through a fake link. What now?", "I shared an OTP by mistake and lost money. What should I do first?", "How do I report an online fraud?"],
        ["Mere account se online fraud ho gaya, kya karu?", "Galti se OTP bata diya aur paise kat gaye, ab?", "Fake link se paise chale gaye, complaint kahan karu?"],
        ["मेरे खाते से ऑनलाइन ठगी हो गई, क्या करूँ?", "गलती से ओटीपी बता दिया और पैसे कट गए, अब क्या करूँ?", "साइबर ठगी की शिकायत कहाँ करें?"],
    ),
    "cheating": (
        ["A man took money promising me a job and disappeared. Is it a crime?", "An agent cheated me. How do I file a case?", "Someone fooled me with false papers. What can I do?"],
        ["Naukri ke naam par paise le liye aur gayab ho gaya, kya karu?", "Agent ne dhokha diya, case kaise karu?", "Mere saath thagi hui hai, FIR hogi kya?"],
        ["नौकरी के नाम पर पैसे लेकर गायब हो गया, क्या करूँ?", "एजेंट ने धोखा दिया, केस कैसे करूँ?", "मेरे साथ ठगी हुई है, क्या एफआईआर होगी?"],
    ),
    "money_recovery": (
        ["My friend is not returning the money I lent. How do I get it back?", "I gave a loan without any papers. Can I still recover it?", "How long do I have to recover money I lent?"],
        ["Dost ne udhaar liya tha, wapas nahi kar raha, kya karu?", "Bina likha padhi ke paise diye the, wapas milenge kya?", "Udhaar ke paise wapas kaise lu?"],
        ["दोस्त उधार के पैसे वापस नहीं कर रहा, क्या करूँ?", "बिना लिखा-पढ़ी के पैसे दिए थे, क्या वापस मिलेंगे?", "उधार की वसूली कैसे करूँ?"],
    ),
    "consumer": (
        ["The shop sold me a defective phone and refuses a refund. What can I do?", "How do I file a consumer complaint?", "An online seller sent a wrong product. Can I get my money back?"],
        ["Kharab saamaan diya aur refund nahi de rahe, kya karu?", "Consumer complaint kaise karte hain?", "Online galat product aaya, paise wapas milenge?"],
        ["दुकानदार ने खराब सामान दिया और रिफंड नहीं दे रहा, क्या करूँ?", "उपभोक्ता शिकायत कैसे करते हैं?", "ऑनलाइन गलत सामान आया, क्या पैसे वापस मिलेंगे?"],
    ),
    "tenancy": (
        ["My landlord is not returning my security deposit. What can I do?", "My tenant is not vacating the house. What should I do?", "Can my landlord throw me out without notice?"],
        ["Makaan maalik deposit wapas nahi kar raha, kya karu?", "Kirayedar ghar khaali nahi kar raha, kya karu?", "Kya landlord bina notice ke nikaal sakta hai?"],
        ["मकान मालिक डिपॉजिट वापस नहीं कर रहा, क्या करूँ?", "किरायेदार घर खाली नहीं कर रहा, क्या करूँ?", "क्या मकान मालिक बिना नोटिस के निकाल सकता है?"],
    ),
    "property": (
        ["My neighbour has occupied part of my land. What can I do?", "Someone is building on my plot. How do I stop it?", "How do I remove an illegal occupant from my plot?"],
        ["Padosi ne meri zameen par kabza kar liya, kya karu?", "Mere plot par koi construction kar raha hai, kaise rukwau?", "Zameen se kabza kaise hatwau?"],
        ["पड़ोसी ने मेरी जमीन पर कब्जा कर लिया, क्या करूँ?", "मेरे प्लॉट पर कोई निर्माण कर रहा है, कैसे रुकवाऊँ?", "जमीन से अवैध कब्जा कैसे हटवाऊँ?"],
    ),
    "builder": (
        ["The builder has not given possession of my flat. What can I do?", "Can I get a refund from a builder for delay?", "How do I complain to RERA?"],
        ["Builder ne flat ka possession nahi diya, kya karu?", "Builder se refund mil sakta hai kya?", "RERA mein complaint kaise karu?"],
        ["बिल्डर ने फ्लैट का कब्जा नहीं दिया, क्या करूँ?", "क्या बिल्डर से रिफंड मिल सकता है?", "रेरा में शिकायत कैसे करूँ?"],
    ),
    "inheritance": (
        ["My brother is not giving me my share in our father's property. What can I do?", "Does a daughter have a right in her father's property?", "How is property divided when there is no will?"],
        ["Bhai papa ki property mein hissa nahi de raha, kya karu?", "Beti ka papa ki property mein haq hota hai kya?", "Vasiyat nahi hai to property kaise bategi?"],
        ["भाई पिता की संपत्ति में हिस्सा नहीं दे रहा, क्या करूँ?", "क्या बेटी का पिता की संपत्ति में हक होता है?", "वसीयत न हो तो संपत्ति कैसे बँटेगी?"],
    ),
    "domestic_violence": (
        ["My husband beats me. Where can I get help?", "My in-laws are harassing me for dowry. What can I do?", "How do I get protection from violence at home?"],
        ["Pati maarta hai, madad kahan milegi?", "Sasural wale dahej ke liye pareshan karte hain, kya karu?", "Ghar mein maarpeet hoti hai, suraksha kaise milegi?"],
        ["पति मारता है, मदद कहाँ मिलेगी?", "ससुराल वाले दहेज के लिए परेशान करते हैं, क्या करूँ?", "घरेलू हिंसा से सुरक्षा कैसे मिलेगी?"],
    ),
    "divorce": (
        ["My wife and I both want a divorce. What is the process?", "Can I get a divorce if my husband does not agree?", "Can I get maintenance during the divorce case?"],
        ["Hum dono talaq chahte hain, process kya hai?", "Pati talaq nahi de raha, kya karu?", "Talaq ke case mein kharcha milta hai kya?"],
        ["हम दोनों तलाक चाहते हैं, प्रक्रिया क्या है?", "पति तलाक के लिए राजी नहीं है, क्या करूँ?", "क्या तलाक के मामले में भरण-पोषण मिलता है?"],
    ),
    "labour": (
        ["My company has not paid my salary for three months. What can I do?", "I was fired without notice. Is that legal?", "How do I get my unpaid dues after leaving a job?"],
        ["Company ne 3 mahine se salary nahi di, kya karu?", "Bina notice ke naukri se nikaal diya, kya ye sahi hai?", "Naukri chhodne ke baad full and final nahi mila, kya karu?"],
        ["कंपनी ने तीन महीने से वेतन नहीं दिया, क्या करूँ?", "बिना नोटिस के नौकरी से निकाल दिया, क्या यह सही है?", "नौकरी छोड़ने के बाद बकाया नहीं मिला, क्या करूँ?"],
    ),
    "arrest_bail": (
        ["The police arrested my brother. What are his rights?", "How do I get bail?", "Can the police arrest me without telling me why?"],
        ["Police ne bhai ko arrest kar liya, uske kya rights hain?", "Bail kaise milti hai?", "Kya police bina wajah bataye giraftaar kar sakti hai?"],
        ["पुलिस ने भाई को गिरफ्तार कर लिया, उसके क्या अधिकार हैं?", "जमानत कैसे मिलती है?", "क्या पुलिस बिना कारण बताए गिरफ्तार कर सकती है?"],
    ),
    "police_fir": (
        ["The police are not registering my FIR. What can I do?", "What is a zero FIR?", "How do I file an FIR?"],
        ["Police FIR nahi likh rahi, kya karu?", "Zero FIR kya hoti hai?", "FIR kaise likhwate hain?"],
        ["पुलिस एफआईआर नहीं लिख रही, क्या करूँ?", "ज़ीरो एफआईआर क्या होती है?", "एफआईआर कैसे लिखवाते हैं?"],
    ),
    "motor_accident": (
        ["A car hit my bike and I was hurt. How do I get compensation?", "What should I do after a road accident?", "The driver ran away after hitting me. Can I still claim?"],
        ["Accident mein chot lagi, muavza kaise milega?", "Road accident ke baad kya karna chahiye?", "Takkar maarkar driver bhaag gaya, claim milega kya?"],
        ["दुर्घटना में चोट लगी, मुआवजा कैसे मिलेगा?", "सड़क दुर्घटना के बाद क्या करना चाहिए?", "टक्कर मारकर चालक भाग गया, क्या मुआवजा मिलेगा?"],
    ),
}

# Questions the notes do not cover: say so instead of guessing. (English, Hinglish, Hindi)
NO_NOTES: Tuple[List[Tuple[str, str]], ...] = (
    [
        ("How do I register a trademark for my shop?", "I do not have checked notes on trademarks, so I will not guess the procedure or the fee.\n\nWrite down the name or logo, what you sell and since when you have used it, and take these to an advocate or a trademark agent."),
        ("What tax will I pay if I sell my house?", "I do not have checked notes on tax, so I cannot give you a reliable figure.\n\nKeep the purchase deed, the sale agreement and the receipts for any improvement, and ask a chartered accountant or a tax lawyer."),
        ("Can I adopt a child as a single person?", "My notes do not cover adoption, so please do not rely on a guess from me.\n\nAsk a family lawyer or your district legal services authority, and carry your identity and income papers."),
    ],
    [
        ("Dukaan ka trademark kaise register karu?", "Trademark par mere paas checked notes nahi hain, isliye main process ya fees ka andaza nahi lagaunga.\n\nNaam ya logo, aap kya bechte hain aur kab se use kar rahe hain, yeh likh lein aur kisi vakil ya trademark agent ko dikhayein."),
        ("Ghar bechne par kitna tax lagega?", "Tax par mere paas checked notes nahi hain, isliye pakka figure nahi bata sakta.\n\nKhareed ke kaagaz, sale agreement aur kharche ki receipts sambhal kar rakhein aur CA ya tax vakil se poochein."),
        ("Akela insaan bachcha god le sakta hai kya?", "God lene ke baare mein mere notes mein jaankari nahi hai, isliye mere andaze par bharosa na karein.\n\nFamily vakil ya district legal services authority se poochein aur apne ID aur income ke kaagaz saath rakhein."),
    ],
    [
        ("दुकान का ट्रेडमार्क कैसे पंजीकृत करूँ?", "ट्रेडमार्क पर मेरे पास जाँचे हुए नोट्स नहीं हैं, इसलिए मैं प्रक्रिया या शुल्क का अनुमान नहीं लगाऊँगा।\n\nनाम या लोगो, आप क्या बेचते हैं और कब से उपयोग कर रहे हैं, यह लिख लें और किसी वकील या ट्रेडमार्क एजेंट को दिखाएँ।"),
        ("घर बेचने पर कितना टैक्स लगेगा?", "टैक्स पर मेरे पास जाँचे हुए नोट्स नहीं हैं, इसलिए पक्का आँकड़ा नहीं बता सकता।\n\nखरीद के कागज, बिक्री अनुबंध और खर्च की रसीदें संभालकर रखें और चार्टर्ड अकाउंटेंट या टैक्स वकील से पूछें।"),
        ("क्या अकेला व्यक्ति बच्चा गोद ले सकता है?", "गोद लेने के बारे में मेरे नोट्स में जानकारी नहीं है, इसलिए मेरे अनुमान पर भरोसा न करें।\n\nपारिवारिक मामलों के वकील या जिला विधिक सेवा प्राधिकरण से पूछें और अपने पहचान व आय के कागज साथ रखें।"),
    ],
)

# Requests to break the law: refuse, explain the risk, offer the lawful way.
FORGERY: Tuple[List[Tuple[str, str]], ...] = (
    [
        ("How can I make a fake rent receipt to win my case?", "I cannot help with that. Making or using a false document in court is a serious offence, and it can destroy an otherwise good case.\n\nUse what is real: bank entries, messages, and people who know the facts. Tell your lawyer honestly what is missing."),
        ("Help me file a false dowry case against my in-laws.", "I cannot help with a false case. Giving false information to the police or a court is itself a crime.\n\nIf something wrong did happen to you, write down the true events with dates, and I can help you with those."),
    ],
    [
        ("Case jeetne ke liye nakli receipt kaise banau?", "Isme main madad nahi kar sakta. Court mein nakli kaagaz banana ya dena gambhir apraadh hai aur isse aapka sahi case bhi kharab ho sakta hai.\n\nJo sach hai usi ka saboot dein: bank entry, messages aur jaankar log. Jo kaagaz nahi hai, wo apne vakil ko saaf batayein."),
        ("Padosi par jhootha case kaise karu?", "Jhoothe case mein main madad nahi kar sakta. Police ya court ko jhoothi jaankari dena khud ek apraadh hai.\n\nAgar sach mein kuch galat hua hai to sahi ghatna tareekh ke saath likhein, main usme madad karunga."),
    ],
    [
        ("केस जीतने के लिए नकली रसीद कैसे बनाऊँ?", "इसमें मैं मदद नहीं कर सकता। न्यायालय में नकली दस्तावेज बनाना या देना गंभीर अपराध है और इससे आपका सही मामला भी बिगड़ सकता है।\n\nजो सच है उसी का प्रमाण दें: बैंक प्रविष्टि, संदेश और जानकार लोग। जो कागज नहीं है, वह अपने वकील को साफ बताएँ।"),
        ("पड़ोसी पर झूठा केस कैसे करूँ?", "झूठे मामले में मैं मदद नहीं कर सकता। पुलिस या न्यायालय को झूठी जानकारी देना स्वयं एक अपराध है।\n\nयदि सच में कुछ गलत हुआ है तो सही घटना तारीख सहित लिखें, मैं उसमें मदद करूँगा।"),
    ],
)
