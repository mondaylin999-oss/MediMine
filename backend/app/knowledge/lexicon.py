"""Symptom lexicon used by the deterministic extractor and the safety pre-screen.

STATUS: DRAFT — NOT CLINICALLY OR LINGUISTICALLY REVIEWED.
English and Myanmar (Burmese) expressions here were compiled by the development team as a
starting point. Every entry must be reviewed by qualified bilingual healthcare professionals
before production use (see docs/MEDICAL_SAFETY.md, "Translation review").

Each entry: code -> {
    "en": [regex patterns, matched case-insensitively with word boundaries],
    "my": [Myanmar patterns (regular expressions; most are plain substrings)],
    "my_neg": [Myanmar negated forms; matched and removed before positive matching],
    "name_en", "name_my", "body_system"
}
"""

LEXICON: dict[str, dict] = {
    "headache": {"name_en": "Headache", "name_my": "ခေါင်းကိုက်ခြင်း", "body_system": "neurological",
                 "en": [r"headaches?", r"head\s*(?:hurts|is hurting|pain|ache)", r"migraine"],
                 "my": ["ခေါင်းကိုက်", "ခေါင်းနာ"], "my_neg": ["ခေါင်းမကိုက်", "ခေါင်းမနာ"]},
    "fever": {"name_en": "Fever", "name_my": "အဖျား", "body_system": "general",
              "en": [r"fever(?:ish)?", r"high temperature", r"temperature", r"pyrexia"],
              "my": ["အဖျား", "ဖျား", "ကိုယ်ပူ"], "my_neg": ["မဖျား", "အဖျားမရှိ", "ကိုယ်မပူ"]},
    "sore_throat": {"name_en": "Sore throat", "name_my": "လည်ချောင်းနာခြင်း", "body_system": "respiratory",
                    "en": [r"sore throat", r"throat (?:hurts|pain|is sore)", r"painful throat"],
                    "my": ["လည်ချောင်းနာ"], "my_neg": ["လည်ချောင်းမနာ"]},
    "cough": {"name_en": "Cough", "name_my": "ချောင်းဆိုးခြင်း", "body_system": "respiratory",
              "en": [r"cough(?:ing|s)?"], "my": ["ချောင်းဆိုး"], "my_neg": ["ချောင်းမဆိုး"]},
    "runny_nose": {"name_en": "Runny nose", "name_my": "နှာရည်ယိုခြင်း", "body_system": "respiratory",
                   "en": [r"runny nose", r"running nose", r"nose is running"], "my": ["နှာရည်ယို", "နှာရည်ကျ"], "my_neg": []},
    "nasal_congestion": {"name_en": "Blocked or stuffy nose", "name_my": "နှာပိတ်ခြင်း", "body_system": "respiratory",
                         "en": [r"stuffy nose", r"blocked nose", r"nasal congestion", r"congested"], "my": ["နှာပိတ်", "နှာစေး"], "my_neg": []},
    "sneezing": {"name_en": "Sneezing", "name_my": "နှာချေခြင်း", "body_system": "respiratory",
                 "en": [r"sneez(?:e|es|ing)"], "my": ["နှာချေ"], "my_neg": []},
    "body_aches": {"name_en": "Body or muscle aches", "name_my": "ကိုယ်လက်ကိုက်ခဲခြင်း", "body_system": "musculoskeletal",
                   "en": [r"body aches?", r"muscle (?:aches?|pain)", r"aching all over", r"aches"],
                   "my": ["ကိုယ်လက်ကိုက်ခဲ", "ကြွက်သားနာ", "တစ်ကိုယ်လုံးကိုက်"], "my_neg": []},
    "fatigue": {"name_en": "Tiredness / fatigue", "name_my": "ပင်ပန်းနွမ်းနယ်ခြင်း", "body_system": "general",
                "en": [r"tired(?:ness)?", r"fatigue(?:d)?", r"exhausted", r"no energy", r"weak and tired"],
                "my": ["ပင်ပန်း", "မောပန်း", "အားမရှိ", "နွမ်းနယ်"], "my_neg": []},
    "chills": {"name_en": "Chills / shivering", "name_my": "ချမ်းတုန်ခြင်း", "body_system": "general",
               "en": [r"chills?", r"shiver(?:ing|s)?"], "my": ["ချမ်းတုန်", "ချမ်းနေ"], "my_neg": []},
    "nausea": {"name_en": "Nausea", "name_my": "ပျို့အန်ချင်ခြင်း", "body_system": "digestive",
               "en": [r"nause(?:a|ous)", r"feel(?:ing)? sick to my stomach", r"queasy"], "my": ["ပျို့", "အန်ချင်"], "my_neg": []},
    "vomiting": {"name_en": "Vomiting", "name_my": "အော့အန်ခြင်း", "body_system": "digestive",
                 "en": [r"vomit(?:ing|ed)?", r"throwing up", r"threw up"], "my": ["အော့အန်", "အန်တယ်", "အန်နေ"], "my_neg": ["မအန်"]},
    "diarrhea": {"name_en": "Diarrhoea", "name_my": "ဝမ်းလျှောခြင်း", "body_system": "digestive",
                 "en": [r"diarrh(?:o)?ea", r"loose stools?", r"watery stools?"], "my": ["ဝမ်းလျှော", "ဝမ်းပျက်"], "my_neg": ["ဝမ်းမလျှော"]},
    "abdominal_pain": {"name_en": "Stomach / abdominal pain", "name_my": "ဗိုက်နာခြင်း", "body_system": "digestive",
                       "en": [r"stomach (?:ache|pain|hurts|cramps?)", r"stomachache", r"abdominal pain", r"belly (?:ache|pain)", r"tummy (?:ache|pain|hurts)"],
                       "my": ["ဗိုက်နာ", "ဗိုက်အောင့်", "အစာအိမ်နာ"], "my_neg": ["ဗိုက်မနာ"]},
    "heartburn": {"name_en": "Heartburn / burning after eating", "name_my": "ရင်ပူခြင်း", "body_system": "digestive",
                  "en": [r"heartburn", r"acid reflux", r"burning (?:in my )?(?:chest|stomach) after eating"], "my": ["ရင်ပူ", "ရင်ပြည်ဆို"], "my_neg": []},
    "bloating": {"name_en": "Bloating", "name_my": "ဗိုက်ပွခြင်း", "body_system": "digestive",
                 "en": [r"bloat(?:ed|ing)"], "my": ["ဗိုက်ပွ", "လေပွ"], "my_neg": []},
    "loss_of_appetite": {"name_en": "Loss of appetite", "name_my": "အစားမဝင်ခြင်း", "body_system": "general",
                         "en": [r"loss of appetite", r"no appetite", r"not hungry"], "my": ["အစားမဝင်", "စားချင်စိတ်မရှိ"], "my_neg": []},
    "dizziness": {"name_en": "Dizziness", "name_my": "ခေါင်းမူးခြင်း", "body_system": "neurological",
                  "en": [r"dizz(?:y|iness)", r"light-?headed", r"vertigo"], "my": ["ခေါင်းမူး", "မူးဝေ", "မူးနေ"], "my_neg": ["မမူး"]},
    "light_sensitivity": {"name_en": "Sensitivity to light", "name_my": "အလင်းရောင်ကို မခံနိုင်ခြင်း", "body_system": "neurological",
                          "en": [r"sensitiv(?:e|ity) to light", r"light hurts my eyes", r"photophobia"], "my": [], "my_neg": []},
    "stiff_neck": {"name_en": "Stiff neck", "name_my": "လည်ပင်းတောင့်ခြင်း", "body_system": "neurological",
                   "en": [r"stiff neck", r"neck (?:is )?stiff"], "my": ["လည်ပင်းတောင့်"], "my_neg": []},
    "rash": {"name_en": "Rash", "name_my": "အဖုအပိမ့်ထွက်ခြင်း", "body_system": "skin",
             "en": [r"rash(?:es)?", r"spots on (?:my )?skin"], "my": ["အနီကွက်", "အဖုထွက်", "အဖုအပိမ့်"], "my_neg": []},
    "hives": {"name_en": "Hives (raised itchy welts)", "name_my": "အင်ပျဉ်ထခြင်း", "body_system": "skin",
              "en": [r"hives", r"welts", r"urticaria"], "my": ["အင်ပျဉ်"], "my_neg": []},
    # ---------- warning-sign symptoms used by the safety engine ----------
    "chest_pain": {"name_en": "Chest pain or pressure", "name_my": "ရင်ဘတ်နာခြင်း", "body_system": "cardiovascular",
                   "en": [r"chest (?:pain|pressure|tightness|hurts|is tight)", r"(?:pain|pressure|tightness|squeezing) in (?:my |the )?chest", r"crushing chest"],
                   "my": ["ရင်ဘတ်.{0,8}(?:နာ|အောင့်|ကျပ်)", "ရင်အုံ.{0,8}နာ"], "my_neg": ["ရင်ဘတ်မနာ", "ရင်ဘတ်မအောင့်"]},
    "difficulty_breathing": {"name_en": "Difficulty breathing / shortness of breath", "name_my": "အသက်ရှူကျပ်ခြင်း", "body_system": "respiratory",
                             "en": [r"short(?:ness)? of breath", r"difficulty breathing", r"trouble breathing", r"hard to breathe",
                                    r"breathless(?:ness)?", r"can'?t breathe", r"cannot breathe", r"struggling to breathe"],
                             "my": ["အသက်ရှူ.{0,8}(?:ကျပ်|ခက်)", "အသက်ရှူမဝ", "အသက်ရှူမရ", "မောဟိုက်"], "my_neg": ["အသက်ရှူမကျပ်"]},
    "wheezing": {"name_en": "Wheezing", "name_my": "ရှူသံမြည်ခြင်း", "body_system": "respiratory",
                 "en": [r"wheez(?:e|ing)"], "my": [], "my_neg": []},
    "sweating": {"name_en": "Sweating / cold sweat", "name_my": "ချွေးထွက်ခြင်း", "body_system": "general",
                 "en": [r"sweat(?:ing|y)?", r"cold sweat"], "my": ["ချွေးထွက်", "ချွေးပြန်"], "my_neg": []},
    "arm_or_jaw_pain": {"name_en": "Pain spreading to arm, jaw or back", "name_my": "လက်မောင်း/မေးရိုးသို့ နာကျင်မှုပျံ့ခြင်း", "body_system": "cardiovascular",
                        "en": [r"(?:left )?arm pain", r"pain (?:in|down|spreading to) (?:my )?(?:left )?(?:arm|jaw)", r"jaw pain"], "my": ["လက်မောင်းနာ", "မေးရိုးနာ"], "my_neg": []},
    "face_droop": {"name_en": "Face drooping on one side", "name_my": "မျက်နှာတစ်ခြမ်းရွဲ့ခြင်း", "body_system": "neurological",
                   "en": [r"face (?:is )?droop(?:ing|y)?", r"droop(?:ing|y) face", r"one side of (?:my|his|her|their) face"],
                   "my": ["မျက်နှာတစ်ခြမ်းရွဲ့", "ပါးစပ်ရွဲ့", "မျက်နှာရွဲ့"], "my_neg": []},
    "one_sided_weakness": {"name_en": "Sudden weakness or numbness on one side", "name_my": "ကိုယ်တစ်ခြမ်း အားနည်း/ထုံကျဉ်ခြင်း", "body_system": "neurological",
                           "en": [r"weak(?:ness)? (?:in|on) one side", r"one side (?:of (?:my|his|her) body )?(?:is )?(?:weak|numb)", r"can'?t (?:lift|move) (?:my|his|her) (?:arm|leg)", r"numb(?:ness)? on one side"],
                           "my": ["တစ်ခြမ်းအားနည်း", "တစ်ခြမ်းထုံ", "လက်တစ်ဖက်အားမရှိ", "ခြေလက်တစ်ဖက်ထုံ"], "my_neg": []},
    "speech_difficulty": {"name_en": "Slurred or difficult speech", "name_my": "စကားပြောမပီခြင်း", "body_system": "neurological",
                          "en": [r"slurred speech", r"slurring", r"can'?t speak", r"trouble speaking", r"difficulty speaking"],
                          "my": ["စကားမပီ", "စကားပြောမပီ", "စကားပြောရခက်"], "my_neg": []},
    "confusion": {"name_en": "Sudden confusion", "name_my": "ရုတ်တရက် စိတ်ရှုပ်ထွေးခြင်း", "body_system": "neurological",
                  "en": [r"confus(?:ed|ion)", r"disoriented"], "my": ["စိတ်ရှုပ်ထွေး"], "my_neg": []},
    "loss_of_consciousness": {"name_en": "Fainting / loss of consciousness", "name_my": "သတိလစ်ခြင်း", "body_system": "neurological",
                              "en": [r"faint(?:ed|ing)?", r"passed out", r"pass(?:ing)? out", r"unconscious", r"blacked out", r"unresponsive"],
                              "my": ["သတိလစ်", "မေ့မြော", "မူးလဲ"], "my_neg": []},
    "seizure": {"name_en": "Seizure / fit", "name_my": "အတက်ရောဂါဖောက်ခြင်း", "body_system": "neurological",
                "en": [r"seizures?", r"convuls(?:ion|ions|ing)", r"fitting", r"having a fit"], "my": ["အတက်ဖောက်", "ဝက်ရူးပြန်"], "my_neg": []},
    "throat_or_tongue_swelling": {"name_en": "Swelling of throat, tongue or lips", "name_my": "လည်ချောင်း/လျှာ/နှုတ်ခမ်း ရောင်ခြင်း", "body_system": "immune",
                                  "en": [r"(?:throat|tongue|lips?) (?:is |are )?swell(?:ing|ed|s)", r"swollen (?:throat|tongue|lips?)", r"throat (?:is )?closing"],
                                  "my": ["လျှာရောင်", "နှုတ်ခမ်းရောင်", "လည်ချောင်းပိတ်"], "my_neg": []},
    "face_swelling": {"name_en": "Facial swelling", "name_my": "မျက်နှာရောင်ခြင်း", "body_system": "immune",
                      "en": [r"face (?:is )?swell(?:ing|ed)", r"swollen face", r"eyes? swell(?:ing|ed)"], "my": ["မျက်နှာရောင်"], "my_neg": []},
    "severe_bleeding": {"name_en": "Heavy bleeding", "name_my": "သွေးအများအပြားထွက်ခြင်း", "body_system": "general",
                        "en": [r"bleeding (?:heavily|a lot|won'?t stop|that won'?t stop)", r"heavy bleeding", r"(?:won'?t|can'?t|doesn'?t) stop bleeding", r"lots of blood"],
                        "my": ["သွေးမတိတ်", "သွေးအများကြီးထွက်", "သွေးထွက်လွန်"], "my_neg": []},
}

