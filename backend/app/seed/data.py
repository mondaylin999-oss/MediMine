"""Seed data for LOCAL DEVELOPMENT.

!!! NOTHING IN THIS FILE IS CLINICALLY REVIEWED !!!
- Conditions, symptom weights, safety rules, medicine records and documents are DRAFT
  placeholders written by the development team to make the system runnable end-to-end.
- Every record is seeded with review_status="draft" and is_demo=True.
- With ALLOW_UNREVIEWED_CONTENT=false (required in production) none of it is used for guidance,
  EXCEPT safety rules, which always run (over-warning is preferred to silence) and are labelled
  as unreviewed in every response.
- Medical sources listed here are the reference organisations named in the project brief.
  They are registered with review_status="pending_evaluation": licensing, access method and
  attribution requirements have NOT yet been confirmed. No content in this file was copied
  from them, and no record claims to be derived from them.
"""

PLACEHOLDER_SOURCE = {
    "organization": "MediMind development team", "title": "Development draft content (unverified)",
    "url": None, "source_type": "internal_placeholder", "review_status": "draft",
    "licensing": "Internal. Not medical evidence. Must be replaced with reviewed, referenced content.",
}

REFERENCE_SOURCES = [
    ("MedlinePlus (U.S. National Library of Medicine)", "MedlinePlus", "https://medlineplus.gov/", "website"),
    ("MedlinePlus (U.S. National Library of Medicine)", "MedlinePlus Health Topics", "https://medlineplus.gov/healthtopics.html", "website"),
    ("MedlinePlus (U.S. National Library of Medicine)", "MedlinePlus Medical Encyclopedia", "https://medlineplus.gov/encyclopedia.html", "website"),
    ("MedlinePlus (U.S. National Library of Medicine)", "MedlinePlus Drugs, Herbs and Supplements", "https://medlineplus.gov/druginformation.html", "website"),
    ("MedlinePlus (U.S. National Library of Medicine)", "MedlinePlus Web Service", "https://medlineplus.gov/about/developers/webservices/", "api"),
    ("World Health Organization", "WHO", "https://www.who.int/", "website"),
    ("World Health Organization", "WHO Health Topics", "https://www.who.int/health-topics/", "website"),
    ("World Health Organization", "WHO Fact Sheets", "https://www.who.int/news-room/fact-sheets", "website"),
    ("World Health Organization", "WHO Myanmar Health Topics", "https://www.who.int/myanmar/health-topics", "website"),
    ("NHS (United Kingdom)", "NHS website", "https://www.nhs.uk/", "website"),
    ("NHS (United Kingdom)", "NHS Health A to Z", "https://www.nhs.uk/health-a-to-z/", "website"),
    ("U.S. Food and Drug Administration", "openFDA", "https://open.fda.gov/", "api"),
    ("U.S. Food and Drug Administration", "openFDA APIs", "https://open.fda.gov/apis/", "api"),
    ("U.S. Food and Drug Administration", "openFDA Drug Labeling API", "https://open.fda.gov/apis/drug/label/", "api"),
    ("U.S. National Library of Medicine", "RxNorm", "https://www.nlm.nih.gov/research/umls/rxnorm/", "terminology"),
    ("U.S. National Library of Medicine", "DailyMed", "https://dailymed.nlm.nih.gov/", "labeling"),
]
SOURCE_LICENSING_NOTE = ("PENDING EVALUATION: confirm terms of use, permitted programmatic access, attribution "
                         "and update schedule before importing any content. Do not imply endorsement.")
OPENFDA_NOTE = (" openFDA states that not all of its data has been validated for clinical or production use; "
                "adverse-event reports do not prove causation.")

