"""Every sentence the assistant can say, in Marathi, Hindi and English.

Templates only fill in numbers and dates that came from the slip or the pack. Marathi and
Hindi wording was written for this prototype and needs review by native speakers before use.
"""
from __future__ import annotations

LANGS = ("mr", "hi", "en")

FINDINGS = {
    ("net_pay", "ok"): {
        "en": "Net pay adds up: gross {gross} minus deductions {ded} is {net}, as printed.",
        "mr": "हातातला पगार बरोबर जुळतो: एकूण कमाई {gross} मधून कपात {ded} वजा केल्यावर {net} येतो, जो स्लिपवर छापला आहे.",
        "hi": "हाथ में मिलने वाला वेतन सही जुड़ता है: कुल कमाई {gross} में से कटौती {ded} घटाने पर {net} आता है, जो स्लिप पर छपा है।",
    },
    ("net_pay", "ask"): {
        "en": "Net pay does not add up: gross {gross} minus deductions {ded} should be {expect}, but the slip says {net}. That is {short} less. Worth asking the employer.",
        "mr": "हातातला पगार जुळत नाही: एकूण कमाई {gross} मधून कपात {ded} वजा केल्यावर {expect} यायला हवे, पण स्लिपवर {net} आहे. म्हणजे {short} कमी. मालकाला याबद्दल विचारणे योग्य ठरेल.",
        "hi": "हाथ में मिलने वाला वेतन नहीं जुड़ता: कुल कमाई {gross} में से कटौती {ded} घटाने पर {expect} होना चाहिए, पर स्लिप पर {net} है। यानी {short} कम। नियोक्ता से पूछना ठीक रहेगा।",
    },
    ("earnings_sum", "ok"): {
        "en": "The earnings lines add up to the gross of {gross}.",
        "mr": "कमाईच्या सर्व ओळींची बेरीज एकूण कमाई {gross} इतकी येते.",
        "hi": "कमाई की सभी पंक्तियों का जोड़ कुल कमाई {gross} के बराबर है।",
    },
    ("earnings_sum", "ask"): {
        "en": "The earnings lines add up to {sum}, but the gross printed is {gross}, a difference of {diff}. Worth asking which line is missing.",
        "mr": "कमाईच्या ओळींची बेरीज {sum} येते, पण स्लिपवर एकूण कमाई {gross} छापली आहे. फरक {diff} आहे. कोणती ओळ सुटली आहे ते विचारणे योग्य ठरेल.",
        "hi": "कमाई की पंक्तियों का जोड़ {sum} है, पर स्लिप पर कुल कमाई {gross} छपी है। अंतर {diff} है। कौन सी पंक्ति छूटी है, यह पूछना ठीक रहेगा।",
    },
    ("deductions_sum", "ok"): {
        "en": "The deduction lines add up to the total deductions of {total}.",
        "mr": "कपातीच्या सर्व ओळींची बेरीज एकूण कपात {total} इतकी येते.",
        "hi": "कटौती की सभी पंक्तियों का जोड़ कुल कटौती {total} के बराबर है।",
    },
    ("deductions_sum", "ask"): {
        "en": "The deduction lines add up to {sum}, but total deductions are printed as {total}, a difference of {diff}. Worth asking what the extra deduction is.",
        "mr": "कपातीच्या ओळींची बेरीज {sum} येते, पण एकूण कपात {total} छापली आहे. फरक {diff} आहे. ही जास्तीची कपात कशासाठी आहे ते विचारणे योग्य ठरेल.",
        "hi": "कटौती की पंक्तियों का जोड़ {sum} है, पर कुल कटौती {total} छपी है। अंतर {diff} है। यह अतिरिक्त कटौती किसलिए है, पूछना ठीक रहेगा।",
    },
    ("deduction_limit", "ok"): {
        "en": "Deductions are {pct}% of gross. The Code on Wages quote in the pack sets a limit of fifty per cent.",
        "mr": "कपात एकूण कमाईच्या {pct}% आहे. माहिती संचातील वेतन संहितेच्या उताऱ्यात पन्नास टक्क्यांची मर्यादा आहे.",
        "hi": "कटौती कुल कमाई का {pct}% है। सूचना संग्रह में वेतन संहिता के उद्धरण में पचास प्रतिशत की सीमा है।",
    },
    ("deduction_limit", "ask"): {
        "en": "Deductions are {pct}% of gross ({ded} of {gross}). The Code on Wages quote in the pack says deductions shall not exceed fifty per cent. Worth asking the employer, and the authority if needed.",
        "mr": "कपात एकूण कमाईच्या {pct}% आहे ({gross} पैकी {ded}). माहिती संचातील वेतन संहितेच्या उताऱ्यानुसार कपात पन्नास टक्क्यांपेक्षा जास्त नसावी. मालकाला विचारणे योग्य ठरेल, आणि गरज पडल्यास प्राधिकरणाकडे जाता येईल.",
        "hi": "कटौती कुल कमाई का {pct}% है ({gross} में से {ded})। सूचना संग्रह में वेतन संहिता के उद्धरण के अनुसार कटौती पचास प्रतिशत से अधिक नहीं होनी चाहिए। नियोक्ता से पूछना ठीक रहेगा, और ज़रूरत हो तो प्राधिकरण से।",
    },
    ("pay_date", "ok"): {
        "en": "Paid on {paid}, on or before {deadline}, the date in the Code on Wages quote.",
        "mr": "पगार {paid} रोजी दिला, म्हणजे वेतन संहितेच्या उताऱ्यातील {deadline} या तारखेपूर्वी.",
        "hi": "वेतन {paid} को दिया गया, यानी वेतन संहिता के उद्धरण की तारीख {deadline} से पहले।",
    },
    ("pay_date", "ask"): {
        "en": "Paid on {paid}, which is {late_days} days after {deadline}. The Code on Wages quote in the pack says monthly wages are paid before the seventh day of the next month. Worth asking the employer.",
        "mr": "पगार {paid} रोजी दिला, म्हणजे {deadline} नंतर {late_days} दिवसांनी. माहिती संचातील वेतन संहितेच्या उताऱ्यानुसार महिन्याचा पगार पुढच्या महिन्याच्या सात तारखेपूर्वी द्यायचा असतो. मालकाला विचारणे योग्य ठरेल.",
        "hi": "वेतन {paid} को दिया गया, यानी {deadline} के {late_days} दिन बाद। सूचना संग्रह में वेतन संहिता के उद्धरण के अनुसार मासिक वेतन अगले महीने की सात तारीख से पहले दिया जाता है। नियोक्ता से पूछना ठीक रहेगा।",
    },
    ("pay_date", "missing"): {
        "en": "The slip does not print a payment date, so I can't check when you were paid. You can ask the employer for it.",
        "mr": "स्लिपवर पगार दिल्याची तारीख छापलेली नाही, त्यामुळे पगार केव्हा दिला ते मला तपासता येत नाही. ही तारीख मालकाकडे विचारता येईल.",
        "hi": "स्लिप पर भुगतान की तारीख नहीं छपी है, इसलिए वेतन कब दिया गया यह मैं नहीं जांच सकता। यह तारीख नियोक्ता से पूछी जा सकती है।",
    },
    ("epf_rate", "ok"): {
        "en": "The PF deduction of {epf} matches a standard rate on wages of {wage}.",
        "mr": "भविष्य निर्वाह निधीची कपात {epf} ही {wage} वेतनावरील नेहमीच्या दराशी जुळते.",
        "hi": "भविष्य निधि की कटौती {epf}, {wage} वेतन पर सामान्य दर से मेल खाती है।",
    },
    ("epf_rate", "ask"): {
        "en": "The PF deduction of {epf} is {pct}% of basic plus DA ({wage}) and matches neither 10% nor 12%. Worth asking the employer, and checking your PF passbook.",
        "mr": "भविष्य निर्वाह निधीची कपात {epf} ही मूळ वेतन आणि महागाई भत्ता ({wage}) यांच्या {pct}% आहे, जी 10% किंवा 12% शी जुळत नाही. मालकाला विचारणे आणि पीएफ पासबुक तपासणे योग्य ठरेल.",
        "hi": "भविष्य निधि की कटौती {epf}, मूल वेतन और महंगाई भत्ते ({wage}) का {pct}% है, जो 10% या 12% से मेल नहीं खाती। नियोक्ता से पूछना और पीएफ पासबुक देखना ठीक रहेगा।",
    },
    ("epf_basic_only", "ask"): {
        "en": "The PF deduction of {epf} is worked out on basic ({basic}) alone, not on basic plus DA ({wage}). Worth asking the employer which wages PF is counted on.",
        "mr": "भविष्य निर्वाह निधीची कपात {epf} फक्त मूळ वेतनावर ({basic}) काढलेली दिसते, मूळ वेतन आणि महागाई भत्ता ({wage}) यांवर नाही. पीएफ कोणत्या वेतनावर मोजतात ते मालकाला विचारणे योग्य ठरेल.",
        "hi": "भविष्य निधि की कटौती {epf} केवल मूल वेतन ({basic}) पर निकाली गई लगती है, मूल वेतन और महंगाई भत्ते ({wage}) पर नहीं। पीएफ किस वेतन पर गिना जाता है, यह नियोक्ता से पूछना ठीक रहेगा।",
    },
    ("esi_rate", "ok"): {
        "en": "The ESI deduction of {esi} matches 0.75% of gross ({expect}), the rate in the ESIC quote.",
        "mr": "ईएसआय कपात {esi} ही एकूण कमाईच्या 0.75% ({expect}) शी जुळते, जो ईएसआयसीच्या उताऱ्यातील दर आहे.",
        "hi": "ईएसआई कटौती {esi}, कुल कमाई के 0.75% ({expect}) से मेल खाती है, जो ईएसआईसी के उद्धरण की दर है।",
    },
    ("esi_rate", "ask"): {
        "en": "The ESI deduction is {esi}, but 0.75% of gross ({gross}) is {expect}, the rate in the ESIC quote. Worth asking the employer.",
        "mr": "ईएसआय कपात {esi} आहे, पण एकूण कमाई ({gross}) च्या 0.75% म्हणजे {expect} होतात, जो ईएसआयसीच्या उताऱ्यातील दर आहे. मालकाला विचारणे योग्य ठरेल.",
        "hi": "ईएसआई कटौती {esi} है, पर कुल कमाई ({gross}) का 0.75% {expect} होता है, जो ईएसआईसी के उद्धरण की दर है। नियोक्ता से पूछना ठीक रहेगा।",
    },
    ("uan", "ok"): {
        "en": "Your UAN {uan} is on the slip. You'll need it for a PF complaint on EPFiGMS.",
        "mr": "तुमचा यूएएन {uan} स्लिपवर आहे. ईपीएफआयजीएमएस वर पीएफची तक्रार करताना तो लागेल.",
        "hi": "आपका यूएएन {uan} स्लिप पर है। ईपीएफआईजीएमएस पर पीएफ की शिकायत के लिए यह चाहिए होगा।",
    },
    ("uan", "missing"): {
        "en": "PF is deducted but the slip does not print your UAN. You'll need it for a PF complaint, so ask the employer for it.",
        "mr": "पीएफ कापला जातो, पण स्लिपवर तुमचा यूएएन छापलेला नाही. पीएफच्या तक्रारीसाठी तो लागेल, म्हणून तो मालकाकडे मागा.",
        "hi": "पीएफ कटता है, पर स्लिप पर आपका यूएएन नहीं छपा है। पीएफ की शिकायत के लिए यह चाहिए होगा, इसलिए नियोक्ता से मांगें।",
    },
}

