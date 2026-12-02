"""All words shown in the dashboard, in English and Bangla."""

EN = {
    "map_kind": "Map type", "map_kinds": ["Area map", "Study points (tested)"],
    "no_area": "Run python make_area_map.py to create the area map.",
    "area_note": "Prototype map. One 500 m square is coloured from a single point at its centre, "
                 "so risk can differ inside it. Only places within 3 km of recorded landslides "
                 "are shown; blank does not mean safe. The accuracy in About was not measured "
                 "for this map. Red: High. Yellow: Medium. Green: Low.",
    "reasons": "❓ Why this risk? In simple words",
    "describe": {
        "slope": ["⛰️ The land is almost flat ({value:.0f}°).",
                  "⛰️ The land has a gentle to medium slope ({value:.0f}°).",
                  "⛰️ The land is steep ({value:.0f}°)."],
        "road_distance": ["🛣️ A road is very close (about {value:.0f} m).",
                          "🛣️ A road is fairly close (about {value:.0f} m).",
                          "🛣️ The nearest road is far (about {value:.0f} m)."],
        "ndvi": ["🌳 There were very few plants here in 1999-2000.",
                 "🌳 There was a medium amount of plants here in 1999-2000.",
                 "🌳 There were many plants here in 1999-2000."],
        "height_above_drainage": ["💧 It is about {value:.0f} m above the nearest stream."]},
    "like_slide": "Closer to our typical landslide points.",
    "like_other": "Closer to our typical other points.",
    "reasons_note": "🔺 closer to landslide points, 🔹 closer to other points. This describes the "
                    "place. It is not proof of cause or the model's exact reason; the model also "
                    "uses other data.",
    "code": "en",
    "download": "📄 Download report", "report_title": "Landslide susceptibility report",
    "download_hint": "Open the file in a browser, then print it or save it as PDF.",
    "report_date": "Report made", "print": "Print / Save as PDF",
    "report_note": "Rain values are from the time the place was checked.",
    "help": "📞 Emergency numbers (Bangladesh)", "help_columns": ["Number", "Use"],
    "contacts": {"emergency": "National emergency: police, fire service, ambulance",
                 "fire": "Fire Service and Civil Defence",
                 "warning": "Recorded weather and disaster early warnings",
                 "info": "Government information service"},
    "title": "Landslide Susceptibility Checker",
    "subtitle": "Check how landslide-prone a place in the Chittagong hilly areas is, see the rain warning and get safety advice.",
    "tabs": ["📍 Check a location", "🗺️ Risk map", "ℹ️ About"],
    "choose": "1. Choose a place",
    "hint": "Search a name, click on the map, pick an example, or type the numbers.",
    "search": "Place name", "search_hint": "e.g. Kaptai", "search_button": "Search",
    "found": "Search results", "pick": "Choose a result",
    "not_found": "No place found in the study area. Try another spelling or click on the map.",
    "search_failed": "Search is not available now. Click on the map instead.",
    "examples": "Example places",
    "example_names": ["Choose an example", "Example 1 (beside a road)", "Example 2 (flat land)"],
    "lat": "Latitude", "lon": "Longitude", "check": "🔍 Check this place",
    "result": "2. Result", "start": "👈 Choose a place and press the check button.",
    "loading": "Collecting satellite, road and rain data...",
    "failed": "Could not collect the data. Check the internet and the Earth Engine login.",
    "outside": "That point is outside the study area.",
    "water": "💧 This place is water or has no map data. Please choose a point on land.",
    "far": "This place is {km:.1f} km from the nearest recorded landslide. The model was trained "
           "within 3 km, so do not rely on this result.",
    "susceptibility": "Susceptibility", "score": "Model score", "checked": "Checked place",
    "levels": {"High": "HIGH", "Medium": "MEDIUM", "Low": "LOW"},
    "alert": {
        "High": ("HIGH ALERT", "This place looks very similar to places where landslides were recorded.",
                 ["Stay away from steep slopes during heavy or long rain",
                  "Watch for ground cracks, tilting trees or muddy water from the hill",
                  "Follow warnings from local authorities and move early if told to"]),
        "Medium": ("BE CAUTIOUS", "This place shares some features with recorded landslide places.",
                   ["Be careful near slopes and road cuts during heavy rain",
                    "Keep drains clear and avoid cutting the hill",
                    "Check local weather and official warnings"]),
        "Low": ("LOW SUSCEPTIBILITY",
                "This place looks less like recorded landslide places. The risk is not zero.",
                ["Still follow official warnings during heavy rain",
                 "New hill cutting or construction can change the risk"])},
    "why": "🔎 About this place",
    "why_note": "A comparison with typical (middle) values in our data. "
                "It is not the exact reason for the model's score.",
    "columns": ["Feature", "This place", "Typical landslide point", "Typical other point"],
    "features": {"slope": "Slope (degrees)", "road_distance": "Distance to road (m)",
                 "ndvi": "Greenness in 1999-2000 (NDVI)",
                 "height_above_drainage": "Height above stream (m)"},
    "rain": "🌧️ Rain forecast (prototype)",
    "hours": {3: "Most in 3 hours", 24: "Most in 24 hours", 72: "Most in 3 days"},
    "rain_alert": "Heavy rain: the forecast reaches a landslide warning amount. "
                  "Stay away from slopes and follow official warnings.",
    "rain_high": "🚨 HIGH susceptibility AND heavy rain. Take this seriously: "
                 "contact local authorities and be ready to move.",
    "rain_ok": "The forecast is below the warning amounts. This does not mean it is safe.",
    "rain_note": "Warning amounts: 100 mm in 3 h, 200 mm in 24 h, 350 mm in 72 h (Geological Survey "
                 "of Bangladesh). Prototype: forecasts can miss heavy local rain. This is not an "
                 "official warning. [Weather data by Open-Meteo.com](https://open-meteo.com/)",
    "rain_failed": "Rain forecast is not available now.",
    "daily": "Rain per day (mm), past and forecast",
    "places": "places", "recorded": "{share:.0%} had a recorded landslide", "show": "Show levels",
    "one_level": "Choose at least one level.",
    "map_note": "Red: High. Yellow: Medium. Green: Low. These are the study points, not a full "
                "area map. Each was scored by a model that did not see its area.",
    "no_map": "Run python select_model.py to create the map data.",
    "about": """
#### How it works
1. The place you choose is looked up in Google Earth Engine and OpenStreetMap.
2. Terrain, rainfall, satellite, soil, river and road values are collected.
3. A Random Forest model gives a score: **Low**, **Medium** or **High** (limits 33% and 67%).
4. A separate rain forecast is compared with warning amounts.

#### How good is it?
| Test on unseen areas | Accuracy | AUC |
|---|---|---|
| With road distance | 79.9% | 0.882 |
| Without road distance | 73.1% | 0.810 |

#### Please remember
- The score does not say **when** a landslide will happen.
- Landslide records may have been collected near roads, which can favour road distance.
- Data: Rabby and Li landslide inventory (CC BY), Google Earth Engine datasets,
  OpenStreetMap contributors, Open-Meteo.com.
""",
    "footer": "University prototype. Do not use it as the only basis for safety decisions. "
              "Team: Saima Ajim and Kazi Elin Sanjida.",
}

