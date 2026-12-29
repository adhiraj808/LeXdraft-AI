"""Short, checked notes on the legal problems people ask about most, in three languages.

Used in three ways: as the answer when no AI engine is available, as the reference an AI answer must
be based on, and as the seed of the RAG store. Law as of December 2026 (BNS/BNSS since 1 July 2024,
Labour Codes since 21 November 2025). When a law changes, change it here and re-run the tests.
"""

import re
from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple

from app.nlp.language import with_gloss

AnswerLanguage = Literal["en", "hi", "hinglish"]


@dataclass(frozen=True)
class Note:
    title: str
    summary: str
    steps: Tuple[str, ...]


@dataclass(frozen=True)
class Topic:
    id: str
    case_type: str
    # (pattern read against the question plus its English legal terms, weight)
    signals: Tuple[Tuple[str, int], ...]
    laws: Tuple[str, ...]
    notes: Dict[AnswerLanguage, Note]
    # Shown first when waiting costs the person money, liberty or safety.
    helpline: str = ""


HELPLINE_LEGAL_AID = "NALSA free legal aid: 15100"

DISCLAIMER: Dict[AnswerLanguage, str] = {
    "en": "This is general information, not advice from a lawyer. Deadlines and remedies depend on your facts and state: confirm with an advocate or call free legal aid on 15100.",
    "hinglish": "Yeh general jaankari hai, vakil ki salah nahi. Deadline aur remedy aapke facts aur state par depend karte hain: vakil se confirm karein ya free legal aid 15100 par call karein.",
    "hi": "यह सामान्य जानकारी है, वकील की सलाह नहीं। समय-सीमा और उपाय आपके तथ्यों और राज्य पर निर्भर करते हैं: किसी अधिवक्ता से पुष्टि करें या निःशुल्क कानूनी सहायता 15100 पर कॉल करें।",
}