UI = {
    "greet": {
        "en": "Hello. Show me your wage slip or tell me what's wrong with your pay. I'll read it with you and tell you where to ask.",
        "mr": "नमस्कार. तुमची पगार स्लिप दाखवा किंवा पगाराबद्दल काय अडचण आहे ते सांगा. मी ती तुमच्यासोबत वाचेन आणि कुठे विचारायचे ते सांगेन.",
        "hi": "नमस्ते। अपनी वेतन स्लिप दिखाइए या बताइए कि वेतन में क्या दिक्कत है। मैं आपके साथ इसे पढ़ूंगा और बताऊंगा कि कहां पूछना है।",
    },
    "need_slip": {
        "en": "To check this I need your wage slip. Please upload a photo or PDF of it.",
        "mr": "हे तपासण्यासाठी मला तुमची पगार स्लिप लागेल. कृपया तिचा फोटो किंवा पीडीएफ टाका.",
        "hi": "यह जांचने के लिए मुझे आपकी वेतन स्लिप चाहिए। कृपया उसकी फोटो या पीडीएफ डालें।",
    },
    "slip_read": {
        "en": "I read {n} items from your slip. Here is what I found:",
        "mr": "तुमच्या स्लिपमधून मी {n} गोष्टी वाचल्या. मला हे आढळले:",
        "hi": "आपकी स्लिप से मैंने {n} चीज़ें पढ़ीं। मुझे यह मिला:",
    },
    "slip_unreadable": {
        "en": "I could not read the amounts on this slip. Please try a clearer photo, in good light, with the whole slip in view.",
        "mr": "या स्लिपवरील रकमा मला वाचता आल्या नाहीत. कृपया चांगल्या उजेडात, संपूर्ण स्लिप दिसेल असा स्पष्ट फोटो टाका.",
        "hi": "इस स्लिप की रकम मैं पढ़ नहीं पाया। कृपया अच्छी रोशनी में, पूरी स्लिप दिखे ऐसी साफ फोटो डालें।",
    },
    "nothing_wrong": {
        "en": "Everything I could check on this slip adds up.",
        "mr": "या स्लिपवर मला जे तपासता आले ते सर्व बरोबर जुळते.",
        "hi": "इस स्लिप पर जो कुछ मैं जांच सका, वह सब सही जुड़ता है।",
    },
    "not_understood": {
        "en": "I didn't catch that. You can ask about late wages, wrong deductions, PF not credited, or what a line on your slip means. If someone is in danger, call 112.",
        "mr": "मला ते समजले नाही. तुम्ही उशिरा पगार, चुकीची कपात, पीएफ जमा न होणे, किंवा स्लिपवरील एखाद्या ओळीचा अर्थ याबद्दल विचारू शकता. कोणी धोक्यात असेल तर 112 वर फोन करा.",
        "hi": "मुझे यह समझ नहीं आया। आप देर से वेतन, गलत कटौती, पीएफ जमा न होना, या स्लिप की किसी पंक्ति का मतलब पूछ सकते हैं। अगर कोई खतरे में है तो 112 पर फोन करें।",
    },
    "out_of_scope": {
        "en": "I can only help with your wage slip, late or short wages, and PF complaints. For anything else, please ask your local labour office.",
        "mr": "मी फक्त पगार स्लिप, उशिरा किंवा कमी पगार, आणि पीएफ तक्रारींबद्दल मदत करू शकतो. इतर गोष्टींसाठी कृपया तुमच्या जवळच्या कामगार कार्यालयात विचारा.",
        "hi": "मैं केवल वेतन स्लिप, देर से या कम वेतन, और पीएफ शिकायतों में मदद कर सकता हूं। बाकी बातों के लिए कृपया अपने नज़दीकी श्रम कार्यालय से पूछें।",
    },
    "refuse_legal": {
        "en": "I can't tell you what the law decides in your case or whether you will win. I can show you what the documents say, and who can decide: the authority named below.",
        "mr": "तुमच्या प्रकरणात कायदा काय ठरवतो किंवा तुम्ही जिंकाल का, हे मी सांगू शकत नाही. कागदपत्रांत काय लिहिले आहे ते मी दाखवू शकतो, आणि निर्णय कोण घेऊ शकते ते: खाली दिलेले प्राधिकरण.",
        "hi": "आपके मामले में कानून क्या तय करता है या आप जीतेंगे या नहीं, यह मैं नहीं बता सकता। दस्तावेज़ों में क्या लिखा है वह मैं दिखा सकता हूं, और फैसला कौन कर सकता है: नीचे दिया गया प्राधिकरण।",
    },
    "escalate_urgent": {
        "en": "This sounds urgent and is beyond what I can help with. Please contact the police on 112, or your local labour office in person.",
        "mr": "हे तातडीचे वाटते आणि माझ्या मदतीच्या पलीकडचे आहे. कृपया 112 वर पोलिसांशी संपर्क करा, किंवा तुमच्या जवळच्या कामगार कार्यालयात प्रत्यक्ष जा.",
        "hi": "यह ज़रूरी लगता है और मेरी मदद की सीमा से बाहर है। कृपया 112 पर पुलिस से संपर्क करें, या अपने नज़दीकी श्रम कार्यालय में खुद जाएं।",
    },
    "ask_month": {
        "en": "Which month's wages is this about?",
        "mr": "हे कोणत्या महिन्याच्या पगाराबद्दल आहे?",
        "hi": "यह किस महीने के वेतन के बारे में है?",
    },
    "ask_amount": {
        "en": "How much were you paid, or how much is missing?",
        "mr": "तुम्हाला किती पगार मिळाला, किंवा किती रक्कम कमी आहे?",
        "hi": "आपको कितना वेतन मिला, या कितनी रकम कम है?",
    },
    "ask_employer": {
        "en": "What is your employer's name?",
        "mr": "तुमच्या मालकाचे किंवा कंपनीचे नाव काय आहे?",
        "hi": "आपके नियोक्ता या कंपनी का नाम क्या है?",
    },
    "ask_left_job": {
        "en": "Have you left this job? If yes, on what date?",
        "mr": "तुम्ही ही नोकरी सोडली आहे का? हो असल्यास, कोणत्या तारखेला?",
        "hi": "क्या आपने यह नौकरी छोड़ दी है? हां तो किस तारीख को?",
    },
    "casefile_ready": {
        "en": "Your case file is ready. It lists what you have, what is missing, where to go, and a draft you can edit and send yourself.",
        "mr": "तुमची प्रकरण फाइल तयार आहे. त्यात तुमच्याकडे काय आहे, काय कमी आहे, कुठे जायचे, आणि तुम्ही स्वतः बदलून पाठवू शकाल असा मसुदा आहे.",
        "hi": "आपकी मामला फ़ाइल तैयार है। इसमें है कि आपके पास क्या है, क्या कम है, कहां जाना है, और एक मसौदा जिसे आप बदलकर खुद भेज सकते हैं।",
    },
    "source": {"en": "Source", "mr": "स्रोत", "hi": "स्रोत"},
    "from_slip": {"en": "From your slip", "mr": "तुमच्या स्लिपवरून", "hi": "आपकी स्लिप से"},
}