BN = {
    "map_kind": "ম্যাপের ধরন", "map_kinds": ["এলাকার ম্যাপ", "গবেষণা পয়েন্ট (পরীক্ষিত)"],
    "no_area": "এলাকার ম্যাপ বানাতে চালান: python make_area_map.py",
    "area_note": "প্রোটোটাইপ ম্যাপ। প্রতিটি ৫০০ মি ঘরের রং মাঝখানের একটিমাত্র পয়েন্ট থেকে, তাই ঘরের ভেতরে "
                 "ঝুঁকি আলাদা হতে পারে। শুধু নথিভুক্ত ভূমিধসের ৩ কিমির মধ্যের জায়গা দেখানো; ফাঁকা মানে "
                 "নিরাপদ নয়। বিস্তারিত অংশের Accuracy এই ম্যাপের জন্য মাপা হয়নি। লাল: বেশি। হলুদ: মাঝারি। "
                 "সবুজ: কম।",
    "reasons": "❓ কেন এই ঝুঁকি? সহজ ভাষায়",
    "describe": {
        "slope": ["⛰️ জমি প্রায় সমতল ({value:.0f}°)।",
                  "⛰️ জমির ঢাল হালকা থেকে মাঝারি ({value:.0f}°)।",
                  "⛰️ জমি খাড়া ({value:.0f}°)।"],
        "road_distance": ["🛣️ রাস্তা খুব কাছে (প্রায় {value:.0f} মি)।",
                          "🛣️ রাস্তা মোটামুটি কাছে (প্রায় {value:.0f} মি)।",
                          "🛣️ সবচেয়ে কাছের রাস্তাও দূরে (প্রায় {value:.0f} মি)।"],
        "ndvi": ["🌳 ১৯৯৯-২০০০ সালে এখানে গাছপালা খুব কম ছিল।",
                 "🌳 ১৯৯৯-২০০০ সালে এখানে গাছপালা মাঝারি ছিল।",
                 "🌳 ১৯৯৯-২০০০ সালে এখানে গাছপালা অনেক ছিল।"],
        "height_above_drainage": ["💧 কাছের ছড়া/নালা থেকে প্রায় {value:.0f} মি উঁচুতে।"]},
    "like_slide": "আমাদের সাধারণ ভূমিধস পয়েন্টের সাথে বেশি মিল।",
    "like_other": "সাধারণ অন্য পয়েন্টের সাথে বেশি মিল।",
    "reasons_note": "🔺 ভূমিধস পয়েন্টের মতো, 🔹 অন্য পয়েন্টের মতো। এটি জায়গাটির বর্ণনা। এটি কারণের প্রমাণ বা "
                    "মডেলের সঠিক যুক্তি নয়; মডেল আরও তথ্য ব্যবহার করে।",
    "code": "bn",
    "download": "📄 রিপোর্ট ডাউনলোড", "report_title": "ভূমিধস প্রবণতা রিপোর্ট",
    "download_hint": "ফাইলটি ব্রাউজারে খুলে প্রিন্ট করুন অথবা PDF হিসেবে সেভ করুন।",
    "report_date": "রিপোর্ট তৈরি", "print": "প্রিন্ট / PDF সেভ",
    "report_note": "বৃষ্টির মান জায়গাটি যাচাই করার সময়ের।",
    "help": "📞 জরুরি নম্বর (বাংলাদেশ)", "help_columns": ["নম্বর", "কাজ"],
    "contacts": {"emergency": "জাতীয় জরুরি সেবা: পুলিশ, ফায়ার সার্ভিস, অ্যাম্বুলেন্স",
                 "fire": "ফায়ার সার্ভিস ও সিভিল ডিফেন্স",
                 "warning": "আবহাওয়া ও দুর্যোগের আগাম বার্তা (রেকর্ড করা)",
                 "info": "সরকারি তথ্য সেবা"},
    "title": "ভূমিধস ঝুঁকি যাচাই",
    "subtitle": "চট্টগ্রামের পাহাড়ি এলাকার কোনো জায়গা ভূমিধসের জন্য কতটা ঝুঁকিপূর্ণ তা দেখুন, বৃষ্টির সতর্কতা ও নিরাপত্তার পরামর্শ পান।",
    "tabs": ["📍 জায়গা যাচাই", "🗺️ ঝুঁকি ম্যাপ", "ℹ️ বিস্তারিত"],
    "choose": "১. জায়গা বাছাই করুন",
    "hint": "নাম লিখে খুঁজুন, ম্যাপে ক্লিক করুন, উদাহরণ নিন অথবা সংখ্যা লিখুন।",
    "search": "জায়গার নাম", "search_hint": "যেমন: কাপ্তাই", "search_button": "খুঁজুন",
    "found": "খোঁজার ফলাফল", "pick": "একটি ফলাফল বাছুন",
    "not_found": "গবেষণা এলাকায় জায়গাটি পাওয়া যায়নি। অন্য বানানে খুঁজুন বা ম্যাপে ক্লিক করুন।",
    "search_failed": "এখন খোঁজা যাচ্ছে না। ম্যাপে ক্লিক করুন।",
    "examples": "উদাহরণ",
    "example_names": ["একটি উদাহরণ বাছুন", "উদাহরণ ১ (রাস্তার পাশে)", "উদাহরণ ২ (সমতল জমি)"],
    "lat": "অক্ষাংশ (Latitude)", "lon": "দ্রাঘিমাংশ (Longitude)", "check": "🔍 এই জায়গা যাচাই করুন",
    "result": "২. ফলাফল", "start": "👈 জায়গা বাছাই করে যাচাই বোতাম চাপুন।",
    "loading": "স্যাটেলাইট, রাস্তা ও বৃষ্টির তথ্য আনা হচ্ছে...",
    "failed": "তথ্য আনা যায়নি। ইন্টারনেট ও Earth Engine লগইন দেখুন।",
    "outside": "জায়গাটি গবেষণা এলাকার বাইরে।",
    "water": "💧 জায়গাটি পানি অথবা এর তথ্য নেই। স্থলভাগের কোনো জায়গা বাছুন।",
    "far": "জায়গাটি নিকটতম নথিভুক্ত ভূমিধস থেকে {km:.1f} কিমি দূরে। মডেল ৩ কিমির মধ্যে শেখানো, "
           "তাই এই ফলাফলের ওপর ভরসা করবেন না।",
    "susceptibility": "ভূমিধস প্রবণতা", "score": "মডেল স্কোর", "checked": "যাচাই করা জায়গা",
    "levels": {"High": "বেশি", "Medium": "মাঝারি", "Low": "কম"},
    "alert": {
        "High": ("উচ্চ সতর্কতা", "যেসব জায়গায় ভূমিধস হয়েছে, তাদের সাথে এই জায়গার অনেক মিল।",
                 ["ভারী বা টানা বৃষ্টিতে খাড়া ঢাল থেকে দূরে থাকুন",
                  "মাটিতে ফাটল, হেলে পড়া গাছ বা পাহাড় থেকে ঘোলা পানি দেখলে সাবধান হোন",
                  "স্থানীয় কর্তৃপক্ষের সতর্কবার্তা মানুন, বললে আগেই সরে যান"]),
        "Medium": ("সাবধান থাকুন", "ভূমিধস হওয়া জায়গার সাথে এই জায়গার কিছু মিল আছে।",
                   ["ভারী বৃষ্টিতে ঢাল ও রাস্তার কাটা পাহাড়ের কাছে সাবধান থাকুন",
                    "নালা পরিষ্কার রাখুন, পাহাড় কাটবেন না",
                    "আবহাওয়া ও সরকারি সতর্কবার্তা খেয়াল রাখুন"]),
        "Low": ("কম প্রবণতা", "ভূমিধস হওয়া জায়গার সাথে মিল কম। তবে ঝুঁকি শূন্য নয়।",
                ["ভারী বৃষ্টিতে সরকারি সতর্কবার্তা মানুন",
                 "নতুন পাহাড় কাটা বা নির্মাণে ঝুঁকি বদলাতে পারে"])},
    "why": "🔎 জায়গাটি সম্পর্কে",
    "why_note": "আমাদের ডেটার সাধারণ (মধ্যমা) মানের সাথে তুলনা। এটি মডেল স্কোরের সঠিক কারণ নয়।",
    "columns": ["বৈশিষ্ট্য", "এই জায়গা", "সাধারণ ভূমিধস পয়েন্ট", "সাধারণ অন্য পয়েন্ট"],
    "features": {"slope": "ঢাল (ডিগ্রি)", "road_distance": "রাস্তার দূরত্ব (মি)",
                 "ndvi": "১৯৯৯-২০০০ সালের সবুজ (NDVI)",
                 "height_above_drainage": "ছড়া/নালা থেকে উচ্চতা (মি)"},
    "rain": "🌧️ বৃষ্টির পূর্বাভাস (প্রোটোটাইপ)",
    "hours": {3: "৩ ঘণ্টায় সর্বোচ্চ", 24: "২৪ ঘণ্টায় সর্বোচ্চ", 72: "৩ দিনে সর্বোচ্চ"},
    "rain_alert": "ভারী বৃষ্টি: পূর্বাভাস ভূমিধস সতর্কতার মাত্রায় পৌঁছেছে। ঢাল থেকে দূরে থাকুন, "
                  "সরকারি সতর্কবার্তা মানুন।",
    "rain_high": "🚨 বেশি প্রবণতা এবং ভারী বৃষ্টি। গুরুত্ব দিন: স্থানীয় কর্তৃপক্ষের সাথে যোগাযোগ করুন "
                 "এবং সরে যেতে প্রস্তুত থাকুন।",
    "rain_ok": "পূর্বাভাস সতর্কতার মাত্রার নিচে। এর মানে জায়গাটি নিরাপদ, তা নয়।",
    "rain_note": "সতর্কতার মাত্রা: ৩ ঘণ্টায় ১০০ মিমি, ২৪ ঘণ্টায় ২০০ মিমি, ৭২ ঘণ্টায় ৩৫০ মিমি "
                 "(বাংলাদেশ ভূতাত্ত্বিক জরিপ অধিদপ্তর)। প্রোটোটাইপ: পূর্বাভাসে স্থানীয় ভারী বৃষ্টি ধরা "
                 "নাও পড়তে পারে। এটি সরকারি সতর্কবার্তা নয়। "
                 "[Weather data by Open-Meteo.com](https://open-meteo.com/)",
    "rain_failed": "এখন বৃষ্টির পূর্বাভাস পাওয়া যাচ্ছে না।",
    "daily": "প্রতিদিনের বৃষ্টি (মিমি), আগের ও পূর্বাভাস",
    "places": "টি জায়গা", "recorded": "{share:.0%} জায়গায় ভূমিধস নথিভুক্ত", "show": "কোন স্তর দেখাবেন",
    "one_level": "অন্তত একটি স্তর বাছুন।",
    "map_note": "লাল: বেশি। হলুদ: মাঝারি। সবুজ: কম। এগুলো গবেষণার পয়েন্ট, পুরো এলাকার ম্যাপ নয়। "
                "প্রতিটি পয়েন্ট এমন মডেল দিয়ে মাপা, যা সেই এলাকা দেখেনি।",
    "no_map": "ম্যাপের তথ্য বানাতে চালান: python select_model.py",
    "about": """
#### কীভাবে কাজ করে
1. আপনার বাছাই করা জায়গার তথ্য Google Earth Engine ও OpenStreetMap থেকে আনা হয়।
2. ভূ-প্রকৃতি, বৃষ্টি, স্যাটেলাইট, মাটি, নদী ও রাস্তার মান সংগ্রহ করা হয়।
3. Random Forest মডেল স্কোর দেয়: **কম**, **মাঝারি** বা **বেশি** (সীমা ৩৩% ও ৬৭%)।
4. আলাদাভাবে বৃষ্টির পূর্বাভাস সতর্কতার মাত্রার সাথে তুলনা করা হয়।

#### কতটা নির্ভুল
| নতুন এলাকায় পরীক্ষা | Accuracy | AUC |
|---|---|---|
| রাস্তার দূরত্বসহ | 79.9% | 0.882 |
| রাস্তার দূরত্ব ছাড়া | 73.1% | 0.810 |

#### মনে রাখুন
- ভূমিধস **কখন** হবে, স্কোর তা বলে না।
- ভূমিধসের তথ্য রাস্তার কাছে বেশি সংগ্রহ হয়ে থাকতে পারে, ফলে রাস্তার প্রভাব বেশি দেখাতে পারে।
- তথ্যসূত্র: Rabby ও Li ভূমিধস তালিকা (CC BY), Google Earth Engine, OpenStreetMap অবদানকারীরা,
  Open-Meteo.com।
""",
    "footer": "বিশ্ববিদ্যালয়ের প্রোটোটাইপ। শুধু এর ওপর ভরসা করে নিরাপত্তার সিদ্ধান্ত নেবেন না। "
              "দল: সাইমা আজিম ও কাজী এলিন সানজিদা।",
}

TEXT = {"English": EN, "বাংলা": BN}