TOPICS: Tuple[Topic, ...] = (
    Topic(
        "cheque_bounce", "Criminal",
        ((r"\bcheque", 3), (r"\bbounce|\bdishono", 2), (r"\b138\b", 3), (r"\binsufficient", 1)),
        ("Negotiable Instruments Act, 1881: Sections 138 and 142",),
        {
            "en": Note(
                "Cheque bounce",
                "If a cheque given to pay a debt is returned unpaid, the person who issued it can be prosecuted under Section 138. The time limits are strict, so count the days from the bank's return memo.",
                (
                    "Collect the original cheque and the bank's return memo.",
                    "Send a written demand notice to the drawer within 30 days of learning that the cheque was returned. If the 30 days have passed but the cheque is still valid (usually 3 months from its date), deposit it again: a new return memo gives a new 30 days.",
                    "The drawer then has 15 days from receiving the notice to pay.",
                    "If they do not pay, file a complaint before the Magistrate within one month after those 15 days end.",
                    "The court can order up to 2 years' imprisonment, a fine of up to twice the cheque amount, or both. You can also file a civil suit to recover the money.",
                ),
            ),
            "hinglish": Note(
                "Cheque bounce",
                "Agar karz ya payment ke liye diya gaya cheque bounce ho jaye, to cheque dene wale par Section 138 mein case ho sakta hai. Time limit sakht hai, isliye din bank ke return memo se ginein.",
                (
                    "Original cheque aur bank ka return memo sambhal kar rakhein.",
                    "Cheque wapas aane ki jaankari milne ke 30 din ke andar likhit demand notice bhejein. 30 din nikal gaye par cheque abhi valid hai (aam taur par apni date se 3 mahine), to use dobara bank mein lagayein: naye return memo se naye 30 din milte hain.",
                    "Notice milne ke baad saamne wale ke paas payment ke liye 15 din hote hain.",
                    "Paisa na mile to un 15 dinon ke baad ek mahine ke andar Magistrate ke paas complaint file karein.",
                    "Court 2 saal tak ki jail, cheque amount ke dugne tak ka fine, ya dono de sakta hai. Paise ki recovery ke liye alag se civil suit bhi ho sakta hai.",
                ),
            ),
            "hi": Note(
                "चेक बाउंस",
                "यदि देनदारी चुकाने के लिए दिया गया चेक बाउंस हो जाए, तो चेक देने वाले पर धारा 138 में मुकदमा हो सकता है। समय-सीमा सख्त है, इसलिए दिन बैंक के रिटर्न मेमो से गिनें।",
                (
                    "मूल चेक और बैंक का रिटर्न मेमो सुरक्षित रखें।",
                    "चेक लौटने की जानकारी मिलने के 30 दिन के भीतर लिखित माँग नोटिस भेजें। 30 दिन निकल गए हों पर चेक अभी वैध हो (आमतौर पर अपनी तारीख से 3 महीने), तो उसे दोबारा बैंक में लगाएँ: नए रिटर्न मेमो से नए 30 दिन मिलते हैं।",
                    "नोटिस मिलने के बाद चेक देने वाले के पास भुगतान के लिए 15 दिन होते हैं।",
                    "भुगतान न हो तो उन 15 दिनों के बाद एक महीने के भीतर मजिस्ट्रेट के समक्ष परिवाद दायर करें।",
                    "न्यायालय 2 वर्ष तक का कारावास, चेक राशि के दोगुने तक जुर्माना, या दोनों दे सकता है। पैसे की वसूली के लिए सिविल वाद भी किया जा सकता है।",
                ),
            ),
        },
    ),
    Topic(
        "cyber_fraud", "Criminal",
        ((r"\bcyber\b", 4), (r"\botp\b|\bphishing\b|\bupi\b|\bonline (?:fraud|scam|payment)", 3), (r"\bbank account\b", 1), (r"\bhack", 2), (r"\bfraud\b", 1)),
        ("Bharatiya Nyaya Sanhita, 2023: Sections 318 and 319 (cheating)", "Information Technology Act, 2000: Sections 66C and 66D"),
        {
            "en": Note(
                "Online or bank fraud",
                "Speed matters more than anything else: the money can sometimes be frozen if you report within hours. Your bank's liability also depends on how quickly you tell it.",
                (
                    "Call the national cyber fraud helpline 1930 now, then file the complaint on cybercrime.gov.in.",
                    "Tell your bank immediately through its app or helpline, block the card or account, and note the complaint number.",
                    "Keep the transaction IDs, SMS, call logs and screenshots. Do not delete the chat.",
                    "If the bank does not resolve it, complain to the RBI Ombudsman.",
                    "Never share an OTP or install a screen-sharing app for someone who offers a refund.",
                ),
            ),
            "hinglish": Note(
                "Online ya bank fraud",
                "Sabse zaroori cheez speed hai: kuch ghanton mein report karne par paisa freeze ho sakta hai. Bank ki zimmedari bhi is par depend karti hai ki aapne kitni jaldi bataya.",
                (
                    "Abhi 1930 (national cyber fraud helpline) par call karein, phir cybercrime.gov.in par complaint file karein.",
                    "Bank ko app ya helpline se turant batayein, card ya account block karwayein aur complaint number likh lein.",
                    "Transaction ID, SMS, call log aur screenshot sambhal kar rakhein. Chat delete na karein.",
                    "Bank solve na kare to RBI Ombudsman ko complaint karein.",
                    "Refund ke naam par kisi ko OTP na dein aur screen-sharing app install na karein.",
                ),
            ),
            "hi": Note(
                "ऑनलाइन या बैंक धोखाधड़ी",
                "सबसे ज़रूरी बात जल्दी करना है: कुछ घंटों में सूचना देने पर पैसा रोका जा सकता है। बैंक की ज़िम्मेदारी भी इस पर निर्भर करती है कि आपने कितनी जल्दी बताया।",
                (
                    "अभी राष्ट्रीय साइबर धोखाधड़ी हेल्पलाइन 1930 पर कॉल करें, फिर cybercrime.gov.in पर शिकायत दर्ज करें।",
                    "बैंक को ऐप या हेल्पलाइन से तुरंत बताएँ, कार्ड या खाता ब्लॉक कराएँ और शिकायत संख्या लिख लें।",
                    "ट्रांज़ैक्शन आईडी, एसएमएस, कॉल लॉग और स्क्रीनशॉट सुरक्षित रखें। चैट न मिटाएँ।",
                    "बैंक समाधान न करे तो आरबीआई लोकपाल से शिकायत करें।",
                    "रिफंड के नाम पर किसी को ओटीपी न दें और स्क्रीन-शेयरिंग ऐप इंस्टॉल न करें।",
                ),
            ),
        },
        helpline="Cyber fraud: 1930",
    ),
    Topic(
        "cheating", "Criminal",
        ((r"\bcheat", 3), (r"\bfraud\b", 2), (r"\bfake\b|\bforg", 1), (r"\b420\b", 3)),
        ("Bharatiya Nyaya Sanhita, 2023: Section 318(4) (earlier Section 420 IPC)", "Bharatiya Nyaya Sanhita, 2023: Section 316 (criminal breach of trust)", "BNSS, 2023: Sections 173 and 175(3)"),
        {
            "en": Note(
                "Cheating and fraud",
                "Cheating means the other person deceived you from the start to make you part with money or property. A broken promise alone is usually a civil dispute, so evidence of the early intention matters.",
                (
                    "Write down who said what, when, and how the money or property was handed over.",
                    "Collect messages, receipts, transfer records and names of people who were present.",
                    "Give a written complaint at any police station: an FIR can be registered regardless of where it happened.",
                    "If the police refuse, send the complaint to the Superintendent of Police, then apply to the Magistrate under Section 175(3) BNSS.",
                    "To get the money back, also consider a civil recovery suit: a criminal case punishes, it does not automatically refund.",
                ),
            ),
            "hinglish": Note(
                "Dhokhadhadi",
                "Cheating tab banti hai jab saamne wale ne shuru se hi dhokha dekar paisa ya property li ho. Sirf wada todna aksar civil matter hota hai, isliye shuruaati niyat ka saboot zaroori hai.",
                (
                    "Likh lein ki kisne kab kya kaha aur paisa ya property kaise di gayi.",
                    "Messages, receipts, transfer record aur wahan maujood logon ke naam ikattha karein.",
                    "Kisi bhi police station mein likhit complaint dein: ghatna kahin ki bhi ho, FIR darj ho sakti hai.",
                    "Police mana kare to Superintendent of Police ko complaint bhejein, phir Section 175(3) BNSS mein Magistrate ke paas application dein.",
                    "Paisa wapas pane ke liye civil recovery suit bhi sochein: criminal case saza deta hai, paisa apne aap wapas nahi dilata.",
                ),
            ),
            "hi": Note(
                "धोखाधड़ी",
                "धोखाधड़ी तब बनती है जब सामने वाले ने शुरू से ही धोखा देकर पैसा या संपत्ति ली हो। केवल वादा तोड़ना अक्सर सिविल विवाद होता है, इसलिए शुरुआती नीयत का सबूत ज़रूरी है।",
                (
                    "लिख लें कि किसने कब क्या कहा और पैसा या संपत्ति कैसे दी गई।",
                    "संदेश, रसीदें, ट्रांसफर रिकॉर्ड और मौजूद लोगों के नाम इकट्ठा करें।",
                    "किसी भी थाने में लिखित शिकायत दें: घटना कहीं की भी हो, एफआईआर दर्ज हो सकती है।",
                    "पुलिस मना करे तो पुलिस अधीक्षक को शिकायत भेजें, फिर बीएनएसएस की धारा 175(3) में मजिस्ट्रेट को आवेदन दें।",
                    "पैसा वापस पाने के लिए सिविल वसूली वाद पर भी विचार करें: आपराधिक मुकदमा सज़ा देता है, पैसा अपने आप नहीं लौटाता।",
                ),
            ),
        },
    ),
    Topic(
        "money_recovery", "Civil",
        ((r"\brecovery\b", 2), (r"\bloan\b|\blent\b|\bborrow", 3), (r"\bdues?\b|\bunpaid\b|\bowes?\b|\brefund\b|\bmoney back\b", 2), (r"\bcontract\b|\bagreement\b|\bbreach\b", 2), (r"\badvance\b", 1)),
        ("Limitation Act, 1963: three years for most money claims", "Code of Civil Procedure, 1908: Order 37 (summary suit)", "Indian Contract Act, 1872: Section 73"),
        {
            "en": Note(
                "Recovering money",
                "You can sue for money that was lent or is due under an agreement. For most claims the suit must be filed within 3 years, and a written acknowledgement of the debt before that restarts the period.",
                (
                    "Collect proof: agreement, transfer record, messages in which the other person admits the debt.",
                    "Send a legal notice asking for payment by a fixed date.",
                    "If the debt is in writing, ask a lawyer about a summary suit under Order 37 CPC, which is faster.",
                    "Otherwise file a civil recovery suit where the defendant lives or where the transaction took place.",
                    "Lok Adalat or mediation can settle it sooner and without court fees.",
                ),
            ),
            "hinglish": Note(
                "Paise ki recovery",
                "Udhaar diya hua ya agreement ka baaki paisa court ke zariye wapas liya ja sakta hai. Zyadatar cases mein suit 3 saal ke andar file karna hota hai, aur us se pehle karz ki likhit manzoori mile to period dobara shuru hota hai.",
                (
                    "Saboot ikattha karein: agreement, transfer record, aur messages jinmein saamne wala paisa maan raha ho.",
                    "Legal notice bhejkar ek tay date tak payment maangein.",
                    "Karz likhit mein ho to vakil se Order 37 CPC ke summary suit ke baare mein poochein, yeh jaldi hota hai.",
                    "Warna civil recovery suit wahan file karein jahan defendant rehta hai ya jahan len-den hua.",
                    "Lok Adalat ya mediation se maamla jaldi aur bina court fee ke sulajh sakta hai.",
                ),
            ),
            "hi": Note(
                "पैसे की वसूली",
                "उधार दिया हुआ या अनुबंध का बकाया पैसा न्यायालय के ज़रिए वापस लिया जा सकता है। अधिकतर मामलों में वाद 3 वर्ष के भीतर दायर करना होता है, और उससे पहले कर्ज़ की लिखित स्वीकृति मिले तो अवधि फिर शुरू होती है।",
                (
                    "सबूत इकट्ठा करें: अनुबंध, ट्रांसफर रिकॉर्ड, और संदेश जिनमें सामने वाला देनदारी मान रहा हो।",
                    "कानूनी नोटिस भेजकर एक तय तारीख तक भुगतान माँगें।",
                    "कर्ज़ लिखित हो तो वकील से सी.पी.सी. के आदेश 37 के संक्षिप्त वाद के बारे में पूछें, यह जल्दी होता है।",
                    "अन्यथा सिविल वसूली वाद वहाँ दायर करें जहाँ प्रतिवादी रहता है या जहाँ लेन-देन हुआ।",
                    "लोक अदालत या मध्यस्थता से मामला जल्दी और बिना न्यायालय शुल्क के सुलझ सकता है।",
                ),
            ),
        },
    ),
    Topic(
        "consumer", "Civil",
        ((r"\bconsumer\b", 4), (r"\bdefective\b|\bwarranty\b|\bdeficien", 3), (r"\brefund\b|\breplace", 1), (r"\bproduct\b|\bflipkart\b|\bamazon\b|\bseller\b|\binsurance\b", 1)),
        ("Consumer Protection Act, 2019: Sections 34, 35 and 69",),
        {
            "en": Note(
                "Consumer complaint",
                "If you paid for a product or service and it was defective or not delivered as promised, the Consumer Commission can order a refund, replacement or compensation. You can file without a lawyer, within 2 years.",
                (
                    "Keep the bill, warranty card, photos and your messages with the seller.",
                    "Complain to the company in writing and give it a fixed time to reply.",
                    "Call the National Consumer Helpline on 1915: many cases are settled at this stage.",
                    "If that fails, file online on the e-Jagriti portal. The District Commission hears cases where you paid up to Rs. 50 lakh.",
                ),
            ),
            "hinglish": Note(
                "Consumer complaint",
                "Aapne paisa diya aur product ya service kharab nikli ya wade ke hisaab se nahi mili, to Consumer Commission refund, replacement ya compensation dilwa sakta hai. Bina vakil ke bhi file kar sakte hain, 2 saal ke andar.",
                (
                    "Bill, warranty card, photo aur seller ke saath hue messages rakhein.",
                    "Company ko likhit complaint dein aur jawab ke liye ek tay samay dein.",
                    "National Consumer Helpline 1915 par call karein: kai cases yahin sulajh jaate hain.",
                    "Kaam na bane to e-Jagriti portal par online case file karein. Jahan aapne Rs. 50 lakh tak pay kiya ho, wahan District Commission sunta hai.",
                ),
            ),
            "hi": Note(
                "उपभोक्ता शिकायत",
                "आपने पैसा दिया और सामान या सेवा खराब निकली या वादे के अनुसार नहीं मिली, तो उपभोक्ता आयोग रिफंड, बदली या मुआवज़ा दिला सकता है। आप बिना वकील के भी, 2 वर्ष के भीतर, शिकायत कर सकते हैं।",
                (
                    "बिल, वारंटी कार्ड, फ़ोटो और विक्रेता के साथ हुए संदेश रखें।",
                    "कंपनी को लिखित शिकायत दें और जवाब के लिए एक तय समय दें।",
                    "राष्ट्रीय उपभोक्ता हेल्पलाइन 1915 पर कॉल करें: कई मामले यहीं सुलझ जाते हैं।",
                    "काम न बने तो ई-जागृति पोर्टल पर ऑनलाइन मामला दायर करें। जहाँ आपने 50 लाख रुपये तक भुगतान किया हो, वहाँ ज़िला आयोग सुनवाई करता है।",
                ),
            ),
        },
        helpline="Consumer helpline: 1915",
    ),
    Topic(
        "tenancy", "Property Dispute",
        ((r"\btenan", 3), (r"\blandlord\b", 3), (r"\brent\b", 2), (r"\bdeposit\b", 2), (r"\bevict", 2)),
        ("Transfer of Property Act, 1882: Sections 106 and 108", "The Rent Control or Tenancy Act of your state"),
        {
            "en": Note(
                "Rent, deposit and eviction",
                "A landlord cannot throw a tenant out, cut electricity or water, or change the locks on their own: eviction needs notice and a court or rent authority order. The deposit must be returned after fair deductions.",
                (
                    "Find your rent agreement, rent payment records and proof of the deposit.",
                    "Deposit not returned: send a written demand with your account details and a deadline, then a legal notice, then a recovery suit.",
                    "Threatened with eviction: ask for the notice in writing. A month-to-month tenancy normally needs 15 days' notice.",
                    "Locked out by force: call the police (112) and file for restoration of possession within 6 months.",
                    "A landlord whose tenant does not pay should send a notice and file an eviction case under the state's law.",
                ),
            ),
            "hinglish": Note(
                "Kiraya, deposit aur eviction",
                "Makaan malik apni marzi se kirayedar ko nikal nahi sakta, bijli-paani nahi kaat sakta aur taala nahi badal sakta: iske liye notice aur court ya rent authority ka order chahiye. Deposit jayaz katauti ke baad wapas karna hota hai.",
                (
                    "Rent agreement, kiraya dene ka record aur deposit ka saboot nikal lein.",
                    "Deposit wapas na mile to account details aur deadline ke saath likhit demand bhejein, phir legal notice, phir recovery suit.",
                    "Ghar khali karne ko kaha ja raha ho to likhit notice maangein. Month-to-month tenancy mein aam taur par 15 din ka notice zaroori hai.",
                    "Zabardasti bahar kar diya ho to police (112) ko call karein aur 6 mahine ke andar possession wapas pane ka case karein.",
                    "Kirayedar kiraya na de to makaan malik notice bhejkar state ke kanoon mein eviction case file kare.",
                ),
            ),
            "hi": Note(
                "किराया, डिपॉज़िट और बेदखली",
                "मकान मालिक अपनी मर्ज़ी से किराएदार को निकाल नहीं सकता, बिजली-पानी नहीं काट सकता और ताला नहीं बदल सकता: इसके लिए नोटिस और न्यायालय या किराया प्राधिकारी का आदेश चाहिए। डिपॉज़िट उचित कटौती के बाद लौटाना होता है।",
                (
                    "किराया अनुबंध, किराया देने का रिकॉर्ड और डिपॉज़िट का सबूत निकाल लें।",
                    "डिपॉज़िट वापस न मिले तो खाते की जानकारी और समय-सीमा के साथ लिखित माँग भेजें, फिर कानूनी नोटिस, फिर वसूली वाद।",
                    "घर खाली करने को कहा जा रहा हो तो लिखित नोटिस माँगें। माह-दर-माह किराएदारी में सामान्यतः 15 दिन का नोटिस ज़रूरी है।",
                    "ज़बरदस्ती बाहर कर दिया हो तो पुलिस (112) को कॉल करें और 6 महीने के भीतर कब्ज़ा वापस पाने का वाद करें।",
                    "किराएदार किराया न दे तो मकान मालिक नोटिस भेजकर राज्य के कानून में बेदखली का मामला दायर करे।",
                ),
            ),
        },
    ),
    Topic(
        "property", "Property Dispute",
        ((r"\bland\b|\bplot\b|\bproperty\b", 2), (r"\bencroach|\bpossession\b|\btrespass", 3), (r"\bneighbou?r\b|\bboundary\b", 1), (r"\bregistry\b|\bsale deed\b|\btitle\b", 2)),
        ("Specific Relief Act, 1963: Sections 5, 6 and 38", "Limitation Act, 1963: Article 65 (12 years)", "Bharatiya Nyaya Sanhita, 2023: Section 329 (criminal trespass)", "BNSS, 2023: Section 164"),
        {
            "en": Note(
                "Land taken or occupied by someone else",
                "If someone took your land without a court order you have two routes: a quick suit for possession within 6 months under Section 6, or a suit based on ownership, normally within 12 years. Do not try to take it back by force.",
                (
                    "Get certified copies of your sale deed, mutation entry and land record (khatauni / jamabandi).",
                    "Take dated photos and apply for an official demarcation of the land.",
                    "Give a written complaint to the police. If there is a danger of violence, the Executive Magistrate can act under Section 164 BNSS.",
                    "File a civil suit for possession and ask for an injunction to stop construction or sale in the meantime.",
                ),
            ),
            "hinglish": Note(
                "Zameen par kabza",
                "Agar kisi ne bina court order ke aapki zameen par kabza kiya hai to do raaste hain: Section 6 mein 6 mahine ke andar jaldi wala possession suit, ya ownership ke aadhar par suit, aam taur par 12 saal ke andar. Zabardasti wapas lene ki koshish na karein.",
                (
                    "Sale deed, mutation entry aur land record (khatauni / jamabandi) ki certified copy nikalwayein.",
                    "Date ke saath photo lein aur zameen ki sarkari demarcation ke liye apply karein.",
                    "Police ko likhit complaint dein. Jhagde ka khatra ho to Executive Magistrate Section 164 BNSS mein karwai kar sakta hai.",
                    "Possession ke liye civil suit file karein aur tab tak construction ya bikri rokne ke liye injunction maangein.",
                ),
            ),
            "hi": Note(
                "ज़मीन पर कब्ज़ा",
                "यदि किसी ने बिना न्यायालय के आदेश के आपकी ज़मीन पर कब्ज़ा किया है तो दो रास्ते हैं: धारा 6 में 6 महीने के भीतर शीघ्र कब्ज़ा वाद, या स्वामित्व के आधार पर वाद, सामान्यतः 12 वर्ष के भीतर। ज़बरदस्ती वापस लेने की कोशिश न करें।",
                (
                    "बिक्री विलेख, नामांतरण और भू-अभिलेख (खतौनी / जमाबंदी) की प्रमाणित प्रतियाँ निकलवाएँ।",
                    "तारीख सहित फ़ोटो लें और ज़मीन की सरकारी पैमाइश के लिए आवेदन करें।",
                    "पुलिस को लिखित शिकायत दें। झगड़े का खतरा हो तो कार्यपालक मजिस्ट्रेट बीएनएसएस की धारा 164 में कार्यवाही कर सकता है।",
                    "कब्ज़े के लिए सिविल वाद दायर करें और तब तक निर्माण या बिक्री रोकने के लिए निषेधाज्ञा माँगें।",
                ),
            ),
        },
    ),
    Topic(
        "builder", "Property Dispute",
        ((r"\bbuilder\b|बिल्डर", 4), (r"\brera\b", 4), (r"\bflat\b|\bapartment\b", 2)),
        ("Real Estate (Regulation and Development) Act, 2016: Sections 18 and 31", "Consumer Protection Act, 2019: Section 35"),
        {
            "en": Note(
                "Builder delay or refund",
                "If a builder does not hand over the flat by the date in the agreement, you can leave the project and take your money back with interest, or stay and claim interest for every month of delay. The complaint goes to your state's RERA authority.",
                (
                    "Find the agreement for sale, the promised possession date and all payment receipts.",
                    "Check the project's registration number and status on your state's RERA website.",
                    "Write to the builder saying whether you want a refund or possession with interest.",
                    "File a complaint online with the RERA authority. A consumer complaint is the other option.",
                ),
            ),
            "hinglish": Note(
                "Builder ki deri ya refund",
                "Builder agreement mein likhi date tak flat na de to aap project chhodkar byaaj ke saath paisa wapas le sakte hain, ya project mein rehkar har mahine ki deri ka byaaj maang sakte hain. Complaint aapke state ki RERA authority mein hoti hai.",
                (
                    "Agreement for sale, possession ki tay date aur saari payment receipts nikal lein.",
                    "State ki RERA website par project ka registration number aur status dekhein.",
                    "Builder ko likhit mein batayein ki refund chahiye ya byaaj ke saath possession.",
                    "RERA authority mein online complaint file karein. Doosra raasta consumer complaint hai.",
                ),
            ),
            "hi": Note(
                "बिल्डर की देरी या रिफंड",
                "बिल्डर अनुबंध में लिखी तारीख तक फ़्लैट न दे तो आप परियोजना छोड़कर ब्याज सहित पैसा वापस ले सकते हैं, या बने रहकर हर महीने की देरी का ब्याज माँग सकते हैं। शिकायत आपके राज्य के रेरा प्राधिकरण में होती है।",
                (
                    "बिक्री अनुबंध, कब्ज़े की तय तारीख और सभी भुगतान रसीदें निकाल लें।",
                    "राज्य की रेरा वेबसाइट पर परियोजना का पंजीकरण नंबर और स्थिति देखें।",
                    "बिल्डर को लिखित में बताएँ कि रिफंड चाहिए या ब्याज सहित कब्ज़ा।",
                    "रेरा प्राधिकरण में ऑनलाइन शिकायत दायर करें। दूसरा रास्ता उपभोक्ता शिकायत है।",
                ),
            ),
        },
    ),
    Topic(
        "inheritance", "Property Dispute",
        ((r"\binherit", 3), (r"\bpartition\b|\bshare\b", 2), (r"\bdaughters?\b|\bbeti\b|\bbehan\b|बेटी|\bfather'?s? (?:property|land|house)", 1), (r"\ba will\b|\bprobate\b|\bsuccession\b|\blegal heir", 3), (r"\bancestral\b", 3)),
        ("Hindu Succession Act, 1956: Sections 6, 8 and 15", "Indian Succession Act, 1925: Section 63"),
        {
            "en": Note(
                "Inheritance and family property",
                "Who inherits depends on whether there is a valid will and on the personal law that applies. Under Hindu law, daughters have the same right as sons in ancestral property. A will needs two witnesses but registration is optional.",
                (
                    "Get the death certificate, the property papers and any will.",
                    "Apply for a legal heir or succession certificate if there is no will.",
                    "Try a written family settlement first, and register it.",
                    "If the others do not agree, file a partition suit where the property is situated and ask that it not be sold in the meantime.",
                ),
            ),
            "hinglish": Note(
                "Virasat aur family property",
                "Hissa kisko milega, yeh is par depend karta hai ki valid will hai ya nahi aur kaunsa personal law lagta hai. Hindu law mein betiyon ka ancestral property mein beton ke barabar haq hai. Will ke liye do gawah zaroori hain, registration zaroori nahi.",
                (
                    "Death certificate, property ke papers aur will (agar ho) ikattha karein.",
                    "Will na ho to legal heir ya succession certificate ke liye apply karein.",
                    "Pehle likhit family settlement ki koshish karein aur use register karwayein.",
                    "Baaki log na maanein to jahan property hai wahan partition suit file karein aur tab tak bikri rokne ki maang karein.",
                ),
            ),
            "hi": Note(
                "विरासत और पारिवारिक संपत्ति",
                "हिस्सा किसे मिलेगा, यह इस पर निर्भर है कि वैध वसीयत है या नहीं और कौन-सा व्यक्तिगत कानून लागू है। हिंदू कानून में बेटियों का पैतृक संपत्ति में बेटों के बराबर अधिकार है। वसीयत के लिए दो गवाह ज़रूरी हैं, पंजीकरण ज़रूरी नहीं।",
                (
                    "मृत्यु प्रमाण पत्र, संपत्ति के कागज़ और वसीयत (यदि हो) इकट्ठा करें।",
                    "वसीयत न हो तो विधिक वारिस या उत्तराधिकार प्रमाण पत्र के लिए आवेदन करें।",
                    "पहले लिखित पारिवारिक समझौते की कोशिश करें और उसे पंजीकृत कराएँ।",
                    "बाकी लोग न मानें तो जहाँ संपत्ति है वहाँ बँटवारे का वाद दायर करें और तब तक बिक्री रोकने की माँग करें।",
                ),
            ),
        },
    ),
    Topic(
        "domestic_violence", "Family Law",
        ((r"\bdomestic violence\b", 4), (r"\bdowry\b", 3), (r"\bin-laws\b", 2), (r"\bhusband\b", 1), (r"\bassault\b|\bbeat|\bcruelty\b|\bharass", 2)),
        ("Protection of Women from Domestic Violence Act, 2005: Sections 12 and 18 to 23", "Bharatiya Nyaya Sanhita, 2023: Section 85 (earlier Section 498A IPC)", "Dowry Prohibition Act, 1961: Sections 3 and 4"),
        {
            "en": Note(
                "Domestic violence and dowry",
                "You have the right to be safe and to stay in the shared home. A Magistrate can order protection, residence, maintenance and compensation, and cruelty or a dowry demand is also a crime. If you are in danger now, call first and collect papers later.",
                (
                    "In danger: call 112, or the women's helpline 181.",
                    "Get a medical examination of any injury and keep the report, photos and messages.",
                    "Contact the Protection Officer of your district, or apply to the Magistrate under Section 12 for protection and residence orders.",
                    "You can file an FIR for cruelty or a dowry demand at any police station, including where you are staying now.",
                    "Women are entitled to a free lawyer: call 15100.",
                ),
            ),
            "hinglish": Note(
                "Gharelu hinsa aur dahej",
                "Aapko surakshit rehne aur sasural ke ghar mein rehne ka haq hai. Magistrate protection, rehne, kharche aur compensation ka order de sakta hai, aur cruelty ya dahej ki maang apradh bhi hai. Abhi khatra ho to pehle call karein, kaagaz baad mein.",
                (
                    "Khatra ho to 112 ya women's helpline 181 par call karein.",
                    "Chot ka medical karwayein aur report, photo, messages sambhal kar rakhein.",
                    "Apne district ke Protection Officer se milein, ya Section 12 mein Magistrate se protection aur residence order maangein.",
                    "Cruelty ya dahej ki maang ki FIR kisi bhi police station mein ho sakti hai, jahan aap abhi reh rahi hain wahan bhi.",
                    "Mahilaon ko muft vakil ka haq hai: 15100 par call karein.",
                ),
            ),
            "hi": Note(
                "घरेलू हिंसा और दहेज",
                "आपको सुरक्षित रहने और साझा घर में रहने का अधिकार है। मजिस्ट्रेट सुरक्षा, निवास, भरण-पोषण और मुआवज़े का आदेश दे सकता है, और क्रूरता या दहेज की माँग अपराध भी है। अभी खतरा हो तो पहले कॉल करें, कागज़ बाद में।",
                (
                    "खतरा हो तो 112 या महिला हेल्पलाइन 181 पर कॉल करें।",
                    "चोट की मेडिकल जाँच कराएँ और रिपोर्ट, फ़ोटो, संदेश सुरक्षित रखें।",
                    "अपने ज़िले के संरक्षण अधिकारी से मिलें, या धारा 12 में मजिस्ट्रेट से सुरक्षा और निवास आदेश माँगें।",
                    "क्रूरता या दहेज की माँग की एफआईआर किसी भी थाने में हो सकती है, जहाँ आप अभी रह रही हैं वहाँ भी।",
                    "महिलाओं को निःशुल्क वकील का अधिकार है: 15100 पर कॉल करें।",
                ),
            ),
        },
        helpline="Emergency: 112, women's helpline: 181",
    ),
    Topic(
        "divorce", "Family Law",
        ((r"\bdivorce\b", 4), (r"\bmaintenance\b|\balimony\b", 3), (r"\bcustody\b", 3), (r"\bmarriage\b|\bmutual consent\b|\bseparat", 1)),
        ("Hindu Marriage Act, 1955: Sections 13, 13B and 24", "Special Marriage Act, 1954: Sections 27 and 28", "BNSS, 2023: Section 144 (maintenance, earlier Section 125 CrPC)"),
        {
            "en": Note(
                "Divorce, maintenance and custody",
                "If both agree, divorce by mutual consent is the simplest way: you must have lived apart for one year, and there is normally a wait of 6 months between the two court dates. Without agreement, one spouse must prove a ground such as cruelty or desertion.",
                (
                    "Collect the marriage certificate, address proof and income proof of both sides.",
                    "Mutual consent: settle maintenance, custody and property in writing, then file a joint petition in the Family Court.",
                    "No agreement: file where you married, where you last lived together, or where the wife now lives.",
                    "Maintenance can be claimed separately under Section 144 BNSS, even while the divorce case is pending.",
                    "In custody cases the court looks at the welfare of the child first, not at who earns more.",
                ),
            ),
            "hinglish": Note(
                "Talaq, maintenance aur custody",
                "Dono raazi hon to mutual consent divorce sabse aasan hai: ek saal se alag rehna zaroori hai, aur court ki do tarikhon ke beech aam taur par 6 mahine ka wait hota hai. Sahmati na ho to cruelty ya desertion jaisa ground sabit karna padta hai.",
                (
                    "Marriage certificate, address proof aur dono ka income proof ikattha karein.",
                    "Mutual consent: maintenance, custody aur property likhit mein tay karein, phir Family Court mein joint petition file karein.",
                    "Sahmati na ho to wahan file karein jahan shaadi hui, jahan aakhri baar saath rahe, ya jahan patni ab rehti hai.",
                    "Maintenance Section 144 BNSS mein alag se maanga ja sakta hai, divorce case chalte hue bhi.",
                    "Custody mein court sabse pehle bachche ki bhalai dekhta hai, yeh nahi ki kaun zyada kamata hai.",
                ),
            ),
            "hi": Note(
                "तलाक, भरण-पोषण और अभिरक्षा",
                "दोनों सहमत हों तो आपसी सहमति से तलाक सबसे आसान है: एक वर्ष से अलग रहना ज़रूरी है, और न्यायालय की दो तारीखों के बीच सामान्यतः 6 महीने का समय होता है। सहमति न हो तो क्रूरता या परित्याग जैसा आधार साबित करना पड़ता है।",
                (
                    "विवाह प्रमाण पत्र, पते का प्रमाण और दोनों पक्षों का आय प्रमाण इकट्ठा करें।",
                    "आपसी सहमति: भरण-पोषण, अभिरक्षा और संपत्ति लिखित में तय करें, फिर परिवार न्यायालय में संयुक्त याचिका दायर करें।",
                    "सहमति न हो तो वहाँ दायर करें जहाँ विवाह हुआ, जहाँ आखिरी बार साथ रहे, या जहाँ पत्नी अब रहती है।",
                    "भरण-पोषण बीएनएसएस की धारा 144 में अलग से माँगा जा सकता है, तलाक का मामला चलते हुए भी।",
                    "अभिरक्षा में न्यायालय सबसे पहले बच्चे का हित देखता है, यह नहीं कि कौन ज़्यादा कमाता है।",
                ),
            ),
        },
    ),
    Topic(
        "labour", "Labour / Employment",
        ((r"\bsalary\b|\bwages?\b", 3), (r"\btermination\b|\bterminat|\bfired\b|\bdismiss|\bretrench", 3), (r"\bemployment\b|\bemployer\b|\bcompany\b|\bjob\b", 1), (r"\bpf\b|\bgratuity\b|\bprovident\b", 3)),
        ("Code on Wages, 2019: Section 17", "Industrial Relations Code, 2020: Sections 53 and 70"),
        {
            "en": Note(
                "Unpaid salary or losing a job",
                "When a job ends, the wages due must be paid within two working days. A worker with at least one year of service can be retrenched only with one month's notice or pay in lieu, plus compensation of 15 days' average pay for each completed year. Managers may fall outside these rules and rely on their contract.",
                (
                    "Collect the appointment letter, salary slips, bank entries and the termination message.",
                    "Write to HR asking for the exact dues and give a date.",
                    "Complain to the Labour Department of your state. A dismissal dispute goes to the conciliation officer.",
                    "If conciliation does not end it in 45 days you can go straight to the Industrial Tribunal, within 2 years of the dismissal.",
                    "If you are not a 'worker' in law, send a legal notice based on your employment contract.",
                ),
            ),
            "hinglish": Note(
                "Salary nahi mili ya naukri gayi",
                "Naukri khatam hone par baaki wages do working days ke andar milni chahiye. Kam se kam ek saal kaam kar chuke worker ko nikalne ke liye ek mahine ka notice ya uski salary, aur har poore saal ke liye 15 din ki average pay compensation zaroori hai. Manager in rules se bahar ho sakte hain, unka haq contract se aata hai.",
                (
                    "Appointment letter, salary slip, bank entry aur termination ka message ikattha karein.",
                    "HR ko likhit mein baaki paise ka hisaab bhejein aur ek date dein.",
                    "Apne state ke Labour Department mein complaint karein. Naukri se nikalne ka dispute conciliation officer ke paas jaata hai.",
                    "45 din mein conciliation se hal na nikle to seedha Industrial Tribunal ja sakte hain, naukri jaane ke 2 saal ke andar.",
                    "Agar kanoon mein aap 'worker' nahi hain to employment contract ke aadhar par legal notice bhejein.",
                ),
            ),
            "hi": Note(
                "वेतन न मिलना या नौकरी जाना",
                "नौकरी खत्म होने पर बकाया वेतन दो कार्य दिवसों के भीतर मिलना चाहिए। कम से कम एक वर्ष काम कर चुके कर्मकार की छँटनी के लिए एक महीने का नोटिस या उसका वेतन, और हर पूरे वर्ष के लिए 15 दिन का औसत वेतन मुआवज़ा ज़रूरी है। प्रबंधक इन नियमों से बाहर हो सकते हैं, उनका अधिकार अनुबंध से आता है।",
                (
                    "नियुक्ति पत्र, वेतन पर्ची, बैंक प्रविष्टि और नौकरी से निकालने का संदेश इकट्ठा करें।",
                    "एचआर को लिखित में बकाया का हिसाब भेजें और एक तारीख दें।",
                    "अपने राज्य के श्रम विभाग में शिकायत करें। नौकरी से निकालने का विवाद सुलह अधिकारी के पास जाता है।",
                    "45 दिन में सुलह न हो तो सीधे औद्योगिक अधिकरण जा सकते हैं, नौकरी जाने के 2 वर्ष के भीतर।",
                    "यदि कानून में आप 'कर्मकार' नहीं हैं तो रोज़गार अनुबंध के आधार पर कानूनी नोटिस भेजें।",
                ),
            ),
        },
    ),
    Topic(
        "arrest_bail", "Criminal",
        ((r"\barrest", 4), (r"\bbail\b", 4), (r"\bdetention\b|\bdetain|\bcustody of police\b|\bjail\b", 2), (r"\bfalse case\b|\bfalse fir\b", 2)),
        ("Constitution of India: Articles 21 and 22", "BNSS, 2023: Sections 47, 58, 480, 482 and 483"),
        {
            "en": Note(
                "Arrest and bail",
                "The police must tell an arrested person the grounds of arrest and produce them before a Magistrate within 24 hours. The person may meet a lawyer and inform a relative. Before an arrest, the Sessions Court or High Court can grant anticipatory bail.",
                (
                    "Ask for the FIR number, the sections and the name of the police station.",
                    "Get a lawyer before the first production in court. Free legal aid: 15100.",
                    "Bailable offence: bail is a right, and the police station itself can grant it.",
                    "Non-bailable offence: apply under Section 480 BNSS to the Magistrate, or Section 483 to the Sessions Court or High Court.",
                    "Fear of arrest: apply for anticipatory bail under Section 482 BNSS.",
                ),
            ),
            "hinglish": Note(
                "Giraftari aur zamanat",
                "Police ko giraftari ka kaaran batana hota hai aur 24 ghante ke andar Magistrate ke saamne pesh karna hota hai. Giraftar vyakti vakil se mil sakta hai aur parivaar ko khabar de sakta hai. Giraftari se pehle Sessions Court ya High Court se anticipatory bail mil sakti hai.",
                (
                    "FIR number, sections aur police station ka naam poochein.",
                    "Court mein pehli peshi se pehle vakil karein. Free legal aid: 15100.",
                    "Bailable offence mein zamanat aapka haq hai, police station se bhi mil sakti hai.",
                    "Non-bailable offence mein Section 480 BNSS mein Magistrate ko, ya Section 483 mein Sessions Court ya High Court ko application dein.",
                    "Giraftari ka darr ho to Section 482 BNSS mein anticipatory bail maangein.",
                ),
            ),
            "hi": Note(
                "गिरफ़्तारी और ज़मानत",
                "पुलिस को गिरफ़्तारी का कारण बताना होता है और 24 घंटे के भीतर मजिस्ट्रेट के सामने पेश करना होता है। गिरफ़्तार व्यक्ति वकील से मिल सकता है और परिवार को सूचना दे सकता है। गिरफ़्तारी से पहले सत्र न्यायालय या उच्च न्यायालय से अग्रिम ज़मानत मिल सकती है।",
                (
                    "एफआईआर नंबर, धाराएँ और थाने का नाम पूछें।",
                    "न्यायालय में पहली पेशी से पहले वकील करें। निःशुल्क कानूनी सहायता: 15100।",
                    "ज़मानती अपराध में ज़मानत आपका अधिकार है, थाने से भी मिल सकती है।",
                    "गैर-ज़मानती अपराध में बीएनएसएस की धारा 480 में मजिस्ट्रेट को, या धारा 483 में सत्र न्यायालय या उच्च न्यायालय को आवेदन दें।",
                    "गिरफ़्तारी का डर हो तो बीएनएसएस की धारा 482 में अग्रिम ज़मानत माँगें।",
                ),
            ),
        },
        helpline=HELPLINE_LEGAL_AID,
    ),
    Topic(
        "police_fir", "Criminal",
        ((r"\bfir\b", 3), (r"\bpolice\b", 2), (r"\btheft\b|\bstolen\b|\bstole\b|\brobb", 3), (r"\bthreat|\bintimidat", 2), (r"\bassault\b|\bmurder\b", 2)),
        ("BNSS, 2023: Sections 173 and 175(3) (earlier Sections 154 and 156(3) CrPC)",),
        {
            "en": Note(
                "Getting an FIR registered",
                "For a serious (cognizable) offence the police must register an FIR, at any police station, whichever area the offence took place in. You can also send the information electronically and sign it within 3 days. You get a free copy.",
                (
                    "Write down what happened, when, where, who was involved and who saw it.",
                    "Give it at the nearest police station and ask for the free copy of the FIR.",
                    "If they refuse, send the complaint by post to the Superintendent of Police.",
                    "If nothing happens, apply to the Magistrate under Section 175(3) BNSS to order an investigation.",
                    "Keep a copy and proof of delivery of everything you send.",
                ),
            ),
            "hinglish": Note(
                "FIR darj karwana",
                "Gambhir (cognizable) apradh mein police ko FIR darj karni hoti hai, kisi bhi police station mein, chahe ghatna kisi bhi ilaake ki ho. Jaankari online bhi bhej sakte hain, bas 3 din ke andar sign karna hota hai. FIR ki copy muft milti hai.",
                (
                    "Likh lein ki kya hua, kab, kahan, kaun shamil tha aur kisne dekha.",
                    "Nazdeeki police station mein dein aur FIR ki muft copy maangein.",
                    "Mana karein to complaint post se Superintendent of Police ko bhejein.",
                    "Phir bhi kuch na ho to Section 175(3) BNSS mein Magistrate se jaanch ka order maangein.",
                    "Jo bhi bhejein uski copy aur delivery ka saboot rakhein.",
                ),
            ),
            "hi": Note(
                "एफआईआर दर्ज कराना",
                "गंभीर (संज्ञेय) अपराध में पुलिस को एफआईआर दर्ज करनी होती है, किसी भी थाने में, चाहे घटना किसी भी इलाके की हो। सूचना ऑनलाइन भी भेज सकते हैं, बस 3 दिन के भीतर हस्ताक्षर करने होते हैं। एफआईआर की प्रति निःशुल्क मिलती है।",
                (
                    "लिख लें कि क्या हुआ, कब, कहाँ, कौन शामिल था और किसने देखा।",
                    "नज़दीकी थाने में दें और एफआईआर की निःशुल्क प्रति माँगें।",
                    "मना करें तो शिकायत डाक से पुलिस अधीक्षक को भेजें।",
                    "फिर भी कुछ न हो तो बीएनएसएस की धारा 175(3) में मजिस्ट्रेट से जाँच का आदेश माँगें।",
                    "जो भी भेजें उसकी प्रति और डिलीवरी का सबूत रखें।",
                ),
            ),
        },
        helpline="Emergency: 112",
    ),
    Topic(
        "motor_accident", "Civil",
        ((r"\baccident\b", 4), (r"\bvehicle\b|\bcar\b|\btruck\b|\bbike\b|\bhit and run\b", 2), (r"\binsurance\b", 1)),
        ("Motor Vehicles Act, 1988: Sections 161, 164 and 166",),
        {
            "en": Note(
                "Road accident compensation",
                "An injured person or the family of someone who died can claim compensation from the Motor Accident Claims Tribunal, normally paid by the vehicle's insurer. The Act sets a 6-month limit. The Supreme Court stayed it in November 2025, but file as early as you can.",
                (
                    "Get treatment first and keep every medical bill and report.",
                    "Report the accident to the police and get the FIR and the vehicle's number and insurance details.",
                    "File the claim in the tribunal where the accident happened, where you live, or where the owner lives.",
                    "In a hit-and-run there is a fixed compensation from the government scheme under Section 161.",
                ),
            ),
            "hinglish": Note(
                "Road accident ka muaavza",
                "Ghayal vyakti ya mritak ka parivaar Motor Accident Claims Tribunal se muaavza maang sakta hai, jo aam taur par gaadi ki insurance company deti hai. Kanoon mein 6 mahine ki limit hai. Supreme Court ne November 2025 mein us par rok lagayi thi, phir bhi jitni jaldi ho sake file karein.",
                (
                    "Pehle ilaaj karwayein aur har medical bill aur report rakhein.",
                    "Police ko batayein aur FIR, gaadi ka number aur insurance details lein.",
                    "Claim us tribunal mein file karein jahan accident hua, jahan aap rehte hain, ya jahan gaadi ka maalik rehta hai.",
                    "Hit-and-run mein Section 161 ki sarkari scheme se tay muaavza milta hai.",
                ),
            ),
            "hi": Note(
                "सड़क दुर्घटना का मुआवज़ा",
                "घायल व्यक्ति या मृतक का परिवार मोटर दुर्घटना दावा अधिकरण से मुआवज़ा माँग सकता है, जो सामान्यतः वाहन की बीमा कंपनी देती है। कानून में 6 महीने की सीमा है। सर्वोच्च न्यायालय ने नवंबर 2025 में उस पर रोक लगाई थी, फिर भी जितनी जल्दी हो सके दावा करें।",
                (
                    "पहले इलाज कराएँ और हर मेडिकल बिल और रिपोर्ट रखें।",
                    "पुलिस को बताएँ और एफआईआर, वाहन का नंबर और बीमा विवरण लें।",
                    "दावा उस अधिकरण में दायर करें जहाँ दुर्घटना हुई, जहाँ आप रहते हैं, या जहाँ वाहन का मालिक रहता है।",
                    "हिट-एंड-रन में धारा 161 की सरकारी योजना से तय मुआवज़ा मिलता है।",
                ),
            ),
        },
    ),
)