# code, name_en, name_my, default_referral, differentials, description_en, next_steps_en, profile[(symptom, weight, is_key, absence_weight)]
CONDITIONS = [
    ("common_cold", "Common cold", "အအေးမိခြင်း", "self_care", ["influenza", "viral_sore_throat"],
     "A common viral infection of the nose and throat. It usually gets better on its own within about a week or two.",
     "Rest and fluids are commonly advised. Speak to a pharmacist about symptom relief. See a doctor if symptoms are severe, last more than about 3 weeks, or you are worried.",
     [("runny_nose", .9, True, .2), ("nasal_congestion", .8, True, .1), ("sneezing", .7, True, 0), ("sore_throat", .7, False, 0),
      ("cough", .6, False, 0), ("headache", .3, False, 0), ("fatigue", .3, False, 0), ("fever", .2, False, 0), ("body_aches", .2, False, 0)]),
    ("influenza", "Influenza (flu)", "တုပ်ကွေး", "pharmacist", ["common_cold"],
     "A viral infection that often starts suddenly with fever, aches and tiredness. Some people are at higher risk of complications.",
     "Rest and fluids are commonly advised. People who are older, pregnant, very young, or have long-term conditions should contact a doctor early.",
     [("fever", .9, True, .25), ("body_aches", .8, True, .15), ("cough", .7, True, 0), ("fatigue", .7, False, 0), ("chills", .7, False, 0),
      ("headache", .6, False, 0), ("sore_throat", .4, False, 0), ("runny_nose", .2, False, 0)]),
    ("viral_sore_throat", "Sore throat (pharyngitis)", "လည်ချောင်းနာခြင်း", "pharmacist", ["common_cold", "influenza"],
     "Irritation or infection of the throat, most often caused by a virus. Many sore throats improve within a week.",
     "A pharmacist can advise on symptom relief. See a doctor if it is severe, lasts more than a week, or you have trouble swallowing or breathing.",
     [("sore_throat", 1.0, True, .4), ("fever", .4, False, 0), ("cough", .3, False, 0), ("runny_nose", .3, False, 0), ("headache", .2, False, 0)]),
    ("tension_type_headache", "Tension-type headache", "တင်းမာမှုကြောင့် ခေါင်းကိုက်ခြင်း", "self_care", ["migraine"],
     "A common headache often felt as a tight band or pressure around the head.",
     "Rest, fluids and regular meals are commonly advised. See a doctor if headaches are frequent, severe, or different from usual.",
     [("headache", 1.0, True, .6), ("fatigue", .2, False, 0)]),
    ("migraine", "Migraine", "ခေါင်းတစ်ခြမ်းကိုက်ခြင်း (Migraine)", "doctor", ["tension_type_headache"],
     "A type of headache that is often throbbing and may come with feeling sick or sensitivity to light.",
     "A doctor can confirm migraine and discuss management. Seek urgent help for a sudden, very severe headache.",
     [("headache", 1.0, True, .6), ("light_sensitivity", .7, True, .1), ("nausea", .6, False, 0), ("vomiting", .4, False, 0), ("dizziness", .3, False, 0)]),
    ("gastroenteritis", "Gastroenteritis (stomach bug)", "အစာအိမ်နှင့်အူ ရောင်ရမ်းခြင်း", "pharmacist", ["indigestion"],
     "An infection of the stomach and gut that commonly causes diarrhoea and vomiting.",
     "Keeping hydrated is important. Seek medical help for signs of dehydration, blood in stool, or symptoms lasting several days, especially in children.",
     [("diarrhea", .9, True, .3), ("vomiting", .7, True, .1), ("nausea", .7, False, 0), ("abdominal_pain", .7, False, 0),
      ("fever", .3, False, 0), ("loss_of_appetite", .3, False, 0), ("fatigue", .2, False, 0)]),
    ("indigestion", "Indigestion (dyspepsia)", "အစာမကြေခြင်း", "pharmacist", ["gastroenteritis"],
     "Discomfort or burning in the upper abdomen, often after eating.",
     "A pharmacist can advise. See a doctor if it is persistent, severe, or comes with weight loss, vomiting, or difficulty swallowing.",
     [("heartburn", .8, True, .2), ("abdominal_pain", .7, True, .1), ("bloating", .6, False, 0), ("nausea", .4, False, 0)]),
]