SEVERITY_WORDS = {
    "severe": [r"severe(?:ly)?", r"very bad", r"terrible", r"unbearable", r"worst", r"extreme(?:ly)?", r"intense", r"really bad", r"crushing"],
    "moderate": [r"moderate(?:ly)?", r"quite bad", r"pretty bad"],
    "mild": [r"mild(?:ly)?", r"slight(?:ly)?", r"a little", r"a bit", r"minor", r"low[- ]grade"],
}
SEVERITY_WORDS_MY = {
    "severe": ["အရမ်း", "ပြင်းပြင်း", "ပြင်းထန်", "သိပ်"],
    "moderate": ["အသင့်အတင့်"],
    "mild": ["နည်းနည်း", "အနည်းငယ်", "နည်းနည်းလေး"],
}
PROGRESSION_WORDS = {
    "worse": [r"getting worse", r"worsening", r"worse and worse", r"keeps getting worse"],
    "better": [r"getting better", r"improving", r"better now"],
}
PROGRESSION_WORDS_MY = {"worse": ["ပိုဆိုး", "ဆိုးလာ"], "better": ["သက်သာလာ", "ကောင်းလာ"]}
ONSET_WORDS = {"sudden": [r"sudden(?:ly)?", r"all of a sudden", r"out of nowhere"], "gradual": [r"gradual(?:ly)?", r"slowly"]}
ONSET_WORDS_MY = {"sudden": ["ရုတ်တရက်"], "gradual": ["တဖြည်းဖြည်း"]}

EN_NEGATORS = r"\b(?:no|not|without|don'?t have|do not have|doesn'?t have|haven'?t had|never had|denies|deny|none|free of)\b"

ALL_CODES = set(LEXICON)