GENERAL: Dict[AnswerLanguage, Note] = {
    "en": Note(
        "General guidance",
        "I could not match this to one of the topics I have checked notes on, so here is what helps in almost every legal problem. Add who is involved, what happened and when, and ask again for a more specific answer.",
        (
            "Write a dated list of what happened, while you still remember it.",
            "Keep originals of all papers and messages, and give copies only.",
            "Do not sign anything or admit anything in writing before a lawyer has read it.",
            "Ask about the time limit first: many remedies are lost by waiting.",
            "For a free lawyer or advice, call the legal services authority on 15100.",
        ),
    ),
    "hinglish": Note(
        "General guidance",
        "Aapka sawaal un topics se match nahi hua jinke checked notes mere paas hain, isliye yahan woh baatein hain jo lagbhag har legal problem mein kaam aati hain. Kaun shamil hai, kya hua aur kab hua, yeh jodkar dobara poochein to behtar jawab milega.",
        (
            "Kya kab hua, date ke saath abhi likh lein.",
            "Sabhi kaagaz aur messages ke original apne paas rakhein, sirf copy dein.",
            "Vakil ke padhne se pehle kuch sign na karein aur likhit mein kuch na maanein.",
            "Sabse pehle time limit poochein: der karne se kai remedies khatam ho jaati hain.",
            "Free vakil ya salah ke liye 15100 par call karein.",
        ),
    ),
    "hi": Note(
        "सामान्य मार्गदर्शन",
        "आपका प्रश्न उन विषयों से मेल नहीं खाया जिनके जाँचे हुए नोट्स मेरे पास हैं, इसलिए यहाँ वे बातें हैं जो लगभग हर कानूनी समस्या में काम आती हैं। कौन शामिल है, क्या हुआ और कब हुआ, यह जोड़कर दोबारा पूछें तो बेहतर उत्तर मिलेगा।",
        (
            "क्या कब हुआ, तारीख के साथ अभी लिख लें।",
            "सभी कागज़ों और संदेशों के मूल अपने पास रखें, केवल प्रतियाँ दें।",
            "वकील के पढ़ने से पहले कुछ हस्ताक्षर न करें और लिखित में कुछ न मानें।",
            "सबसे पहले समय-सीमा पूछें: देर करने से कई उपाय खत्म हो जाते हैं।",
            "निःशुल्क वकील या सलाह के लिए 15100 पर कॉल करें।",
        ),
    ),
}

_COMPILED: List[Tuple[Topic, List[Tuple[re.Pattern, int]]]] = [
    (topic, [(re.compile(pattern, re.IGNORECASE), weight) for pattern, weight in topic.signals]) for topic in TOPICS
]
# One weak word ("company", "marriage") is not enough to give someone a specific legal answer.
_MIN_SCORE = 2


def find_topic(question: str) -> Optional[Topic]:
    """The topic whose words occur most in the question (any language), or None."""
    text = with_gloss(question)
    best, best_score = None, _MIN_SCORE - 1
    for topic, signals in _COMPILED:
        score = sum(weight for pattern, weight in signals if pattern.search(text))
        if score > best_score:
            best, best_score = topic, score
    return best


def reference_text(topic: Topic) -> str:
    """The English note as plain text: what an AI answer has to be based on, and the RAG seed."""
    note = topic.notes["en"]
    steps = "\n".join(f"- {step}" for step in note.steps)
    return f"{note.title}\n{note.summary}\n{steps}\nLaw: {'; '.join(topic.laws)}"