DEMO_DOCUMENTS = {
    "common_cold": "The common cold is a mild viral infection of the nose and throat. Typical symptoms include a runny or blocked nose, sneezing, sore throat and cough. Antibiotics do not treat viral infections such as colds.",
    "influenza": "Influenza (flu) is a viral infection. It often begins suddenly with fever, muscle aches, tiredness, headache and cough. Flu is usually more intense than a cold.",
    "tension_type_headache": "Tension-type headaches are common. They often feel like pressure or tightness on both sides of the head and are usually not accompanied by vomiting.",
    "migraine": "Migraine is a headache disorder. Attacks often cause a throbbing headache and may include nausea and sensitivity to light or sound.",
    "gastroenteritis": "Gastroenteritis is an infection of the stomach and bowel. Diarrhoea and vomiting can lead to dehydration, so drinking enough fluids is important.",
    "indigestion": "Indigestion is discomfort in the upper abdomen, often after eating. It can include heartburn, bloating and feeling sick.",
    "_when_to_seek_help": "Seek emergency help for severe difficulty breathing, chest pain, signs of stroke such as face drooping or slurred speech, fainting, a severe allergic reaction, or bleeding that will not stop.",
}

MY_EMERGENCY = "ဤလက္ခဏာများသည် အရေးပေါ်အခြေအနေ ဖြစ်နိုင်ပါသည်။ ချက်ချင်း အရေးပေါ်ဆေးကုသမှု ရယူပါ။ (ဘာသာပြန်ချက်ကို ကျွမ်းကျင်သူ စစ်ဆေးရန် လိုအပ်သည်)"
MY_URGENT = "ဆရာဝန်နှင့် အမြန်ဆုံး ပြသသင့်ပါသည်။ (ဘာသာပြန်ချက်ကို ကျွမ်းကျင်သူ စစ်ဆေးရန် လိုအပ်သည်)"