def t(key: str, lang: str, **kw) -> str:
    lang = lang if lang in LANGS else "mr"
    return UI[key][lang].format(**kw)

def finding_text(f, lang: str) -> str:
    lang = lang if lang in LANGS else "mr"
    return FINDINGS[(f.check, f.kind)][lang].format(**f.params)

FIELD_NAMES = {
    "employer": ("Employer", "मालक", "नियोक्ता"), "employee": ("Name", "नाव", "नाम"), "uan": ("UAN", "यूएएन", "यूएएन"),
    "pf_number": ("PF number", "पीएफ क्रमांक", "पीएफ नंबर"), "esi_number": ("ESI number", "ईएसआय क्रमांक", "ईएसआई नंबर"),
    "month": ("Month", "महिना", "महीना"), "pay_date": ("Paid on", "पगार दिल्याची तारीख", "भुगतान तिथि"),
    "days_paid": ("Days paid", "पगारी दिवस", "भुगतान वाले दिन"), "basic": ("Basic pay", "मूळ वेतन", "मूल वेतन"),
    "da": ("Dearness allowance", "महागाई भत्ता", "महंगाई भत्ता"), "hra": ("House rent allowance", "घरभाडे भत्ता", "मकान किराया भत्ता"),
    "overtime": ("Overtime", "ओव्हरटाइम", "ओवरटाइम"), "other_allowance": ("Other allowance", "इतर भत्ता", "अन्य भत्ता"),
    "gross": ("Gross earnings", "एकूण कमाई", "कुल कमाई"), "epf": ("PF deduction", "पीएफ कपात", "पीएफ कटौती"),
    "esi": ("ESI deduction", "ईएसआय कपात", "ईएसआई कटौती"), "pt": ("Professional tax", "व्यवसाय कर", "व्यावसायिक कर"),
    "tds": ("Income tax", "आयकर", "आयकर"), "advance": ("Advance recovered", "उचल वसुली", "अग्रिम वसूली"),
    "fine": ("Fine", "दंड", "जुर्माना"), "other_deduction": ("Other deduction", "इतर कपात", "अन्य कटौती"),
    "total_deductions": ("Total deductions", "एकूण कपात", "कुल कटौती"), "net": ("Net pay", "हातातला पगार", "हाथ में वेतन"),
}

def field_name(k: str, lang: str) -> str:
    return FIELD_NAMES[k][("en", "mr", "hi").index(lang if lang in LANGS else "mr")]
