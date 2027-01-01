from sqlalchemy.orm import Session

from app.auth import hash_password
from app.config import settings
from app.models import Place, Report, ReportStatusHistory, Service, User


DEMO_SERVICES = [
    ("الاستعلام عن خدمات الأحوال المدنية", "خدمات مدنية"),
    ("خدمات المحليات والتراخيص", "إدارة محلية"),
    ("معلومات خدمات المرافق", "مرافق"),
    ("دليل الخدمات الصحية", "صحة"),
    ("دليل الخدمات التعليمية", "تعليم"),
    ("دليل الإسعاف والطوارئ العامة", "طوارئ وأمان"),
    ("معلومات النقل والمواصلات", "نقل ومواصلات"),
    ("دليل الخدمات السياحية للزائر", "سياحة وخدمات زائر"),
    ("المساعدات والخدمات الاجتماعية", "خدمات اجتماعية"),
    ("دليل المستشفيات والوحدات الصحية", "صحة"),
    ("خدمات الطرق والنظافة", "مرافق"),
]

OFFICIAL_SERVICE_DETAILS = {
    "الاستعلام عن خدمات الأحوال المدنية": {
        "description": (
            "دليل وزارة الداخلية يعرض خدمات الأحوال المدنية، ومنها بطاقة الرقم القومي ووثائق الميلاد "
            "والوفاة والزواج والطلاق والقيود العائلية والفردية. تفاصيل كل خدمة تُعرض في صفحة الخدمة الرسمية."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "وزارة الداخلية — دليل الخدمات",
        "contact": "",
        "working_hours": "",
        "official_source": "https://moi.gov.eg/home/directoryservices",
        "is_verified": True,
        "is_demo": False,
    },
    "خدمات المحليات والتراخيص": {
        "description": (
            "تغطي بوابة خدمات المحليات طلبات وتراخيص البناء والمحلات والإشغالات والمصاعد. تتيح متابعة "
            "الطلبات المقدمة عبر البوابة أو المراكز التكنولوجية، والاستعلام عن المستندات والرسوم والإجراءات، "
            "ومراجعة التراخيص والمخالفات وسداد المستحقات إلكترونيًا."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "بوابة خدمات المحليات",
        "contact": "",
        "working_hours": "",
        "official_source": "https://lgs.gov.eg/",
        "is_verified": True,
        "is_demo": False,
    },
    "معلومات خدمات المرافق": {
        "description": (
            "منصة الشركة القابضة لكهرباء مصر تجمع خدمات الكهرباء، ومنها الاستعلام عن الفواتير، ومتابعة "
            "الاستهلاك، وسداد الفواتير، وطلبات الصيانة والإبلاغ عن الأعطال. للاستفسارات، الخط الساخن 121 "
            "متاح على مدار الساعة."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "منصة الشركة القابضة لكهرباء مصر",
        "contact": "121 — الخط الساخن متاح على مدار الساعة",
        "working_hours": "الخط الساخن: على مدار الساعة",
        "official_source": "https://eservices.eehc.gov.eg/",
        "is_verified": True,
        "is_demo": False,
    },
    "دليل الخدمات الصحية": {
        "description": (
            "الموقع الرسمي لوزارة الصحة والسكان ينشر أخبار الوزارة وإعلاناتها وإرشاداتها الصحية. "
            "للاطلاع على أحدث ما تنشره الوزارة، افتح المصدر الرسمي أدناه."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "وزارة الصحة والسكان",
        "contact": "",
        "working_hours": "",
        "official_source": "https://www.mohp.gov.eg/",
        "is_verified": True,
        "is_demo": False,
    },
    "دليل الخدمات التعليمية": {
        "description": (
            "تضم بوابة وزارة التربية والتعليم منصات مدرستنا والمكتبة الإلكترونية والبث المباشر ومنصة "
            "تعلم معنا، إضافة إلى المنصة الإلكترونية للتدريب والتطوير المهني للمعلمين."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "وزارة التربية والتعليم والتعليم الفني",
        "contact": "",
        "working_hours": "",
        "official_source": "https://moe.gov.eg/ar/educationalplatform/",
        "is_verified": True,
        "is_demo": False,
    },
    "دليل الإسعاف والطوارئ العامة": {
        "description": (
            "للحالات التي تحتاج إسعافًا، اتصل برقم الإسعاف 123. ويعرض الموقع الرسمي لوزارة الصحة "
            "إعلاناتها ومعلوماتها الصحية؛ لا تستخدم نموذج البلاغات في هذه المنصة لطلب نجدة عاجلة."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "هيئة الإسعاف المصرية",
        "contact": "123 — الإسعاف",
        "working_hours": "حالات الإسعاف الطارئة: اتصل بالرقم 123",
        "official_source": "https://www.mohp.gov.eg/NewsDetails.aspx?subject_id=7957",
        "is_verified": True,
        "is_demo": False,
    },
    "معلومات النقل والمواصلات": {
        "description": (
            "لخدمات السكك الحديدية والإعلانات الرسمية، راجع موقع الهيئة القومية لسكك حديد مصر. "
            "لا يتضمن هذا الدليل جداول القطارات أو خطوط النقل المحلية ومواعيدها."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "الهيئة القومية لسكك حديد مصر",
        "contact": "",
        "working_hours": "",
        "official_source": "https://www.enr.gov.eg/Ar/",
        "is_verified": True,
        "is_demo": False,
    },
    "دليل الخدمات السياحية للزائر": {
        "description": (
            "بوابة السياحة المصرية تعرض معلومات عن مرسى مطروح وسيوة والساحل الشمالي والعلمين، "
            "ومنها الشواطئ والينابيع والبحيرات المالحة والمواقع الأثرية والأنشطة السياحية."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "بوابة السياحة المصرية",
        "contact": "",
        "working_hours": "",
        "official_source": "https://www.experienceegypt.eg/en/city/3/marsa-matrouh",
        "is_verified": True,
        "is_demo": False,
    },
    "المساعدات والخدمات الاجتماعية": {
        "description": (
            "تتيح وزارة التضامن الاجتماعي منصة رقمية لاستعراض خدماتها. كما توفر بوابة تكافل وكرامة "
            "الاستعلام وتلقي الشكاوى؛ الخط الساخن للبرنامج 19680، والخط العام للوزارة 16439."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "وزارة التضامن الاجتماعي",
        "contact": "16439 — الوزارة؛ 19680 — برنامج تكافل وكرامة",
        "working_hours": "",
        "official_source": "https://www.moss.gov.eg/الخدمات/للإستعلام-وتلقى-شكاوى-برنامج-تكافل-وكرامة/",
        "is_verified": True,
        "is_demo": False,
    },
    "دليل المستشفيات والوحدات الصحية": {
        "description": (
            "الموقع الرسمي لوزارة الصحة والسكان هو المرجع الحكومي للأخبار والإرشادات الصحية. "
            "تعرض صفحة المصدر ما تنشره الوزارة، بينما لا تتوفر في هذا الدليل بيانات تشغيلية تفصيلية "
            "عن أقسام مستشفيات مطروح أو مواعيدها."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "وزارة الصحة والسكان",
        "contact": "",
        "working_hours": "",
        "official_source": "https://www.mohp.gov.eg/",
        "is_verified": True,
        "is_demo": False,
    },
    "خدمات الطرق والنظافة": {
        "description": (
            "تختص بوابة خدمات المحليات بطلبات وتراخيص الأحياء والمدن، وتتيح معرفة مسار الطلب "
            "والمستندات والرسوم والإجراءات المنشورة لكل خدمة محلية. استخدمها للوصول إلى الجهة المحلية المختصة."
        ),
        "required_documents": [],
        "application_steps": [],
        "office": "بوابة خدمات المحليات",
        "contact": "",
        "working_hours": "",
        "official_source": "https://lgs.gov.eg/",
        "is_verified": True,
        "is_demo": False,
    },
}

LEGACY_SERVICE_DESCRIPTION = (
    "مدخل تجريبي لتنظيم معلومات هذه الفئة. لم تُتحقق تفاصيل "
    "الخدمة أو إجراءاتها من جهة حكومية."
)

LEGACY_PLACE_DESCRIPTIONS = {
    "عين كليوباترا": "عين مياه معروفة في سيوة ترتبط بالسياحة المحلية والاستحمام والاسترخاء في الواحة.",
    "شاطئ كليوباترا": "وجهة بحرية شهيرة قريبة من مرسى مطروح ترتبط في الذاكرة السياحية بالمملكة الفرعونية.",
    "واحة سيوة": "واحة صحراوية ذات طابع ثقافي وطبيعي مميز، وتعد وجهة للمسافرين المهتمين بالطبيعة والتراث والسكون.",
    "العلمين الجديدة والساحل الشمالي": "منطقة ساحلية تشتهر بالتطوير الحضري والمجمعات السياحية وتعتبر نقطة في رحلة الساحل الشمالي.",
}

LEGACY_PLACE_SOURCES = {
    "عين كليوباترا": "يلزم التحقق من جهة السياحة بواحة سيوة",
    "شاطئ كليوباترا": "يلزم التحقق من جهة السياحة المحلية",
    "واحة سيوة": "يلزم التحقق من جهة السياحة وساكني المنطقة",
    "العلمين الجديدة والساحل الشمالي": "يلزم التحقق من جهات السياحة والتنظيم المحلية",
}

PREVIOUS_OFFICIAL_SERVICE_DESCRIPTIONS = {
    "خدمات المحليات والتراخيص": (
        "تتيح بوابة خدمات المحليات متابعة الطلبات المقدمة عبر البوابة أو المراكز التكنولوجية، "
        "والاستعلام عن مستندات ورسوم وإجراءات الخدمات، والاطلاع على التراخيص السابقة وموقفها "
        "والمخالفات، وسداد المستحقات إلكترونيًا."
    ),
}

PREVIOUS_OFFICIAL_SERVICE_SOURCES = {
    "دليل الإسعاف والطوارئ العامة": "https://www.mohp.gov.eg/",
    "المساعدات والخدمات الاجتماعية": "https://www.moss.gov.eg/",
}

PREVIOUS_OFFICIAL_PLACE_DESCRIPTIONS = {
    "عين كليوباترا": "ينبوع في سيوة تذكره بوابة السياحة الرسمية ضمن الينابيع الشهيرة التي يمكن زيارتها.",
    "شاطئ كليوباترا": "شاطئ في مرسى مطروح تذكره بوابة السياحة الرسمية ضمن الشواطئ الكلاسيكية، وتصف مياهه بالفيروزية.",
    "واحة سيوة": (
        "واحة صحراوية تضم بحيرات ملحية وينابيع ساخنة ومواقع أثرية من العصرين البطلمي والروماني، "
        "وتشتهر بمزارع النخيل والزيتون والثقافة السيوية."
    ),
    "العلمين الجديدة والساحل الشمالي": (
        "الساحل الشمالي والعلمين وجهة صيفية على البحر المتوسط بشواطئ رملية ومياه فيروزية. "
        "وتذكر بوابة السياحة الرسمية أن كثيرًا من شواطئ الساحل خاصة ويقتصر دخولها على المقيمين "
        "أو نزلاء الفنادق أو المستأجرين."
    ),
}

INTERMEDIATE_OFFICIAL_PLACE_DESCRIPTIONS = {
    "عين كليوباترا": (
        "تذكر بوابة السياحة المصرية حمام كليوباترا ضمن أشهر ينابيع سيوة. وتورد أن ارتباطه بالملكة "
        "كليوباترا قصة متداولة؛ ولا تنشر الصفحة مواعيد الزيارة أو الرسوم."
    ),
}

DEMO_REPORTS = [
    {
        "tracking_number": "MTR-DEMO-001",
        "location_name": "مرسى مطروح",
        "category": "نظافة",
        "status": "under_review",
        "priority": "normal",
        "description": "عينة توضيحية غير حقيقية لاختبار سير متابعة البلاغ.",
    },
    {
        "tracking_number": "MTR-DEMO-002",
        "location_name": "العلمين",
        "category": "إنارة",
        "status": "in_progress",
        "priority": "high",
        "description": "عينة توضيحية غير حقيقية لاختبار لوحة المتابعة.",
    },
    {
        "tracking_number": "MTR-DEMO-003",
        "location_name": "سيوة",
        "category": "طرق",
        "status": "new",
        "priority": "normal",
        "description": "عينة توضيحية غير حقيقية لاختبار المؤشرات المجمعة.",
    },
]

DEMO_PLACES = [
    {
        "name": "مستشفى مطروح العام",
        "category": "مستشفيات",
        "location_name": "مرسى مطروح",
        "description": "منشأة صحية عامة مرجعية في مدينة مطروح؛ يلزم التأكد من الأقسام المتاحة والطوارئ والاتصال قبل الذهاب.",
        "highlights": ["خدمات عامة داخل المدينة", "جهة صحية رئيسية", "موقع ينتظر اعتماد العنوان من المصدر الرسمي"],
        "facilities": ["طوارئ وتعافي داخلي وأقسام تخصصية بحسب التوفر — يتطلب التحقق"],
        "best_time": "الحالات العاجلة تتجه للطوارئ فورًا، والاستفسارات براجع أرقام أمانة المنشأة",
        "official_source": "يلزم التحقق من وزارة الصحة أو الإدارة الصحية بمطروح",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.3505,
        "longitude": 27.2340,
    },
    {
        "name": "مستشفى العلمين العام",
        "category": "مستشفيات",
        "location_name": "العلمين",
        "description": "مستشفى عام يخدم منطقة العلمين والمناطق المحيطة؛ بيانات الأقسام والأرقام التشغيلية تحتاج اعتمادًا رسميًا.",
        "highlights": ["خدمة صحية عامة في العلمين", "خيار قريب لسكان المنطقة", "خدمات موسمية قد تتغير"],
        "facilities": ["أقسام الطوارئ والعلاج تنتظر التحقق من جهة المنشأة"],
        "best_time": "في حالة الطوارئ اتجه إلى أقرب قسم طوارئ معتمد",
        "official_source": "يلزم التحقق من وزارة الصحة أو نقطة الاستقبال الرسمية",
        "is_verified": False,
        "is_demo": True,
        "latitude": 30.8333,
        "longitude": 28.9540,
    },
    {
        "name": "مستشفى سيوة المركزي",
        "category": "مستشفيات",
        "location_name": "سيوة",
        "description": "منشأة صحية رئيسية لمنطقة سيوة والقرى المحيطة؛ يجب التأكد من التخصصات المتاحة قبل السفر.",
        "highlights": ["خدمة صحية داخل الواحة", "نقطة طبية في منطقة بعيدة", "مهم تأكيد خدمات الطوارئ قبل السفر"],
        "facilities": ["الأقسام والعناية والتنوير تحتاج التحقق المباشر"],
        "best_time": "للحالات المستعجلة اتصل بالطوارئ المحلية أولًا",
        "official_source": "يلزم التحقق من الإدارة الصحية أو الهيئة الوطنية",
        "is_verified": False,
        "is_demo": True,
        "latitude": 29.2032,
        "longitude": 25.5183,
    },
    {
        "name": "مستشفى براني المركزي",
        "category": "مستشفيات",
        "location_name": "سيدي براني",
        "description": "مستشفى مركزي يخدم مركز سيدي براني والمناطق المجاورة؛ الاسم والعنوان والأقسام الموسمية تحتاج تحققًا.",
        "highlights": ["خدمة صحية في المركز الغربي", "موقع عام مرجعي للمنطقة", "يلزم اعتماد رقم الاتصال والعنوان"],
        "facilities": ["تفاصيل الأقسام غير متاحة في الدليل."],
        "best_time": "تأكد من استقبال الطوارئ والإسعاف قبل السفر",
        "official_source": "يلزم التحقق من الإدارة الصحية",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.6110,
        "longitude": 25.9250,
    },
    {
        "name": "مستشفى السلوم المركزي",
        "category": "مستشفيات",
        "location_name": "السلوم",
        "description": "منشأة صحية عامة تخدم مركز السلوم والمناطق الحدودية القريبة؛ التفاصيل التشغيلية بحاجة لبيانات رسمية.",
        "highlights": ["خدمة صحية في أقصى غرب المحافظة", "جهة تلبي حاجة السكان والمسافرين", "يفضل التأكد من القدرة الاستيعابية"],
        "facilities": ["الأقسام والأدوية والمواعيد غير مثبتة في هذه النسخة"],
        "best_time": "يؤكد وقت استقبال الطوارئ من الجهة الصحية",
        "official_source": "يلزم التحقق من الإدارة الصحية بمحافظة مطروح",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.5650,
        "longitude": 25.1530,
    },
    {
        "name": "شاطئ الغرام",
        "category": "شواطئ",
        "location_name": "مرسى مطروح",
        "description": "وجهة ساحلية شهيرة في مرسى مطروح تشتهر بجمال البحر والمنطقة المحيطة بها.",
        "highlights": ["شاطئ معروف في نطاق المدينة", "مناسب للتنزه والتصوير", "المرافق موسمية"],
        "facilities": ["الإنقاذ والمواقف والمحلات تتغير بحسب الموسم"],
        "best_time": "الصيف نهارًا، والأحوال البحرية لها الأولوية",
        "official_source": "يلزم التحقق من جهة السياحة المحلية",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.3555,
        "longitude": 27.2400,
    },
    {
        "name": "شاطئ عيون موسى",
        "category": "شواطئ",
        "location_name": "مرسى مطروح",
        "description": "منطقة شاطئية معروفة حول مرسى مطروح تجمع البحر والطبيعة والسياحة المحلية.",
        "highlights": ["مياه طبيعية", "منطقة مناسبة للتجول والتنزه", "قريبة من معالم مطروح الساحلية"],
        "facilities": ["المرافق التجارية والإنقاذ تحتاج تأكيدًا موسميًا"],
        "best_time": "الصباح الباكر أو آخر النهار",
        "official_source": "يلزم التحقق من جهة السياحة المحلية",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.3800,
        "longitude": 27.1800,
    },
    {
        "name": "شاطئ سيدي عبد الرحمن",
        "category": "شواطئ",
        "location_name": "النجيلة",
        "description": "منطقة ساحلية واسعة في الساحل الشمالي الغربي تشتهر بالمصايف والمنتجعات والمشهد الممتد للبحر.",
        "highlights": ["ساحل مفتوح وواسع", "مراسي وشواطئ منتجعات بحسب المنطقة", "وجهة صيفية شهيرة"],
        "facilities": ["الخدمات تعتمد على المنتجع أو المنطقة المحيطة"],
        "best_time": "موسم الصيف مع متابعة أحوال البحر",
        "official_source": "يلزم التحقق من جهات السياحة والتنظيم",
        "is_verified": False,
        "is_demo": True,
        "latitude": 30.9700,
        "longitude": 28.7200,
    },
    {
        "name": "عين كليوباترا",
        "category": "واحات",
        "location_name": "سيوة",
        "description": (
            "تذكر بوابة السياحة الرسمية حمام كليوباترا ضمن أشهر ينابيع سيوة. وتورد أن ارتباطه بالملكة "
            "كليوباترا قصة متداولة؛ ولا تنشر الصفحة مواعيد الزيارة أو الرسوم."
        ),
        "highlights": ["من أشهر ينابيع سيوة بحسب بوابة السياحة المصرية", "يرتبط اسمه بقصة متداولة عن الملكة كليوباترا"],
        "facilities": [],
        "best_time": "",
        "official_source": "https://www.experienceegypt.eg/en/city/15/siwa-oasis",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "جبل الدكرور",
        "category": "ثقافة وأثر",
        "location_name": "سيوة",
        "description": "ارتفاع صخري معروف حول سيوة يرتبط بالتراث والمناسبات المحلية وبعض الممارسات الثقافية.",
        "highlights": ["إطلالة طبيعية", "دلالة ثقافية للمنطقة", "موقع للتجول والسفر الثقافي"],
        "facilities": ["المسارات والطقس والمناسبات تتطلب تحققًا قبل الزيارة"],
        "best_time": "في الطقس المعتدل خارج موجات الحرارة الشديدة",
        "official_source": "يلزم التحقق من جهة السياحة أو أهل سيوة",
        "is_verified": False,
        "is_demo": True,
        "latitude": 29.1840,
        "longitude": 25.5280,
    },
    {
        "name": "شاطئ عجيبة",
        "category": "شواطئ",
        "location_name": "مرسى مطروح",
        "description": "من أجمل الوجهات الساحلية المعروفة على امتداد مطروح، تتميز بمياهه الصافية وشكله الخلّابي على الساحل.",
        "highlights": ["منظر ساحلي مميز", "موقع مناسب للتصوير", "المياه الصافية"],
        "facilities": ["وسائل إنقاذ ومرافق الخدمات تختلف موسميًا", "يوصى بتأكيد سهولة الوصول والمرافق قبل الزيارة"],
        "best_time": "الصباح الباكر أو قبل الغروب مع مراعاة أحوال البحر",
        "official_source": "يلزم التحقق من جهة السياحة المحلية",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.3710,
        "longitude": 27.2010,
    },
    {
        "name": "شاطئ كليوباترا",
        "category": "شواطئ ومعالم",
        "location_name": "مرسى مطروح",
        "description": "شاطئ في مرسى مطروح تذكره بوابة السياحة الرسمية ضمن الشواطئ الكلاسيكية، وتصف مياهه بالفيروزية.",
        "highlights": ["شاطئ متوسطي كلاسيكي", "مياه فيروزية", "تذكره بوابة السياحة المصرية ضمن وجهات مرسى مطروح"],
        "facilities": [],
        "best_time": "تصف بوابة السياحة الصيف بأنه موسم زيارة مرسى مطروح؛ لا تذكر مواعيد يومية للشاطئ.",
        "official_source": "https://www.experienceegypt.eg/en/city/3/marsa-matrouh",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "متحف روميل",
        "category": "ثقافة وأثر",
        "location_name": "مرسى مطروح",
        "description": "موقع تاريخي تحت الأرض في مرتفع مطروح يرتبط بذكريات الحرب العالمية الثانية.",
        "highlights": ["طبيعة تاريخية عسكرية", "جزء من ذاكرة مطروح", "إطلالة قريبة على الساحل"],
        "facilities": ["المواعيد وتكلفة الزيارة يجب التأكد منها قبل الذهاب"],
        "best_time": "يرجح تحري موعد الزيارة الرسمي",
        "official_source": "يلزم التحقق من جهة الآثار أو المحافظة",
        "is_verified": False,
        "is_demo": True,
        "latitude": 31.3528,
        "longitude": 27.2360,
    },
    {
        "name": "واحة سيوة",
        "category": "واحات",
        "location_name": "سيوة",
        "description": (
            "واحة صحراوية تضم بحيرات ملحية وينابيع ساخنة ومواقع أثرية من العصرين البطلمي والروماني، "
            "وتشتهر بمزارع النخيل والزيتون والثقافة الأمازيغية السيوية. وتشير بوابة السياحة إلى امتداد "
            "بحر الرمال الأعظم جنوب البلدة وإلى الكثبان الرملية والينابيع."
        ),
        "highlights": ["بحيرات ملحية", "ينابيع ساخنة", "مواقع أثرية بطلمية ورومانية", "النخيل والزيتون", "ثقافة سيوية أمازيغية"],
        "facilities": [],
        "best_time": "",
        "official_source": "https://www.experienceegypt.eg/en/city/15/siwa-oasis",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "العلمين الجديدة والساحل الشمالي",
        "category": "مدن ومعالم",
        "location_name": "العلمين",
        "description": (
            "الساحل الشمالي والعلمين وجهة صيفية على البحر المتوسط بشواطئ رملية ومياه فيروزية. "
            "وتذكر بوابة السياحة المصرية أن كثيرًا من الشواطئ خاصة، وأن مدينة العلمين الجديدة تضم ممشى "
            "ساحليًا بطول 14 كم مفتوحًا للجمهور، إلى جانب مواقع ومتحف مرتبطين بمعارك الحرب العالمية الثانية."
        ),
        "highlights": ["شواطئ البحر المتوسط", "ممشى ساحلي بطول 14 كم مفتوح للجمهور بحسب المصدر", "متحف ومواقع مرتبطة بمعارك الحرب العالمية الثانية"],
        "facilities": [],
        "best_time": "الساحل الشمالي وجهة صيفية؛ وتصف بوابة السياحة العلمين الجديدة كوجهة تعمل على مدار العام.",
        "official_source": "https://www.experienceegypt.eg/en/city/20/north-coast-al-alamein",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "بئر واحد",
        "category": "واحات",
        "location_name": "سيوة",
        "description": (
            "تصف بوابة السياحة المصرية بئر واحد بأنه ينبوع كبريتي ساخن في الصحراء، وتذكر وجود بحيرة "
            "قريبة تتيح التبديل بين الماء الساخن والبارد. لا تنشر الصفحة مواعيد أو أسعارًا."
        ),
        "highlights": ["ينبوع كبريتي ساخن", "بحيرة قريبة للماء البارد بحسب المصدر"],
        "facilities": [],
        "best_time": "",
        "official_source": "https://www.experienceegypt.eg/en/city/15/siwa-oasis",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "البحيرات الملحية في سيوة",
        "category": "واحات",
        "location_name": "سيوة",
        "description": (
            "تصف بوابة السياحة المصرية بحيرات سيوة بأنها مالحة وذات مياه زرقاء صافية، وتذكرها ضمن "
            "المعالم الطبيعية في الواحة. لم تحدد الصفحة مواقع دخول أو أسعارًا أو خدمات لكل بحيرة."
        ),
        "highlights": ["بحيرات مالحة", "مناظر طبيعية في واحة سيوة"],
        "facilities": [],
        "best_time": "",
        "official_source": "https://www.experienceegypt.eg/en/city/15/siwa-oasis",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "بحر الرمال الأعظم",
        "category": "واحات",
        "location_name": "سيوة",
        "description": (
            "تقع منطقة بحر الرمال الأعظم جنوب واحة سيوة، وتصف بوابة السياحة المصرية كثبانها بأنها "
            "وجهة للمشي والتزلج على الرمال ومشاهدة الغروب. وتوصي البوابة بالرحلات الصحراوية عبر شركة سياحة مرخصة."
        ),
        "highlights": ["كثبان رملية واسعة", "مشاهدة الغروب من أعلى الكثبان", "الرحلات عبر شركة سياحة مرخصة بحسب المصدر"],
        "facilities": [],
        "best_time": "لم تحدد بوابة السياحة موسمًا بعينه؛ تحقق من أحوال الطقس والرحلات قبل التوجه للصحراء.",
        "official_source": "https://www.experienceegypt.eg/en/city/15/siwa-oasis",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "المية البيضاء",
        "category": "شواطئ",
        "location_name": "مرسى مطروح",
        "description": (
            "تذكر بوابة السياحة المصرية المية البيضاء ضمن التجارب الساحلية حول مرسى مطروح، وتصف مياهها "
            "بالضحلة، وتقترح استكشافها بقارب خاص. لا تنشر الصفحة أسعار القوارب أو نقاط الانطلاق."
        ),
        "highlights": ["مياه ضحلة بحسب المصدر", "تُستكشف بقارب خاص وفق بوابة السياحة المصرية"],
        "facilities": [],
        "best_time": "",
        "official_source": "https://www.experienceegypt.eg/en/city/3/marsa-matrouh",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "ممشى العلمين الجديدة",
        "category": "مدن ومعالم",
        "location_name": "العلمين",
        "description": (
            "تذكر بوابة السياحة المصرية ممشى ساحليًا بطول 14 كم مفتوحًا للجمهور في مدينة العلمين الجديدة، "
            "ضمن منطقة ترفيهية تضم متاجر ومطاعم وسينما. راجع المصدر لمعرفة آخر تحديثات التشغيل."
        ),
        "highlights": ["ممشى بطول 14 كم", "مفتوح للجمهور بحسب المصدر", "متاجر ومطاعم وسينما في المنطقة الترفيهية"],
        "facilities": [],
        "best_time": "وجهة ساحلية توصف بأنها تعمل على مدار العام؛ لا تذكر الصفحة ساعات تشغيل الممشى.",
        "official_source": "https://www.experienceegypt.eg/en/city/20/north-coast-al-alamein",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "متحف العلمين",
        "category": "ثقافة وأثر",
        "location_name": "العلمين",
        "description": (
            "تذكر بوابة السياحة المصرية وجود متحف ومواقع في العلمين مرتبطة بالمعركتين الرئيسيتين "
            "اللتين وقعتا هناك خلال الحرب العالمية الثانية. لم تذكر الصفحة ساعات الزيارة أو رسوم الدخول."
        ),
        "highlights": ["متحف مرتبط بتاريخ الحرب العالمية الثانية", "مواقع تاريخية في العلمين"],
        "facilities": [],
        "best_time": "",
        "official_source": "https://www.experienceegypt.eg/en/city/20/north-coast-al-alamein",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
    {
        "name": "أنشطة مائية في مرسى مطروح",
        "category": "شواطئ ومعالم",
        "location_name": "مرسى مطروح",
        "description": (
            "تذكر بوابة السياحة المصرية أنشطة مائية في مرسى مطروح، منها التزلج على الماء والإبحار "
            "والباراسيلينج وركوب الأمواج الشراعية وقوارب الموز. لا تسرد الصفحة أسعارًا أو جهات حجز."
        ),
        "highlights": ["التزلج على الماء", "الإبحار والباراسيلينج", "ركوب الأمواج الشراعية وقوارب الموز"],
        "facilities": [],
        "best_time": "تصف بوابة السياحة الصيف بأنه موسم زيارة مرسى مطروح؛ تحقق من توافر الأنشطة محليًا.",
        "official_source": "https://www.experienceegypt.eg/en/attraction-details/2621/get-active",
        "is_verified": True,
        "is_demo": False,
        "latitude": None,
        "longitude": None,
    },
]


def seed_database(db: Session) -> None:
    for place in DEMO_PLACES:
        existing = db.query(Place).filter(Place.name == place["name"]).first()
        if existing is None:
            db.add(Place(**place))
        elif (
            place["name"] in LEGACY_PLACE_DESCRIPTIONS
            and existing.is_demo
            and not existing.is_verified
            and existing.description == LEGACY_PLACE_DESCRIPTIONS[place["name"]]
            and existing.official_source == LEGACY_PLACE_SOURCES[place["name"]]
        ):
            for key, value in place.items():
                setattr(existing, key, value)
        elif (
            place["name"] in PREVIOUS_OFFICIAL_PLACE_DESCRIPTIONS
            and existing.is_verified
            and not existing.is_demo
            and existing.description == PREVIOUS_OFFICIAL_PLACE_DESCRIPTIONS[place["name"]]
            and existing.official_source == place["official_source"]
        ):
            for key, value in place.items():
                setattr(existing, key, value)
        elif (
            place["name"] in INTERMEDIATE_OFFICIAL_PLACE_DESCRIPTIONS
            and existing.is_verified
            and not existing.is_demo
            and existing.description == INTERMEDIATE_OFFICIAL_PLACE_DESCRIPTIONS[place["name"]]
            and existing.official_source == place["official_source"]
        ):
            for key, value in place.items():
                setattr(existing, key, value)
    for title, category in DEMO_SERVICES:
        existing = db.query(Service).filter(Service.title == title).first()
        official_details = OFFICIAL_SERVICE_DETAILS.get(title)
        if existing is None:
            details = official_details or {
                "description": LEGACY_SERVICE_DESCRIPTION,
                "required_documents": [],
                "application_steps": [],
                "office": "غير متاح — يلزم التحقق من مصدر رسمي",
                "contact": "",
                "working_hours": "",
                "official_source": "",
                "is_verified": False,
                "is_demo": True,
            }
            db.add(
                Service(
                    title=title,
                    category=category,
                    **details,
                )
            )
        elif (
            official_details
            and (
                (
                    existing.is_demo
                    and not existing.is_verified
                    and existing.description == LEGACY_SERVICE_DESCRIPTION
                    and existing.office == "غير متاح — يلزم التحقق من مصدر رسمي"
                    and not existing.official_source
                )
                or (
                    title in PREVIOUS_OFFICIAL_SERVICE_DESCRIPTIONS
                    and existing.is_verified
                    and not existing.is_demo
                    and existing.description == PREVIOUS_OFFICIAL_SERVICE_DESCRIPTIONS[title]
                    and existing.official_source == official_details["official_source"]
                )
                or (
                    title in PREVIOUS_OFFICIAL_SERVICE_SOURCES
                    and existing.is_verified
                    and not existing.is_demo
                    and existing.description == official_details["description"]
                    and existing.office == official_details["office"]
                    and existing.contact == official_details["contact"]
                    and existing.official_source == PREVIOUS_OFFICIAL_SERVICE_SOURCES[title]
                )
            )
        ):
            for key, value in official_details.items():
                setattr(existing, key, value)
    if db.query(Report).count() == 0:
        for sample in DEMO_REPORTS:
            report = Report(**sample, is_demo=True)
            report.history.append(
                ReportStatusHistory(
                    status=sample["status"],
                    note="سجل تجريبي للعرض — ليس بلاغًا حقيقيًا",
                    changed_by="demo",
                )
            )
            db.add(report)
    if settings.admin_username and settings.admin_password:
        admin = db.query(User).filter(User.username == settings.admin_username).first()
        if admin is None:
            db.add(
                User(
                    username=settings.admin_username,
                    password_hash=hash_password(settings.admin_password),
                    role="admin",
                )
            )
    db.commit()