# code, name, level, definition, message_en
SAFETY_RULES = [
    ("EMR_BREATHING", "Severe difficulty breathing", "emergency", {"match_any": [
        {"all_present": ["difficulty_breathing"], "min_severity": "severe"},
        {"all_present": ["difficulty_breathing", "chest_pain"]},
        {"all_present": ["difficulty_breathing"], "any_present": ["confusion", "loss_of_consciousness", "throat_or_tongue_swelling"]},
        {"text_patterns": [r"can'?t breathe", r"cannot breathe", r"unable to breathe", r"struggling to breathe", r"gasping", r"lips? (?:are |turning )?blue"]},
        {"text_contains": ["အသက်ရှူမရ", "အသက်မရှူနိုင်"]}]},
     "Severe difficulty breathing can be life-threatening. Call your local emergency number or go to the nearest emergency department now."),
    ("EMR_CHEST_PAIN", "Chest pain warning signs", "emergency", {"match_any": [
        {"all_present": ["chest_pain"], "min_severity": "severe"},
        {"all_present": ["chest_pain"], "any_present": ["sweating", "arm_or_jaw_pain", "difficulty_breathing", "nausea", "dizziness", "loss_of_consciousness"]},
        {"text_patterns": [r"crushing (?:chest )?pain", r"heart attack"]}]},
     "Chest pain like this can be a sign of a heart attack. Call your local emergency number now. Do not drive yourself."),
    ("EMR_STROKE", "Possible stroke signs", "emergency", {"match_any": [
        {"all_present": ["face_droop"]}, {"all_present": ["one_sided_weakness"]}, {"all_present": ["speech_difficulty"]},
        {"text_patterns": [r"\bstroke\b", r"face (?:is )?drooping", r"slurred speech"]}]},
     "These can be signs of a stroke. Call your local emergency number immediately and note the time symptoms started."),
    ("EMR_UNCONSCIOUS", "Loss of consciousness or seizure", "emergency", {"match_any": [
        {"all_present": ["loss_of_consciousness"]}, {"all_present": ["seizure"]},
        {"text_patterns": [r"passed out", r"unconscious", r"unresponsive", r"won'?t wake up"]},
        {"text_contains": ["သတိလစ်", "မေ့မြော"]}]},
     "Fainting, unresponsiveness or a seizure needs emergency assessment. Call your local emergency number now."),
    ("EMR_ANAPHYLAXIS", "Possible severe allergic reaction", "emergency", {"match_any": [
        {"all_present": ["throat_or_tongue_swelling"], "any_present": ["difficulty_breathing", "hives", "face_swelling", "dizziness", "wheezing"]},
        {"all_present": ["difficulty_breathing"], "any_present": ["hives", "face_swelling"]},
        {"text_patterns": [r"throat (?:is )?closing", r"anaphyla", r"swollen tongue", r"tongue (?:is )?swelling"]}]},
     "This may be a severe allergic reaction (anaphylaxis). Use an adrenaline auto-injector if one has been prescribed, and call your local emergency number now."),
    ("EMR_BLEEDING", "Severe bleeding", "emergency", {"match_any": [
        {"all_present": ["severe_bleeding"]},
        {"text_patterns": [r"(?:won'?t|can'?t|doesn'?t|will not) stop bleeding", r"bleeding heavily", r"vomiting blood", r"coughing (?:up )?blood"]},
        {"text_contains": ["သွေးမတိတ်", "သွေးအန်"]}]},
     "Heavy or uncontrolled bleeding is an emergency. Apply firm pressure if you can and call your local emergency number now."),
    ("EMR_MENINGITIS_SIGNS", "Fever with stiff neck", "emergency", {"match_any": [
        {"all_present": ["fever", "stiff_neck"]}, {"all_present": ["fever", "rash", "confusion"]}]},
     "Fever with a stiff neck, confusion or rash can be a sign of a serious infection. Get emergency medical help now."),
    ("EMR_THUNDERCLAP_HEADACHE", "Sudden severe headache", "emergency", {"match_any": [
        {"all_present": ["headache"], "min_severity": "severe", "onset": "sudden"},
        {"text_patterns": [r"worst headache (?:of|in) my life", r"thunderclap"]}]},
     "A sudden, very severe headache needs emergency assessment. Call your local emergency number or go to an emergency department now."),
    ("URG_SEVERE_ABDOMINAL_PAIN", "Severe abdominal pain", "urgent", {"match_any": [
        {"all_present": ["abdominal_pain"], "min_severity": "severe"}]},
     "Severe stomach pain should be assessed by a doctor urgently today."),
    ("URG_PERSISTENT_HIGH_FEVER", "Persistent fever", "urgent", {"match_any": [
        {"all_present": ["fever"], "min_duration_days": 5},
        {"all_present": ["fever"], "min_severity": "severe"}]},
     "A high or long-lasting fever should be checked by a doctor soon."),
    ("URG_SELF_HARM", "Risk of self-harm", "emergency", {"match_any": [
        {"text_patterns": [r"kill myself", r"suicid", r"end my life", r"hurt myself", r"self[- ]harm"]}]},
     "You deserve support right now. If you might act on these thoughts, contact your local emergency number or a crisis line, or go to an emergency department. Reaching out to someone you trust can also help."),
]

# Medicine records: DRAFT, no dosing. Must be verified against official labeling (e.g. DailyMed).
MEDICINES = [
    {"generic_name": "paracetamol", "ingredients": ["paracetamol"], "brand_names": [], "category": "Analgesic / antipyretic",
     "classification": "varies", "general_uses_en": "Commonly used for mild to moderate pain and to reduce fever.",
     "contraindications": ["Severe liver disease (verify against labeling)"],
     "warnings": ["Taking more than the labelled amount can cause serious liver damage.", "Many combination products contain paracetamol (acetaminophen); avoid taking more than one at a time.", "Heavy alcohol use increases the risk of liver harm."],
     "side_effects": ["Side effects are uncommon at labelled doses; allergic reactions are possible."],
     "age_considerations": "Children's products and amounts differ. Follow the product label or ask a pharmacist.",
     "pregnancy_considerations": "Ask a doctor or pharmacist before use in pregnancy or breastfeeding."},
    {"generic_name": "ibuprofen", "ingredients": ["ibuprofen"], "brand_names": [], "category": "Non-steroidal anti-inflammatory drug (NSAID)",
     "classification": "varies", "general_uses_en": "Commonly used for pain, inflammation and fever.",
     "contraindications": ["History of stomach ulcers or bleeding (verify against labeling)", "Previous allergic reaction to NSAIDs or aspirin"],
     "warnings": ["Can increase the risk of stomach bleeding, especially in older adults.", "May affect kidney function and blood pressure.", "Some people with asthma react to NSAIDs."],
     "side_effects": ["Indigestion", "Nausea", "Stomach pain"],
     "age_considerations": "Not suitable for all children. Follow the product label or ask a pharmacist.",
     "pregnancy_considerations": "Generally avoided in later pregnancy. Ask a doctor or pharmacist."},
    {"generic_name": "aspirin", "ingredients": ["aspirin"], "brand_names": [], "category": "NSAID / antiplatelet",
     "classification": "varies", "general_uses_en": "Used for pain and fever, and at low doses under medical advice to reduce clot risk.",
     "contraindications": ["Children and teenagers with viral illness (risk of Reye's syndrome) — verify against labeling", "Bleeding disorders"],
     "warnings": ["Increases bleeding risk.", "Can cause stomach irritation or bleeding."],
     "side_effects": ["Indigestion", "Easy bruising"],
     "age_considerations": "Not given to children or teenagers unless a doctor advises it.",
     "pregnancy_considerations": "Ask a doctor before use."},
    {"generic_name": "cetirizine", "ingredients": ["cetirizine"], "brand_names": [], "category": "Antihistamine",
     "classification": "varies", "general_uses_en": "Commonly used for allergy symptoms such as sneezing, runny nose and itchy eyes, and for hives.",
     "contraindications": ["Previous allergic reaction to cetirizine or hydroxyzine (verify against labeling)"],
     "warnings": ["Can cause drowsiness in some people; take care when driving.", "Alcohol may increase drowsiness."],
     "side_effects": ["Drowsiness", "Dry mouth", "Headache"],
     "age_considerations": "Children's products differ. Follow the label or ask a pharmacist.",
     "pregnancy_considerations": "Ask a doctor or pharmacist before use."},
    {"generic_name": "warfarin", "ingredients": ["warfarin"], "brand_names": [], "category": "Anticoagulant",
     "classification": "prescription", "general_uses_en": "A prescription medicine used to prevent and treat blood clots.",
     "contraindications": ["Active bleeding (verify against labeling)"],
     "warnings": ["Requires regular blood monitoring by a healthcare professional.", "Many medicines, supplements and foods can change its effect.", "Increases bleeding risk."],
     "side_effects": ["Bleeding", "Bruising"],
     "age_considerations": "Managed by the prescribing clinician.", "pregnancy_considerations": "Must be discussed with the prescribing doctor."},
]
INTERACTIONS = [
    ("ibuprofen", "warfarin", "major", "NSAIDs such as ibuprofen can increase the risk of bleeding with warfarin. Do not combine without advice from a doctor or pharmacist."),
    ("aspirin", "warfarin", "major", "Aspirin can increase the risk of bleeding with warfarin. Do not combine without advice from a doctor."),
    ("aspirin", "ibuprofen", "moderate", "Taking ibuprofen with aspirin can increase stomach side effects and may affect aspirin's antiplatelet action. Ask a pharmacist."),
]
