(function (root) {
  'use strict';
  const OStat = root.OStat = root.OStat || {};

  // Hebrew source string -> English. Keys are the exact trimmed text as it
  // reaches the DOM, so anything a module renders is covered without the module
  // itself knowing about languages.
  const en = {
    // Accounting and tax tools.
    'אוסטריה': 'Austria',
    'אוסטרליה': 'Australia',
    'איטליה': 'Italy',
    'איסלנד': 'Iceland',
    'אירלנד': 'Ireland',
    'אנגולה': 'Angola',
    'בלגיה': 'Belgium',
    'גרמניה': 'Germany',
    'דובאי': 'Dubai',
    'דנמרק': 'Denmark',
    'הולנד': 'Netherlands',
    'הונג קונג': 'Hong Kong',
    'אנגליה/בריטניה': 'England/United Kingdom',
    'טיוואן': 'Taiwan',
    'יוון': 'Greece',
    'יפן': 'Japan',
    'לוקסמבורג': 'Luxembourg',
    'נורווגיה': 'Norway',
    'ספרד': 'Spain',
    'עומאן': 'Oman',
    'פינלנד': 'Finland',
    'צרפת': 'France',
    'קטאר': 'Qatar',
    'קוריאה': 'Korea',
    'קמרון': 'Cameroon',
    'קנדה': 'Canada',
    'שבדיה': 'Sweden',
    'שוויץ': 'Switzerland',
    'טיסה': 'Flight',
    'ביטוח': 'Insurance',
    'לינה — 7 הלילות הראשונים': 'Lodging — first 7 nights',
    'לינה — לילות 8–90': 'Lodging — nights 8–90',
    'אש״ל': 'Per diem',
    'השכרת רכב': 'Car rental',
    'תחבורה ציבורית': 'Public transport',
    'טלפון': 'Telephone',
    'מתנות': 'Gifts',
    'אירוח תושב חוץ': 'Hosting a foreign resident',
    'אחרות': 'Other expenses',
    'כלים חשבונאות ומיסוי': 'Accounting & Tax Tools',
    'חשבונאות ומיסוי': 'Accounting & Tax',
    'דו״ח נסיעה לחו״ל': 'Foreign Travel Report',
    'כלים לחישוב הוצאות לפי תקרות שנת המס, עם דוח להורדה באקסל, PDF ו־Word.': 'Calculate expenses against tax-year caps, with a report available in Excel, PDF and Word.',
    'חישוב הוצאות נסיעה לחו״ל לחברה או לעצמאי מול תקרות ההכרה לשנת המס שנבחרה.': 'Calculate foreign-travel expenses for a company or self-employed business against the deduction caps for the selected tax year.',
    'לכל כלי החשבונאות והמיסוי': 'All accounting and tax tools',
    'פרטי הדוח': 'Report details',
    'שנת מס': 'Tax year',
    'שם החברה/העסק (אופציונלי)': 'Company/business name (optional)',
    'כרטיס בהנהלת החשבונות (אופציונלי)': 'Ledger account (optional)',
    'מטרת הנסיעה (אופציונלי)': 'Purpose of travel (optional)',
    'יעד ותאריכים': 'Destination and dates',
    'יעד': 'Destination',
    'מדינה אחרת': 'Other country',
    'שם המדינה (אופציונלי)': 'Country name (optional)',
    'תאריכי הנסיעה (חובה)': 'Travel dates (required)',
    'תאריך יציאה': 'Departure date',
    'תאריך חזרה': 'Return date',
    'ימים עסקיים': 'Business days',
    'מספר שלם בין 1 לסך ימי הנסיעה. לילות הלינה שווים לימים העסקיים, או לימי הלינה במצב אש״ל חלקי.': 'An integer from 1 to the total travel days. Lodging nights equal business days, or lodging days when the partial per-diem option is selected.',
    'נוסעים': 'Travellers',
    'נוסע': 'Traveller',
    'שם': 'Name',
    'תפקיד': 'Role',
    'שם הנוסע (אופציונלי)': 'Traveller name (optional)',
    'תפקיד (אופציונלי)': 'Role (optional)',
    'הסר נוסע': 'Remove traveller',
    'הוסף נוסע': 'Add traveller',
    'השערים נקבעים אוטומטית לפי תאריך היציאה, לפי השער האחרון שפורסם עד לתאריך זה. אין אפשרות לערוך אותם.': 'Rates are set automatically using the latest published rate on or before departure. They cannot be edited.',
    'הוצאות': 'Expenses',
    'חלק מהימים עם לינה בתשלום וחלק לא': 'Some days include paid lodging and some do not',
    'כמה ימים נדרשת לינה מתוך הימים העסקיים': 'Business days for which lodging is claimed',
    'תיאור הוצאות אחרות (אופציונלי)': 'Other expense description (optional)',
    'חישוב הוצאות הנסיעה': 'Travel expense calculation',
    'תוצאות הדוח': 'Report results',
    'הוצאה': 'Expense',
    'סכום במט״ח': 'Foreign currency amount',
    'סכום בש״ח': 'Amount in ILS',
    'תקרה בש״ח': 'Cap in ILS',
    'הוצאה מוכרת': 'Deductible expense',
    'סכום לתיאום': 'Amount to adjust',
    'הסבר': 'Explanation',
    'ייצוא ל־Word': 'Export to Word',
    'לינה — כל הלילות (מעל 90 לילות)': 'Lodging — all nights (over 90 nights)',
    'מוכר במלואו לפי קבלות, ללא תקרה.': 'Fully deductible against receipts, without a cap.',
    'לא הוזן סכום.': 'No amount entered.',
    'יש לבחור שנת מס מהרשימה.': 'Select a tax year from the list.',
    'יש להזין תאריך יציאה תקין.': 'Enter a valid departure date.',
    'יש להזין תאריך חזרה תקין.': 'Enter a valid return date.',
    'תאריך החזרה חייב להיות בתאריך היציאה או אחריו.': 'The return date must be on or after departure.',
    'מספר ימי הלינה חייב להיות מספר שלם וחיובי.': 'Lodging days must be a positive integer.',
    'יש יום עסקי אחד בלבד, ולכן אי אפשר לחלק אותו לימים עם לינה ובלי לינה. יש לבטל את הסימון בתיבה או להגדיל את מספר הימים העסקיים.': 'There is only one business day, so it cannot be split into days with and without lodging. Clear the checkbox or increase the number of business days.',
    'נדרש נוסע אחד לפחות.': 'At least one traveller is required.',
    'שקל חדש (ILS): 1 ₪ ליחידה.': 'Israeli shekel (ILS): ILS 1 per unit.',
    'סה״כ סכום שולם (בש״ח)': 'Total paid (ILS)',
    'סה״כ הוצאה מוכרת': 'Total deductible expense',
    'סה״כ סכום לתיאום': 'Total amount to adjust',
    'פרטי הנסיעה': 'Trip details',
    'חישוב ההוצאות': 'Expense calculation',
    'סה״כ ימים': 'Total days',
    'לילות לינה': 'Lodging nights',
    'מספר נוסעים': 'Number of travellers',
    'הערות': 'Notes',
    'עם הוצאות לינה': 'with lodging expenses',
    'בלי הוצאות לינה': 'without lodging expenses',
    ' (כולל תוספת 25%)': ' (including 25% uplift)',
    'הכלי מסייע בחישוב משוער של הוצאות נסיעה לחו״ל לפי התקרות והכללים שבטפסי הדיווח לשנות המס, ואינו מהווה ייעוץ מס, חשבונאי או משפטי. בחלק מהשנים תקרה אחת או יותר נגזרה בחישוב ואינה מופיעה במפורש במקור, והדבר מסומן בדוח. לפני מילוי הדוח ואחריו, ובכל מקרה לפני הגשה או הכרה בהוצאה, יש להיוועץ ברואה חשבון או ביועץ מס מוסמך ולאמת מולו את הנתונים, התקרות ותוצאות החישוב. האחריות לנתונים שהוזנו ולשימוש בתוצאות היא של המשתמש.': 'This tool helps estimate foreign-travel expenses using the caps and rules in the reporting forms for each tax year. It is not tax, accounting or legal advice. In some years one or more caps were derived by calculation rather than stated explicitly in the source, and this is flagged in the report. Before and after completing the report, and in any case before filing or claiming an expense, consult a licensed accountant or tax adviser and verify the data, the caps and the calculation results with them. The user is responsible for the data entered and for how the results are used.',
    'אינו ייעוץ מס. יש לאמת את הנתונים, התקרות והתוצאות מול רואה חשבון או יועץ מס מוסמך לפני המילוי ואחריו.': 'Not tax advice. Verify the data, caps and results with a licensed accountant or tax adviser before and after completing this report.',
    'שימו לב: במחלקה ראשונה מוכר רק עד מחיר מחלקת עסקים באותה טיסה; הכלי אינו מגביל זאת.': 'Please note: first-class fares are deductible only up to the business-class fare on the same flight; this tool does not enforce that limit.',
    'אם הנסיעה הייתה במטבע שאינו אחד מהמטבעות הנתמכים באתר, יש להזין את הסכומים בש״ח לאחר המרה.': 'If the trip used a currency not supported by the site, enter the amounts in ILS after conversion.',
    'בשנת 2018 המקסימום ללילות 8–90 (208.5 דולר) נגזר כ־75% מתקרת 7 הלילות הראשונים, במקום 200 דולר שמופיע בטופס. רשימת המדינות עם תוספת 25% לקוחה מטופס 2019, כי בטופס 2018 אין רשימה.': 'For 2018, the maximum for nights 8–90 (USD 208.5) was derived as 75% of the first-7-night cap, instead of USD 200 shown in the form. The list of countries receiving a 25% uplift comes from the 2019 form, as the 2018 form has no list.',
    'בשנת 2020 המקסימום ללילות 8–90 (216.75 דולר) נגזר כ־75% מתקרת 7 הלילות הראשונים, ואין לשנה זו טופס מילולי.': 'For 2020, the maximum for nights 8–90 (USD 216.75) was derived as 75% of the first-7-night cap; there is no narrative form for this year.',
    'בשנת 2021 התקרות נלקחו מטקסט ההסבר בתבנית האקסל, ואין לשנה זו טופס מילולי.': 'For 2021, the caps were taken from the explanatory text in the Excel template; there is no narrative form for this year.',
    'בשנת 2024 המקסימום ללילות 8–90 (259.5 דולר) נגזר כ־75% מתקרת 7 הלילות הראשונים, במקום 346 דולר שמופיע בטופס.': 'For 2024, the maximum for nights 8–90 (USD 259.5) was derived as 75% of the first-7-night cap, instead of USD 346 shown in the form.',
    'בשנת 2025 תקרת 7 הלילות הראשונים למדינה רגילה (355 דולר) נגזרה מהערך 443.75 דולר שבטופס, שהוא הערך הכולל תוספת 25%.': 'For 2025, the first-7-night cap for an ordinary country (USD 355) was derived from USD 443.75 in the form, which includes the 25% uplift.',
    'חינוך ילדים': 'Children’s education',
    'מספר ילדים מתחת לגיל 18 בשנת המס': 'Number of children under 18 in the tax year',
    'תקרה מותרת:': 'Allowed cap:',
    'תקרה מותרת (מקסימום אפשרי):': 'Allowed cap (maximum possible):',
    'מוכר במלואו': 'Fully deductible',
    'הערה על מחלקה ראשונה': 'Note on first class',
    'יש להזין תאריכים לחישוב התקרה.': 'Enter the dates to calculate the cap.',
    'התקרה תחושב לאחר תיקון השגיאה בטופס.': 'The cap will be calculated after the error in the form is corrected.',
    'בשל נסיעה של מעל 90 לילות יש להזין את הלינה בשורה אחת.': 'Because the trip is over 90 nights, enter the lodging in a single row.',
    'הסכומים שהוזנו בשורות “לינה — 7 הלילות הראשונים” ו־“לינה — לילות 8–90” נשמרו, אך אינם נכללים בחישוב בנסיעה של מעל 90 לילות.': 'The amounts entered in the “Lodging — first 7 nights” and “Lodging — nights 8–90” rows were kept, but are not included in the calculation for a trip of over 90 nights.',
    'הסכום שהוזן בשורה “לינה — כל הלילות (מעל 90 לילות)” נשמר, אך אינו נכלל בחישוב בנסיעה של עד 90 לילות.': 'The amount entered in the “Lodging — all nights (over 90 nights)” row was kept, but is not included in the calculation for a trip of up to 90 nights.',
    'חינוך ילדים מחושב רק בנסיעה העולה על 10 חודשים, כלומר ימי הנסיעה × 12 ÷ 365 גדול מ־10 (305 ימים לפחות).': 'Children’s education is calculated only on a trip of over 10 months, that is, trip days × 12 ÷ 365 is greater than 10 (at least 305 days).',
    'הסכום שהוזן בשורה “חינוך ילדים” נשמר, אך אינו נכלל בחישוב, כי הנסיעה אינה עולה על 10 חודשים.': 'The amount entered in the “Children’s education” row was kept, but is not included in the calculation, because the trip does not exceed 10 months.',
    'מספר הילדים חייב להיות מספר שלם שאינו שלילי.': 'The number of children must be a whole number that is not negative.',
    'חינוך ילדים: לפי תקנה 2(2)(ז) לתקנות מס הכנסה (ניכוי הוצאות מסויימות), התשל״ב־1972, בשהייה רצופה בחו״ל מעל 10 חודשים מוכרות הוצאות חינוך ילדים שטרם מלאו להם 18 בשנת המס, עד הסכום לילד לחודש. הנציב רשאי להתיר עודף; הכלי מגביל לסכום שבתקנה.': 'Children’s education: under regulation 2(2)(g) of the Income Tax (Deduction of Certain Expenses) Regulations, 5732-1972, on a continuous stay abroad of over 10 months, education expenses are recognised for children who have not yet turned 18 in the tax year, up to the amount per child per month. The Commissioner may allow the excess; the tool limits the cap to the amount in the regulation.',

    // --- Power Query exports -----------------------------------------------
    'קודים לייצוא (Power Query)': 'Export code (Power Query)',
    'בוחרים סדרה אחת או יותר וטווח תאריכים, ומעתיקים קוד מוכן להדבקה בעורך המתקדם של Power Query באקסל. כמה סדרות יחד יוצאות בטבלה אחת: שורה לכל חודש אם אחת מהן היא מדד, ושורה לכל תאריך אם לא.': 'Choose one or more series and a date range, then copy code into the Power Query Advanced Editor in Excel. Several series come out as one table: one row per month if one of them is an index, otherwise one row per date.',
    'מדד המחירים לצרכן (משורשר)': 'Consumer price index (chained)',
    'שערי חליפין יציגים': 'Representative exchange rates',
    'טווח תאריכים': 'Date range',
    'תאריך התחלה': 'Start date',
    'תאריך סיום': 'End date',
    'להוסיף שורת ממוצע בסוף הטבלה': 'Add an average row at the end of the table',
    'העתקת הקוד': 'Copy code',
    'קוד לדוגמה': 'Sample code',
    'נותרו 20 תווים או פחות.': 'Twenty characters or fewer left.',
    'הגעת למגבלה של 300 התווים.': 'You have reached the 300-character limit.',
    'הסבר שלב-אחר-שלב איך מדביקים את הקוד באקסל נמצא בעמוד': 'For step-by-step instructions on pasting the code into Excel, see',
    'יש לבחור תאריך התחלה ותאריך סיום.': 'Choose a start date and an end date.',
    'תאריך ההתחלה חייב להיות לפני תאריך הסיום.': 'The start date must be before the end date.',
    'בחלון ״בחר מקור נתונים״ (Choose data source) בוחרים ״שאילתה ריקה״ (Blank Query).': 'In Choose data source, select Blank Query.',
    'בעורך Power Query לוחצים על ״עורך מתקדם״ (Advanced Editor), מוחקים את כל מה שכתוב שם, מדביקים במקומו קוד מתוך': 'In Power Query, click Advanced Editor, delete all existing content, and paste code from',
    ', ולוחצים אישור/הבא.': ', then click OK/Next.',
    'אם מופיעה הודעה כתומה ״לא היתה אפשרות להעריך שאילתה זו עקב אישורים לא חוקיים או חסרים״ — לוחצים על ״קבע תצורה של חיבור״ (Configure connection), בוחרים ״אנונימי״ (Anonymous) ומתחברים.': 'If an orange warning says the query could not be evaluated because of invalid or missing credentials, click Configure connection, choose Anonymous access, and connect.',
    'הטבלה מופיעה בתצוגה המקדימה של העורך. לוחצים על ״סגור וטען״ (Close & Load) כדי לטעון אותה לגיליון.': 'The table appears in the editor preview. Click Close & Load to load it into the worksheet.',
    'אקסל למק בעברית: חלון ״בחר מקור נתונים״ (Choose data source) והכרטיס הנבחר ״שאילתה ריקה״ (Blank Query).': 'Excel for Mac in Hebrew: Choose data source and the selected Blank Query card.',
    'אקסל למק בעברית: הודעת האישורים והכפתור ״קבע תצורה של חיבור״.': 'Excel for Mac in Hebrew: the credentials warning and Configure connection button.',
    'אקסל למק בעברית: הטבלה בעורך Power Query והכפתור ״סגור וטען״.': 'Excel for Mac in Hebrew: the table in Power Query and the Close & Load button.',
    'בחר מקור נתונים': 'Choose data source',
    'שאילתה ריקה': 'Blank Query',
    'טקסט/CSV': 'Text/CSV',
    'עורך מתקדם': 'Advanced Editor',
    'קבע תצורה של חיבור': 'Configure connection',
    'אישורים לא חוקיים או חסרים': 'Invalid or missing credentials',
    'סגור וטען': 'Close & Load',

    'לעדכון הנתונים עוברים ללשונית Data / ״נתונים״ ולוחצים על ״רענן את הכל״ (Refresh All).': 'To update the data, open the Data tab and click Refresh All.',
    'אקסל למק בעברית: לשונית נתונים והכפתור ״רענן את הכל״ (Refresh All).': 'Excel for Mac in Hebrew: the Data tab and Refresh All button.',
    'הקוד שלהלן הוא דוגמה מוכנה לריבית בנק ישראל לטווח 2022-12-01 עד 2025-12-31.': 'The code below is a ready-made Bank of Israel interest rate example for 2022-12-01 to 2025-12-31.',
    'בעמוד ״קודים לייצוא (Power Query)״ אפשר לבחור כל סדרה, טווח תאריכים והשוואה שהאתר מציע, להוסיף שורת ממוצע לפי הצורך ולקבל קוד M מוכן להעתקה למקרה שלכם.': 'On the Export code (Power Query) page, choose any series, date range, and comparison the site offers, optionally add an average row, and get copy-ready M code for your own case.',

    'כל האתר דורש JavaScript — לטעינת הנתונים ולמעבר בין העמודים. כדי להשתמש בו יש להפעיל JavaScript בדפדפן.': 'The whole site needs JavaScript — to load the data and to move between pages. To use it, turn on JavaScript in your browser.',

    // --- chrome -----------------------------------------------------------
    'oStat — נתונים בזריזות - ישראל': 'oStat — Israeli economic data, fast',
    'נתונים בזריזות - ישראל': 'Israeli economic data, fast',
    'תמונת מצב עדכנית': 'Current snapshot',
    'מדד המחירים לצרכן, ריבית בנק ישראל וכלי הצמדה — על בסיס מקורות רשמיים.':
      'The consumer price index, the Bank of Israel rate and linkage tools — from official sources.',
    'ניווט ראשי': 'Main navigation',
    'דף הבית': 'Home',
    'oStat — דף הבית': 'oStat — home',
    'מדריכים': 'Guides',
    'כלים': 'Tools',
    'מידע': 'Information',
    'נתונים ממקורות רשמיים': 'Data from official sources',
    '· גרסה': '· version',
    'דילוג לתוכן המרכזי': 'Skip to main content',

    // --- dashboard cards ---------------------------------------------------
    'נתונים מרכזיים': 'Headline figures',
    'מדד המחירים לצרכן': 'Consumer price index',
    'טוען נתונים…': 'Loading data…',
    'שינוי שנתי': 'Year over year',
    'שינוי חודשי': 'Month over month',
    'פרסום המדד הבא:': 'Next index publication:',
    'התאריך משוער; הלמ״ס דוחה פרסום שחל בסוף שבוע או בחג ליום החול הבא':
      'The date is estimated; the CBS postpones a publication that falls on a weekend or holiday to the next weekday',
    'ריבית בנק ישראל': 'Bank of Israel rate',
    'ריבית נוכחית': 'Current rate',
    'ריבית פריים': 'Prime rate',
    'החלטת הריבית הבאה:': 'Next rate decision:',
    'המועד עשוי להשתנות בהתאם להודעות בנק ישראל': 'The date may change based on Bank of Israel announcements',
    'שערי חליפין נבחרים': 'Selected exchange rates',
    'דולר / שקל': 'USD / ILS',
    'אירו / שקל': 'EUR / ILS',
    'עדכני ל־': 'As at ',
    'מעודכן לסוף יום המסחר האחרון': 'As at the close of the last trading day',
    'אינה ידועה': 'not known',

    // --- exchange-rate table ----------------------------------------------
    'שערי חליפין': 'Exchange rates',
    'תקלה בטעינת נתונים': 'Data loading problem',
    'טווח התרשים עודכן': 'Chart range updated',
    'הקוד עודכן': 'Code updated',
    'הטבלה עודכנה': 'Table updated',
    'השלבים עודכנו לפי הבחירה': 'The steps were updated to match your choice',
    'חלק מהנתונים לא נטענו, ולכן ייתכן שחלק מהכלים לא יפעלו. אפשר לרענן את הדף ולנסות שוב.': 'Some of the data did not load, so some of the tools may not work. You can refresh the page and try again.',
    'נתונים שלא נטענו:': 'Data that did not load:',
    'תקלה בטעינת האתר': 'Site loading problem',
    'אירעה שגיאה בעיבוד הנתונים. אפשר לרענן את הדף ולנסות שוב.': 'An error occurred while processing the data. You can refresh the page and try again.',
    'מטבעות נבחרים מול השקל': 'Selected currencies against the shekel',
    'טוען שערי חליפין…': 'Loading exchange rates…',
    'מטבע': 'Currency',
    'שער עדכני': 'Latest rate',
    'שערים יציגים של בנק ישראל מול השקל החדש. שער סוף שנה הוא השער האחרון שפורסם באותה שנה, והממוצע הוא ממוצע כל השערים שפורסמו בה. ×100 מציין ציטוט ל־100 יחידות מטבע.':
      'Bank of Israel representative rates against the new shekel. The year-end rate is the last rate published that year, and the average covers every rate published in it. ×100 marks a quote per 100 units of the currency.',
    'שערי חליפין נבחרים מול השקל, לפי מטבע': 'Selected exchange rates against the shekel, by currency',

    // --- chart --------------------------------------------------------------
    'בחירת חודש בתרשים': 'Select a month in the chart',
    'לא נבחר חודש.': 'No month selected.',
    'סיכום הנתונים בטווח שנבחר:': 'Data summary for the selected range:',
    'ציר שמאלי': 'left axis',
    'ציר ימני': 'right axis',
    'ערך ראשון': 'first value',
    'ערך אחרון': 'last value',
    'ערך נמוך ביותר': 'lowest value',
    'ערך גבוה ביותר': 'highest value',
    'אין נתונים בטווח שנבחר': 'no data in the selected range',
    'פרטי החישוב': 'Calculation details',
    'מגמה היסטורית': 'Historical trend',
    'המדד המשורשר לאורך זמן': 'The chained index over time',
    'תרשים מדד המחירים לצרכן ומדד תשומות הבנייה למגורים, משורשרים': 'Consumer price index and residential construction inputs index chart, chained',
    'התרשים מציג את מגמת מדד המחירים לצרכן ומדד תשומות הבנייה למגורים, משורשרים, לאורך הטווח שנבחר.':
      'The chart shows the trend of the chained consumer price index and residential construction inputs index over the selected range.',
    'לצפייה בנתונים כטבלה': 'View as a table',
    'משנה': 'From year',
    'עד': 'to',
    'טוען תרשים…': 'Loading chart…',
    'מדד משורשר': 'Chained index',
    'שנת ההתחלה חייבת להיות מוקדמת משנת הסיום.': 'The start year must come before the end year.',
    'ספריית התרשים אינה זמינה. יתר הכלים ממשיכים לפעול.':
      'The chart library is unavailable. Everything else keeps working.',
    'אירועים המסומנים בתרשים:': 'Events marked on the chart:',
    'משבר הסאב־פריים': 'Subprime crisis',
    'קורונה': 'Covid',
    '7 באוקטובר': '7 October',
    'מלחמת איראן הראשונה': 'First Iran war',
    'מלחמת איראן השנייה': 'Second Iran war',
    'סדרות בתרשים': 'Series in the chart',
    'ניווט בתרשים במקלדת: חץ ימינה עובר לחודש מאוחר יותר וחץ שמאלה לחודש מוקדם יותר, Page Down ו־Page Up קופצים שנה קדימה או אחורה, Home ו־End עוברים לחודש הראשון או האחרון בטווח, ו־Escape מנקה את הבחירה. החודש והערכים מוקראים אחרי כל מעבר.': 'Keyboard navigation in the chart: the right arrow moves to a later month and the left arrow to an earlier one, Page Down and Page Up jump a year forward or back, Home and End go to the first or last month in the range, and Escape clears the selection. The month and its values are read out after each move.',

    // --- dashboard calculator ----------------------------------------------
    'מחשבון': 'Calculator',
    'הצמדה למדד והמרת מטבע': 'Index linkage and currency conversion',
    'טוען מחשבון…': 'Loading calculator…',
    'סוג החישוב': 'Calculation',
    'הצמדה למדד': 'Index linkage',
    'המרת מטבע': 'Currency conversion',
    'סכום בשקלים': 'Amount in shekels',
    'סוג המדד': 'Index',
    'מדד ידוע': 'Known index',
    'מדד בגין': 'Index for the month',
    'חודש בסיס': 'Base month',
    'חודש התחלה': 'Start month',
    'חודש סיום': 'End month',
    'שנה': 'Year',
    'חודש': 'Month',
    'חודש יעד': 'Target month',
    'המרה': 'Conversion',
    'ממטבע': 'From',
    'למטבע': 'To',
    'לפי השער ליום': 'Rate as at',
    'סכום מוצמד': 'Linked amount',
    'הפרש': 'Difference',
    'סכום מומר': 'Converted amount',
    'סכום ממומר': 'Converted amount',
    'שער ההמרה': 'Rate used',
    'סכום': 'Amount',
    'התוצאה מיועדת להמחשה בלבד. לפני שימוש כספי או משפטי יש לאמת את הנתונים ואת שיטת החישוב.':
      'The result is for illustration only. Before financial or legal use, verify the data and the calculation method.',

    // --- tools index --------------------------------------------------------
    'כלי חישוב': 'Calculation tools',
    'מחשבוני הצמדה, נתוני מדד היסטוריים והצמדת הסכמי שכירות — כולם על בסיס הנתונים הרשמיים של הלמ״ס ובנק ישראל. כל כלי מייצא לאקסל או ל־PDF מעוצב.':
      'Linkage calculators, historical index data and rent-agreement linkage — all built on the official CBS and Bank of Israel data. Every tool exports to Excel or to a styled PDF.',
    'הצמדה למדדים': 'Index linkage',
    'הצמדה למטבע': 'Currency linkage',
    'נתוני מדד היסטוריים': 'Historical index data',
    'הצמדת הסכם שכירות': 'Rent agreement linkage',
    'הצמדת סכום בין שני חודשים לפי מדד שתבחרו — מחירים לצרכן או תשומות הבנייה למגורים.':
      'Link an amount between two months by an index you choose — consumer prices or residential construction inputs.',
    'המרה לפי שער יציג, או הצמדה לפי שינוי השער בין שני תאריכים.':
      'Convert at a representative rate, or link by the change in that rate between two dates.',
    'טבלת מדד לטווח שתבחר, עם העתקה ישירה לאקסל.':
      'An index table for the range you choose, ready to paste into Excel.',
    'חישוב הפרשי הצמדה לכל תקופות השכירות והאופציה, לשליחה לשוכר.':
      'Linkage differences across every rental and option period, ready to send to the tenant.',
    'כלי 1': 'Tool 1', 'כלי 2': 'Tool 2', 'כלי 3': 'Tool 3', 'כלי 4': 'Tool 4',
    'לכל הכלים': 'All tools',
    'סוג המדד לחישוב': 'Index basis',
    'סדרת המדד': 'Index series',
    'מדד תשומות הבנייה למגורים': 'Residential construction inputs price index',
    'מדד תשומות הבנייה למגורים (משורשר)': 'Residential construction inputs price index (chained)',
    'הצמדה למדד תשומות הבנייה למגורים': 'Residential construction inputs index linkage',
    'ייצוא לאקסל': 'Export to Excel',
    'ייצוא ל־PDF': 'Export to PDF',
    'העתקה לאקסל': 'Copy for Excel',
    'הועתק ✓': 'Copied ✓',
    'ההעתקה נכשלה': 'Copy failed',

    // --- currency tool ------------------------------------------------------
    'המרה לפי שער': 'Convert at a rate',
    'הצמדה בין תאריכים': 'Link between dates',
    'מטבע ההצמדה': 'Linkage currency',
    'תאריך השער': 'Rate date',
    'תאריך בסיס': 'Base date',
    'תאריך יעד': 'Target date',

    // --- history tool -------------------------------------------------------
    'מ־': 'From',
    'מדד מקורי': 'As published',
    'שינוי חודשי %': 'Month over month %',
    'שינוי שנתי %': 'Year over year %',
    'חודש ההתחלה חייב להיות מוקדם מחודש הסיום.': 'The start month must come before the end month.',
    'נתוני מדד היסטוריים, לפי חודש': 'Historical index data, by month',
    'המדד המשורשר של מדד המחירים לצרכן מבוטא בבסיס 9/1951.':
      'The chained consumer price index is expressed in the 9/1951 base.',
    'המדד המשורשר של מדד תשומות הבנייה למגורים מבוטא בבסיס 7/1950, והסדרה המפורסמת מתחילה ב-1/2000.':
      'The chained residential construction inputs price index is expressed in the 7/1950 base, and the published series starts at 1/2000.',


    // --- historical exchange rates tool --------------------------------------
    'נתוני שער חליפין היסטוריים': 'Historical exchange rate data',
    'שערי חליפין היסטוריים': 'Historical exchange rates',
    'שערים יציגים לטווח ולמטבעות שתבחר, יומי או כממוצע תקופתי.':
      'Representative rates for the range and currencies you pick, daily or as a period average.',
    'נתוני שערי חליפין היסטוריים, לפי מטבע ותאריך': 'Historical exchange rate data, by currency and date',
    'כלי 5': 'Tool 5',
    'מטבעות': 'Currencies',
    'טווח ורזולוציה': 'Range and resolution',
    'מתאריך': 'From date',
    'עד תאריך': 'To date',
    'רזולוציה': 'Resolution',
    'יומי — כל שער שפורסם': 'Daily — every published rate',
    'שבועי — ממוצע': 'Weekly — average',
    'חודשי — ממוצע': 'Monthly — average',
    'שנתי — ממוצע': 'Yearly — average',
    'ממוצע לתקופה': 'Period average',
    'ממוצע לתקופה ·': 'Period average ·',
    'יש לבחור מטבע אחד לפחות.': 'Choose at least one currency.',
    'בחירת כל המטבעות': 'Select all currencies',
    'ניקוי כל המטבעות': 'Clear all currencies',
    'יש לבחור טווח תאריכים.': 'Choose a date range.',
    'תאריך ההתחלה חייב להיות מוקדם מתאריך הסיום.': 'The start date must come before the end date.',
    'אין שערים שפורסמו בטווח שנבחר.': 'No rates were published in the selected range.',
    // --- rent tool ----------------------------------------------------------
    'הצמדת הסכם שכירות למדד': 'Rent agreement index linkage',
    'פרטי ההסכם': 'Agreement details',
    'מועד הסכם השכירות': 'Date of the rent agreement',
    'שם המשכיר': 'Landlord',
    'משכיר': 'Landlord',
    'שוכר': 'Tenant',
    'שם השוכר': 'Tenant',
    'שם מלא': 'Full name',
    'תקופת השכירות הבסיסית': 'Base rental period',
    'מחודש': 'From month',
    'עד חודש': 'To month',
    'דמי שכירות חודשיים (₪)': 'Monthly rent (₪)',
    'תקופות אופציה והארכה': 'Option and extension periods',
    'קיימות תקופות אופציה': 'The agreement has option periods',
    'הוספת תקופה': 'Add a period',
    'הסרה': 'Remove',
    'מדד הבסיס': 'Base index',
    'מדד בסיס מוסכם אחר (במקום המדד הידוע במועד ההסכם)':
      'A different agreed base index (instead of the known index at signing)',
    'אופן ההצמדה': 'Linkage method',
    'רק הפרש לתשלום — אם המדד ירד, התשלום נשאר הנומינלי':
      'Amounts due only — if the index falls, the payment stays at the nominal rent',
    'הצמדה מלאה — להתחשב גם בירידת המדד': 'Full linkage — a falling index reduces the payment too',
    'טווח לייצוא': 'Export range',
    'תקופה': 'Period',
    'כל התקופות': 'All periods',
    'להשמיט חודשים שההפרש בגינם כבר שולם': 'Leave out months whose difference has already been settled',
    'נומינלי': 'Nominal',
    'מדד בבסיס ההסכם': "Index in the agreement's base",
    'מקדם': 'Coefficient',
    'ממודד': 'Linked',
    'שולם בפועל': 'Actually paid',
    'הפרש לתשלום': 'Amount due',
    'שולם': 'Settled',
    'ההפרש שולם': 'Difference settled',
    'סכום ששולם בפועל': 'Amount actually paid',
    'סימון כל התקופה כשולמה': 'Mark the whole period as settled',
    'סה״כ': 'Total',
    'סה״כ תקופה': 'Period total',
    'סה״כ לתשלום': 'Total due',
    'סה״כ נומינלי': 'Total nominal',
    'סה״כ ממודד': 'Total linked',
    'סה״כ שולם בפועל': 'Total actually paid',
    'יתרת הפרשים לתשלום': 'Outstanding difference',
    'תקופת השכירות': 'Rental period',
    'תקופות אופציה': 'Option periods',
    'אין': 'None',
    'ערך מדד הבסיס': 'Base index value',
    'הצמדה מלאה לשני הכיוונים': 'Full linkage in both directions',
    'רק הפרש לתשלום — ללא הפחתה בירידת מדד': 'Amounts due only — no reduction when the index falls',
    'אין חודשים בטווח שנבחר לייצוא.': 'No months fall in the selected export range.',
    'יש לבחור את מועד הסכם השכירות.': 'Choose the date of the rent agreement.',
    'יש לבחור את חודשי תחילת וסיום השכירות.': 'Choose the first and last month of the tenancy.',
    'פורמט החודש: חודש ושנה, למשל 7/2025, 07/2025, 72025, 072025 או 2025-07': 'Month format: month and year, for example 7/2025, 07/2025, 72025, 072025 or 2025-07',
    'חודש לא תקין בתקופת השכירות הבסיסית — יש להזין חודש ושנה, למשל 7/2025.': 'Invalid month in the base rental period — enter a month and year, for example 7/2025.',
    'חודש לא תקין בטווח הייצוא — יש להזין חודש ושנה, למשל 7/2025.': 'Invalid month in the export range — enter a month and year, for example 7/2025.',
    'סכומים עדכניים': 'Current figures',
    'שיעור מע״מ (%)': 'VAT rate (%)',
    'תיאור': 'Description',
    'סכום לפני מע״מ (₪)': 'Amount before VAT (₪)',
    'מע״מ (₪)': 'VAT (₪)',
    'סכום כולל מע״מ (₪)': 'Amount incl. VAT (₪)',
    'סה״כ הפרשים לתשלום על ידי הלקוח': 'Total differences payable by the client',
    'סכום עדכני לשכירות חודשית': 'Current monthly rent amount',
    'כולל מע״מ': 'incl. VAT',
    'יש להזין שיעור מע״מ בין 0 ל־100.': 'Enter a VAT rate from 0 to 100.',
    'מע״מ': 'VAT',
    'חודש סיום השכירות מוקדם מחודש ההתחלה.': 'The last month comes before the first month.',
    'יש להזין דמי שכירות חודשיים תקינים.': 'Enter a valid monthly rent.',

    // --- historical interest rate tool ---------------------------------------
    'כלי 6': 'Tool 6',
    'נתוני ריבית היסטוריים': 'Historical interest rate data',
    'ריבית בנק ישראל ופריים, לפי תאריכי שינוי או ברמה חודשית.':
      'Bank of Israel and prime rate, by change date or at monthly level.',
    'נתוני ריבית בנק ישראל ופריים ההיסטוריים': 'Historical Bank of Israel and prime rate data',
    'סדרות': 'Series',
    'טווח ורמת פירוט': 'Range and detail level',
    'רמת פירוט': 'Detail level',
    'תאריכי שינוי בלבד': 'Change dates only',
    'רמה חודשית — ממוצע משוקלל': 'Monthly level — weighted average',
    'תאריך שינוי': 'Change date',
    'ריבית היסטורית': 'Historical interest rate',
    'יש לבחור סדרה אחת לפחות.': 'Choose at least one series.',
    'אין שינויי ריבית בטווח שנבחר.': 'No rate changes in the selected range.',
    'אין נתוני ריבית בטווח שנבחר.': 'No rate data in the selected range.',
    'שינויים בטווח שנבחר.': 'changes in the selected range.',
    'חודשים בטווח שנבחר.': 'months in the selected range.',
    'ריבית הפריים מחושבת כריבית בנק ישראל בתוספת 1.5 נקודות אחוז.':
      'The prime rate is calculated as the Bank of Israel rate plus 1.5 percentage points.',
    'חודש המסומן ב-* הוא חודש שבו בוצע שינוי ריבית בפועל, והריבית המוצגת בו היא ממוצע משוקלל לפי מספר הימים שבהם חלה כל ריבית באותו חודש.':
      'A month marked with * is one where an actual rate change took place; the rate shown for it is a weighted average by the number of days each rate was in effect that month.',
    'חודש שבו בוצע שינוי ריבית בפועל — הריבית המוצגת היא ממוצע משוקלל של הריבית שחלה בכל אחד מימי החודש.':
      'A month in which an actual rate change took place — the rate shown is a weighted average of the rates in effect on each day of the month.',

    // --- shared results and errors -----------------------------------------
    'יש להזין סכום תקין שאינו שלילי.': 'Enter a valid, non-negative amount.',
    'יש לבחור תאריך.': 'Choose a date.',
    'יש לבחור תאריך יעד.': 'Choose a target date.',
    'טוען שערי חליפין…': 'Loading exchange rates…',
    'שערי החליפין אינם זמינים.': 'Exchange rates are unavailable.',
    'לא ניתן לטעון את שערי החליפין.': 'The exchange rates could not be loaded.',
    'שערי החליפין אינם זמינים': 'Exchange rates are unavailable',
    'המדד העדכני חסר': 'The latest index reading is missing',
    'לא ניתן לחשב את השינוי במדד': 'The change in the index cannot be calculated',
    'הריבית הנוכחית חסרה': 'The current rate is missing',
    'מועד ההחלטה הבאה אינו זמין': 'The next decision date is unavailable',
    'לא ניתן לחשב שינוי שנתי': 'The annual change cannot be calculated',
    'הנתונים אינם זמינים כרגע': 'The data is unavailable right now',
    'טבלת שערי החליפין ריקה': 'The exchange-rate table is empty',
    'רשימת המטבעות ריקה': 'The currency list is empty',
    'חוברת העבודה ריקה': 'The workbook is empty',

    // --- export documents ---------------------------------------------------
    'פריט': 'Item',
    'ערך': 'Value',
    'סכום מקורי (₪)': 'Original amount (₪)',
    'סכום מקורי': 'Original amount',
    'מקדם הצמדה': 'Linkage coefficient',
    'סכום מוצמד (₪)': 'Linked amount (₪)',
    'הפרש (₪)': 'Difference (₪)',
    'בסיס החישוב': 'Basis',
    'מדד הבסיס בפועל': 'Base index month used',
    'מדד היעד בפועל': 'Target index month used',
    'ערך מדד היעד (בבסיס מדד הבסיס)': "Target index value (in the base month's base)",
    'הצמדה למדד המחירים לצרכן': 'Consumer price index linkage',
    'שער בסיס': 'Base rate',
    'שער יעד': 'Target rate',
    'שער': 'Rate',
    'הפרשי הצמדה': 'Linkage differences',
    'הפרשי הצמדה — הסכם שכירות': 'Linkage differences — rental agreement',
    'החישוב מבוסס על מדד המחירים לצרכן שמפרסמת הלשכה המרכזית לסטטיסטיקה.': 'The calculation is based on the consumer price index published by the Central Bureau of Statistics.',
    'לכל חודש שכירות שימש המדד הידוע לאותו חודש, ביחס למדד הבסיס שנקבע בהסכם.': 'For each rental month, the index known for that month was used, relative to the base index set in the agreement.',
    'נתוני חוזה': 'Agreement data',
    'מדד היסטורי': 'Historical index',
    'שערים יציגים של בנק ישראל': 'Bank of Israel representative rates',

    // --- info pages ---------------------------------------------------------
    'מפת אתר': 'Site map',
    'כלים ומדריכים': 'Tools and guides',
    'עמודי מידע': 'Information pages',
    'הדף לא נמצא': 'Page not found',
    'הכתובת שנפתחה אינה מובילה לעמוד באתר. ייתכן שהקישור שגוי או ישן.': 'The address you opened does not lead to a page on this site. The link may be wrong or out of date.',
    'לאן אפשר להמשיך': 'Where to go from here',
    'אודות': 'About',
    'שיטת החישוב': 'Method',
    'תנאי שימוש והבהרות': 'Terms of Use & Disclaimers',
    'מדיניות פרטיות': 'Privacy policy',
    'הצהרת נגישות': 'Accessibility Statement',
    'צור קשר': 'Contact',
    'חזרה לעמוד הבית': 'Back to the home page',
    'חזרה לכל המדריכים': 'Back to all guides',
    'מקורות הנתונים': 'Data sources',
    'מחשבון ההצמדה': 'The linkage calculator',
    'פורמטים': 'Formats',
    'אימייל לחזרה': 'Reply-to email',
    'תוכן ההודעה': 'Message',
    'השאירו שדה זה ריק': 'Leave this field empty',
    'שלח': 'Send',
    'שולח…': 'Sending…',
    'ההודעה נשלחה ותענה בהקדם האפשרי לתיבת המייל שציינת לחזרה.': 'Your message has been sent. A reply will be sent to the email address you provided as soon as possible.',
    'יש להזין שם מלא.': 'Enter your full name.',
    'כל השדות חובה.': 'All fields are required.',
    'יש להזין אימייל לחזרה.': 'Enter an email address for the reply.',
    'יש להזין כתובת אימייל תקינה.': 'Enter a valid email address.',
    'יש להזין את תוכן ההודעה.': 'Enter your message.',
    'תוכן ההודעה מוגבל ל־300 תווים.': 'Your message is limited to 300 characters.',
    'לא ניתן היה לשלוח את ההודעה כרגע. התוכן נשמר בטופס ואפשר לנסות שוב.': 'Your message could not be sent right now. Your text is still in the form, and you can try again.',
    'הטופס עדיין לא חובר לשירות השליחה — ההודעה לא נשלחה.': 'The form is not yet connected to the sending service — your message was not sent.',
    'פרטי הפנייה יישלחו אלינו באמצעות Web3Forms וישמשו לצורך טיפול בפנייה ומתן תשובה. מידע נוסף ב':
      'Your details will be sent to us via Web3Forms and used to handle your inquiry and reply. More information in the ',
    'מדיניות הפרטיות': 'privacy policy',
    'oStat הוא אתר אישי וחובבני, שאינו מופעל מטעם הלשכה המרכזית לסטטיסטיקה, בנק ישראל או גוף ממשלתי אחר.':
      'oStat is a personal, hobby website, not operated on behalf of the Central Bureau of Statistics, the Bank of Israel, or any other government body.',
    '© 2026 מפעיל האתר. נתוני המקור שייכים לגופים המפרסמים.':
      '© 2026 Site operator. Source data belongs to the publishing bodies.',

    // --- currency names -----------------------------------------------------
    'שקל חדש': 'New shekel',
    'דולר ארה״ב': 'US dollar',
    'אירו': 'Euro',
    'ליש״ט': 'Pound sterling',
    'פרנק שווייצרי': 'Swiss franc',
    'ין יפני': 'Japanese yen',
    'דולר קנדי': 'Canadian dollar',
    'דולר אוסטרלי': 'Australian dollar',
    'כתר דני': 'Danish krone',
    'כתר נורווגי': 'Norwegian krone',
    'כתר שוודי': 'Swedish krona',
    'שקל חדש (ILS)': 'New shekel (ILS)',
    'דולר ארה״ב (USD)': 'US dollar (USD)',
    'אירו (EUR)': 'Euro (EUR)',
    'ליש״ט (GBP)': 'Pound sterling (GBP)',
    'פרנק שווייצרי (CHF)': 'Swiss franc (CHF)',
    'ין יפני (JPY)': 'Japanese yen (JPY)',
    'דולר קנדי (CAD)': 'Canadian dollar (CAD)',
    'דולר אוסטרלי (AUD)': 'Australian dollar (AUD)',
    'כתר דני (DKK)': 'Danish krone (DKK)',
    'כתר נורווגי (NOK)': 'Norwegian krone (NOK)',
    'כתר שוודי (SEK)': 'Swedish krona (SEK)',


    // --- guide steps and diagrams -------------------------------------------
    'פותחים חוברת עבודה חדשה, עוברים ללשונית Data / ״נתונים״ ולוחצים על ״יבא נתונים (Power Query)״.':
      'Open a new workbook, go to the Data tab, and click Get Data (Power Query).',
    'אקסל למק בעברית: לשונית נתונים והכפתור ״יבא נתונים (Power Query)״.':
      'Excel for Mac in Hebrew: the Data tab and the Get Data (Power Query) button.',
    'פותחים את כתובת ה-CSV בדפדפן.': 'Open the CSV address in your browser.',
    'פותחים את הקובץ באקסל דרך File ← Open / ״קובץ ← פתיחה״.':
      'Open the file in Excel through File → Open.',
    'הקבצים נשמרים ב-UTF-8 עם BOM, ולכן עברית תיפתח נכון בלי הגדרות מיוחדות. החיסרון: הנתונים קפואים ברגע ההורדה, וצריך לחזור על התהליך בכל עדכון.':
      'The files are saved as UTF-8 with a BOM, so Hebrew opens correctly with no special settings. The drawback: the data is frozen at the moment of download, and the process has to be repeated on every update.',
    'מזינים בתא את נוסחת WEBSERVICE עם כתובת ה-JSON. הפונקציה מחזירה את תוכן הקובץ כטקסט לתא.':
      'Enter the WEBSERVICE formula in a cell with the JSON address. The function returns the file contents into that cell as text.',
    'השיטה מתאימה לשליפת ערך בודד, למשל הריבית הנוכחית, ולא לטבלה שלמה. התוצאה חייבת להיכנס לתא אחד — עד 32,767 תווים.':
      'This suits a single value, such as the current interest rate, rather than a whole table. The result must fit in one cell — up to 32,767 characters.',
    'לקובצי המדד המלאים השיטה אינה מתאימה. משתמשים ב-Power Query, או בקובץ הקטן של החלטת הריבית הבאה.':
      'It does not suit the full index files. Use Power Query, or the small next-rate-decision file.',
    'פותחים חוברת עבודה חדשה ועוברים ללשונית ״נתונים״ (Data). לוחצים על ״יבא נתונים״ (Get Data), ואז על ״יבא נתונים (תצוגה מקדימה)״ (Get Data (Preview)).':
      'Open a new workbook and go to the "Data" tab. Click "Get Data", then "Get Data (Preview)".',
    'אקסל בווינדוס בעברית: לשונית נתונים, הכפתור ״יבא נתונים״ (Get Data) והפריט ״יבא נתונים (תצוגה מקדימה)״ (Get Data (Preview)) בתפריט הנשלף.':
      'Excel on Windows in Hebrew: the Data tab, the "Get Data" button and the "Get Data (Preview)" item in the flyout menu.',
    'בחלון ״יבא נתונים (Power Query)״ (Get Data (Power Query)) בוחרים ״שאילתה ריקה״ (Blank Query).':
      'In the "Get Data (Power Query)" window, choose "Blank Query".',
    'אקסל בווינדוס בעברית: חלון ״יבא נתונים (Power Query)״ (Get Data (Power Query)) והכרטיס ״שאילתה ריקה״ (Blank Query).':
      'Excel on Windows in Hebrew: the "Get Data (Power Query)" window and the "Blank Query" card.',
    'בחלון שנפתח לוחצים על ״עורך מתקדם״ (Advanced Editor).':
      'In the window that opens, click "Advanced Editor".',
    'אקסל בווינדוס בעברית: הכרטיסייה ״בית״ בעורך Power Query והכפתור ״עורך מתקדם״ (Advanced Editor).':
      'Excel on Windows in Hebrew: the Home tab of the Power Query editor and the "Advanced Editor" button.',
    'בחלון שנפתח מוחקים את כל הקוד הקיים ומדביקים במקומו קוד מתוך':
      'In the window that opens, delete all the existing code and paste in its place the code from',
    '. לאחר ההדבקה לוחצים על ״סיום״ (Done).':
      '. After pasting, click "Done".',
    'אקסל בווינדוס בעברית: חלון ״עורך מתקדם״ עם תיבת הקוד וכפתור ״סיום״ (Done).':
      'Excel on Windows in Hebrew: the "Advanced Editor" window with the code box and the "Done" button.',
    'אם מופיעה הודעה כתומה המבקשת לציין כיצד להתחבר (״ציין כיצד להתחבר.״), לוחצים על ״ערוך אישורים״ (Edit Credentials). בחלון שנפתח בוחרים ״אנונימי״ (Anonymous), ואז לוחצים על ״התחבר״ (Connect).':
      'If an orange message appears asking you to specify how to connect ("Specify how to connect."), click "Edit Credentials". In the window that opens, choose "Anonymous", then click "Connect".',
    'אקסל בווינדוס בעברית: הודעת ״ציין כיצד להתחבר.״ והכפתור ״ערוך אישורים״ (Edit Credentials).':
      'Excel on Windows in Hebrew: the "Specify how to connect." message and the "Edit Credentials" button.',
    'אקסל בווינדוס בעברית: חלון ״קבל גישה לתוכן אינטרנט״ עם האפשרות ״אנונימי״ (Anonymous) וכפתור ״התחבר״ (Connect).':
      'Excel on Windows in Hebrew: the "Access Web content" window with the "Anonymous" option and the "Connect" button.',
    'לאחר שהטבלה מופיעה, לוחצים על ״סגור וטען״ (Close & Load).':
      'Once the table appears, click "Close & Load".',
    'אקסל בווינדוס בעברית: הטבלה בעורך Power Query והכפתור ״סגור וטען״ (Close & Load).':
      'Excel on Windows in Hebrew: the table in the Power Query editor and the "Close & Load" button.',
    'לעדכון הנתונים עוברים ללשונית ״נתונים״ (Data) ולוחצים על ״רענן הכל״ (Refresh All).':
      'To update the data, go to the "Data" tab and click "Refresh All".',
    'אקסל בווינדוס בעברית: לשונית נתונים והכפתור ״רענן הכל״ (Refresh All).':
      'Excel on Windows in Hebrew: the Data tab and the "Refresh All" button.',
    'WEBSERVICE אינה זמינה ב-Excel for Mac': 'WEBSERVICE is not available in Excel for Mac',
    'אין צעדים להצגה עבור שילוב זה. אפשר לייבא את הנתונים באמצעות Power Query.':
      'There are no steps to show for this combination. You can import the data with Power Query instead.',
    'שומרים את הדף כקובץ ‎.csv באמצעות Cmd+S במק.': 'Save the page as a .csv file with Cmd+S on a Mac.',
    'שומרים את הדף כקובץ ‎.csv באמצעות Ctrl+S בווינדוס.': 'Save the page as a .csv file with Ctrl+S on Windows.',
    'קבל נתונים': 'Get Data', 'ממקורות אחרים': 'From Other Sources', 'מהאינטרנט': 'From Web',
    'רענן הכל': 'Refresh All', 'כתובת URL': 'URL', 'אישור': 'OK', 'נווט': 'Navigator',
    'טען': 'Load', 'קובץ': 'File', 'פתיחה': 'Open', 'שמירה': 'Save',
    'שורת הנוסחאות': 'Formula bar', 'תצוגה מקדימה': 'Preview',
    'חודש X': 'Month X', 'במהלך חודש X': 'During month X',
    'מדד ידוע = מדד X-1': 'Known index = index X-1',
    '15 בחודש X+1': '15th of month X+1', 'פרסום מדד בגין X': 'Index for X published',

    // --- CPI concepts guide --------------------------------------------------
    '1. שני שמות, אותו מדד': '1. Two names, one index',
    '2. מתי מתפרסם המדד': '2. When the index is published',
    '3. מה המדד כולל': '3. What the index covers',
    '4. מדדים נגזרים': '4. Derived indices',
    'מדד בגין חודש X': 'The index for month X',
    'הוא המדד שמודד את המחירים בחודש X עצמו. הוא מתפרסם ב-15 בחודש X+1.':
      'measures prices in month X itself. It is published on the 15th of month X+1.',
    'מדד ידוע במועד מסוים': 'The known index at a given date',
    'הוא המדד האחרון שפורסם עד אותו מועד — כלומר המדד של החודש הקודם.':
      'is the last index published by that date — that is, the previous month\'s index.',
    'לכן, לתשלום שחל בחודש X: מדד ידוע = המדד של חודש X-1; מדד בגין = המדד של חודש X.':
      'So for a payment falling in month X: known index = the index of month X-1; index for the month = the index of month X.',
    'אלה אותם מספרים בדיוק; ההבדל הוא רק לאיזה חודש מצמידים אותם. הפער ביניהם הוא חודש אחד.':
      'These are exactly the same numbers; the only difference is which month they are attached to. The gap between them is one month.',
    'המחשבון בדף הבית': 'The calculator on the home page',
    'מיישם בדיוק את ההבחנה הזו.': 'applies exactly this distinction.',
    'לפי הלמ״ס, הודעות מדדי המחירים מתפרסמות ב-15 בכל חודש בשעה 18:30, עבור החודש שקדם לו.':
      'According to the CBS, price index releases are published on the 15th of each month at 18:30, covering the month before.',
    'אם ה-15 בחודש נופל ביום שישי, בשבת, בערב חג או בחג — הפרסום מוקדם ליום שישי או לערב החג, בשעה 14:00.':
      'If the 15th falls on a Friday, a Saturday, a holiday eve or a holiday, publication is brought forward to the Friday or holiday eve, at 14:00.',
    'ציר הזמן של מדד בגין ומדד ידוע: פער קבוע של חודש אחד.':
      'The timeline of the two readings: a fixed one-month gap.',
    'לפי הלמ״ס, המדד מודד את שינוי העלות של סל הצריכה של משק בית ממוצע; הלמ״ס מתמחרת מדי חודש כ-1,300 מוצרים ושירותים מייצגים.':
      'According to the CBS, the index measures the change in the cost of an average household\'s consumption basket; the CBS prices around 1,300 representative goods and services each month.',
    'עשר קבוצות הצריכה הראשיות הן: מזון (ללא ירקות ופירות); ירקות ופירות; דיור; תחזוקת הדירה; ריהוט וציוד לבית; הלבשה והנעלה; בריאות; חינוך, תרבות ובידור; תחבורה ותקשורת; שונות.':
      'The ten main consumption groups are: food (excluding fruit and vegetables); fruit and vegetables; housing; dwelling maintenance; furniture and household equipment; clothing and footwear; health; education, culture and entertainment; transport and communication; miscellaneous.',
    'מה המדד לא כולל:': 'What the index leaves out:',
    'רכישת דירה. קבוצת ״דיור״ במדד מודדת את שירותי הדיור — בעיקר שכר דירה — ולא את מחיר קניית הדירה. מחירי רכישת דירות נמדדים במדד נפרד של הלמ״ס, ״מדד ומחירים ממוצעים משוק הדירות״.':
      'Buying a home. The “housing” group measures housing services — mainly rent — not the price of buying a dwelling. Home purchase prices are measured in a separate CBS index, the “Index and average prices of the dwellings market”.',
    'הלמ״ס מפרסמת גם חתכים שמנטרלים רכיבים תנודתיים: המדד ללא ירקות ופירות; המדד ללא דיור; המדד ללא ירקות ופירות וללא דיור; המדד ללא אנרגיה.':
      'The CBS also publishes cuts that strip out volatile components: the index excluding fruit and vegetables; excluding housing; excluding both; and excluding energy.',
    'החתכים האלה משמשים כדי לראות מגמה בסיסית בלי רעש עונתי או תנודות אנרגיה.':
      'These cuts are used to see the underlying trend without seasonal noise or energy swings.',
    // --- guides -------------------------------------------------------------
    'לומדים לעבוד עם הנתונים': 'Working with the data',
    'הסברים מעשיים לשימוש בנתוני oStat בכלים מוכרים.':
      'Practical walkthroughs for using oStat data in the tools you already have.',
    'שאיבת נתונים מ-oStat לתוך Excel': 'Pulling oStat data into Excel',
    'כך מייבאים ריבית או מדד לאקסל, עם הוראות מותאמות למחשב ולשיטת העבודה.':
      'How to import the rate or the index into Excel, with steps matched to your machine and method.',
    'מדד בגין מול מדד ידוע — ומה המדד בכלל מודד':
      'Index for the month vs known index — and what the index actually measures',
    'ההבדל בין שני המדדים, מתי הלמ״ס מפרסמת, ומה נכלל בסל.':
      'The difference between the two, when the CBS publishes, and what the basket holds.',
    'ההבדל בין שני המדדים, מועד הפרסום והרכב סל הצריכה.':
      'The difference between the two, the publication date and what the consumption basket holds.',
    'מדריך אינטראקטיבי': 'Interactive guide',
    'בחרו את סביבת העבודה ושיטת הייבוא, והשלבים יתעדכנו מיד.':
      'Pick your environment and import method, and the steps update instantly.',
    'מושגים במדד המחירים לצרכן': 'Consumer price index concepts',
    'מערכת הפעלה': 'Operating system',
    'מק (macOS)': 'Mac (macOS)',
    'ווינדוס (Windows)': 'Windows',
    'שיטה': 'Method',
    'Power Query (מומלץ)': 'Power Query (recommended)',
    'הורדה ידנית של CSV': 'Manual CSV download',
    'נוסחת WEBSERVICE': 'WEBSERVICE formula',
    'נתונים': 'Data',
    'העתק': 'Copy',
    'הועתק': 'Copied',
    'אקסל בעברית': 'Excel in Hebrew',
    'אקסל באנגלית': 'Excel in English',
    'המדריך מסביר את ההבחנה': 'The guide explains the distinction',
    'סכום מוצמד = הסכום × (מדד היעד ÷ מדד הבסיס).':
      'Linked amount = amount × (target index ÷ base index).',
    'שני שמות, אותו מדד': 'Two names, one index',
    'מתי מתפרסם המדד': 'When the index is published',
    'מה המדד כולל': 'What the index covers',
    'מדדים נגזרים': 'Derived indices',
    'דוגמה מהנתונים העדכניים': 'An example from the current data',
    'לא ניתן להציג דוגמה מהנתונים כרגע': 'No example can be shown from the data right now',
    'מעבר ל-Power Query': 'Switch to Power Query',
    'למה Power Query?':
      'Why Power Query?',
    'Power Query היא השיטה היחידה כאן שאפשר להגדיר בה רענון אוטומטי: הקובץ יכול להתרענן בכל פתיחה או כל כמה דקות, וריבית או מדד חדשים נכנסים לטבלה בלי להוריד שוב כלום. זה עובד כשההרשאות מאפשרות זאת — אקסל צריך חיבור לאינטרנט, וחיבורי נתונים חיצוניים לא יכולים להיות חסומים (למשל במדיניות ארגונית או בקובץ שנפתח בתצוגה מוגנת).':
      'Power Query is the only method here where you can set up automatic refresh: the file can refresh every time it opens or every few minutes, and a new rate or index reading enters the table without downloading anything again. This works when the permissions allow it — Excel needs an internet connection, and external data connections must not be blocked (for example by an organization\'s policy, or in a file opened in Protected View).',
    'בהורדה ידנית הנתונים קפואים ברגע ההורדה ואינם מתעדכנים. ב-Power Query אפשר להגדיר שאקסל ישאב אותם מחדש לבד, בכל פתיחה של הקובץ או כל כמה דקות, אם ההרשאות מאפשרות זאת.':
      'A manual download freezes the data at the moment you download it, and it never updates. With Power Query you can set Excel to pull it again on its own, every time the file opens or every few minutes, if the permissions allow it.',
    'נוסחת WEBSERVICE אינה כוללת הגדרת רענון אוטומטי, ומתאימה רק לערך בודד. ב-Power Query אפשר לשאוב טבלה שלמה ולהגדיר שאקסל ירענן אותה לבד, בכל פתיחה של הקובץ או כל כמה דקות, אם ההרשאות מאפשרות זאת.':
      'The WEBSERVICE formula has no automatic-refresh setting and suits a single value only. With Power Query you can pull a whole table and set Excel to refresh it on its own, every time the file opens or every few minutes, if the permissions allow it.',
    'בהורדה ידנית של CSV ובנוסחת WEBSERVICE אין הגדרה כזו. להגדרת הרענון האוטומטי:':
      'A manual CSV download and the WEBSERVICE formula have no such setting. To set up automatic refresh:',
    // spoken descriptions of the drawn Excel pictures in the guides
    'ציר זמן: במהלך חודש X המדד הידוע הוא מדד X-1, ומדד בגין חודש X מתפרסם ב-15 בחודש X+1.':
      'Timeline: during month X the known index is the index of month X-1, and the index for month X is published on the 15th of month X+1.',
    'איור של Excel: לשונית ״נתונים״ ברצועת הכלים, עם כפתור קבלת הנתונים מסומן.':
      'Excel illustration: the Data tab of the ribbon, with the Get Data button highlighted.',
    'איור של Excel: לשונית ״נתונים״ ברצועת הכלים, עם כפתור ״רענן הכל״ מסומן.':
      'Excel illustration: the Data tab of the ribbon, with the Refresh All button highlighted.',
    'איור של Excel: לשונית ״נתונים״ ברצועת הכלים, עם כפתור העורך המתקדם מסומן.':
      'Excel illustration: the Data tab of the ribbon, with the Advanced Editor button highlighted.',
    'איור של Excel: תפריט קבלת הנתונים, עם האפשרות ״מהאינטרנט״ מסומנת.':
      'Excel illustration: the Get Data menu, with the From Web option highlighted.',
    'איור של Excel: חלון בחירת מקור הנתונים, עם הכרטיס ״שאילתה ריקה״ מסומן.':
      'Excel illustration: the choose data source window, with the Blank Query card highlighted.',
    'איור של Excel: חלון העורך המתקדם, עם קוד השאילתה מסומן.':
      'Excel illustration: the Advanced Editor window, with the query code highlighted.',
    'איור של Excel: חלון העורך המתקדם עם אזהרה על אישורים חסרים או לא חוקיים, וכפתור הגדרת החיבור מסומן.':
      'Excel illustration: the Advanced Editor window with a warning about missing or invalid credentials, and the button that configures the connection highlighted.',
    'איור של Excel: חלון העורך המתקדם עם הודעה על אופן ההתחברות, וכפתור עריכת האישורים מסומן.':
      'Excel illustration: the Advanced Editor window with a message about how to connect, and the Edit Credentials button highlighted.',
    'איור של Excel: חלון ״מהאינטרנט״ עם שדה כתובת ה-URL, וכפתור האישור מסומן.':
      'Excel illustration: the From Web window with the URL field, and the OK button highlighted.',
    'איור של Excel: חלון הניווט עם תצוגה מקדימה של הנתונים, וכפתור הטעינה מסומן.':
      'Excel illustration: the Navigator window with a preview of the data, and the Load button highlighted.',
    'איור של Excel: גיליון עם הנתונים שנטענו, כשכותרות העמודות והשורה הראשונה מסומנות.':
      'Excel illustration: a worksheet with the loaded data, with the column headings and the first row highlighted.',
    'איור של דפדפן: כתובת הקובץ בשורת הכתובת, תוכן הקובץ כטקסט, וכפתור השמירה מסומן.':
      'Browser illustration: the file address in the address bar, the file content as text, and the Save button highlighted.',
    'איור של Excel: חלון פתיחת קובץ, עם קובץ הנתונים הנבחר וכפתור הפתיחה מסומן.':
      'Excel illustration: the Open File window, with the data file selected and the Open button highlighted.',
    'איור של Excel: שורת הנוסחאות עם נוסחת WEBSERVICE, והתא שמקבל את התוצאה מסומן.':
      'Excel illustration: the formula bar with a WEBSERVICE formula, and the cell that receives the result highlighted.',
    'איור': 'Illustration',
    // copy buttons: the visible word stays "העתק"; the name adds which file it copies
    'העתק — קובץ ה-CSV של ריבית בנק ישראל': 'Copy — the Bank of Israel interest rate CSV file',
    'העתק — קובץ ה-JSON של ריבית בנק ישראל': 'Copy — the Bank of Israel interest rate JSON file',
    'העתק — קובץ ה-CSV של מדד המחירים לצרכן': 'Copy — the Consumer Price Index CSV file',
    'העתק — קובץ ה-JSON של מדד המחירים לצרכן': 'Copy — the Consumer Price Index JSON file',
    'העתק — קובץ ה-JSON של מועד החלטת הריבית הבאה': 'Copy — the JSON file with the date of the next interest rate decision',

    // --- follow-up guide: automatic refresh ---
    'רענון אוטומטי של הנתונים ב-Excel':
      'Automatic data refresh in Excel',
    'אחרי שאיבת הנתונים עם Power Query: כך מגדירים שהקובץ יתרענן בפתיחה או כל כמה דקות, וימשיך להוסיף ריבית ומדד חדשים.':
      'After pulling data with Power Query: how to set the file to refresh on opening or every few minutes and keep adding new rate and index readings.',
    'מדריך המשך':
      'Follow-up guide',
    'אחרי ששאבתם נתונים עם Power Query, אפשר להגדיר שהקובץ יתעדכן לבד וימשיך להוסיף ריבית ומדד חדשים.':
      'Once you have pulled data with Power Query, you can set the file to update itself and keep adding new rate and index readings.',
    'שלב 1: בוחרים תאריך סיום רחוק':
      'Step 1: Choose a far-off end date',
    'כדי שהטבלה תמשיך לגדול, בוחרים תאריך סיום רחוק, למשל 31.12.2099, ומעתיקים את הקוד. לא מסמנים ״להוסיף שורת ממוצע בסוף הטבלה״, כדי שהשורה האחרונה בטבלה תהיה תמיד הנתון האחרון.':
      'To keep the table growing, choose a far-off end date, for example 31.12.2099, and copy the code. Leave "Add an average row at the end of the table" unchecked, so the last row of the table is always the latest reading.',
    'אם כבר הדבקתם קוד בקובץ: בעורך Power Query פותחים ״עורך מתקדם״ (Advanced Editor) ומחליפים את תאריך הסיום בשורות הראשונות של הקוד, מתחת ל-let:':
      'If you already pasted code into the file: in the Power Query editor open "Advanced Editor" and replace the end date in the first lines of the code, below let:',
    'שלב 2: פותחים את מאפייני השאילתה':
      'Step 2: Open the query properties',
    'בלשונית ״נתונים״ (Data) לוחצים על ״שאילתות & חיבורים״ (Queries & Connections). חלונית נפתחת בצד הגיליון.':
      'In the "Data" tab, click "Queries & Connections". A pane opens beside the sheet.',
    'לוחצים לחיצה ימנית על שם השאילתה ובוחרים ״מאפיינים״ (Properties).':
      'Right-click the query name and choose "Properties".',
    'נפתח החלון ״מאפייני שאילתה״ (Query Properties). בלשונית ״שימוש״ (Usage), בקבוצה ״בקרת רענון״ (Refresh control), נמצאות האפשרויות של השלב הבא.':
      'The "Query Properties" window opens. In the "Usage" tab, in the "Refresh control" group, you will find the options for the next step.',
    'ב-Excel למק לא בדקנו את החלון הזה: ייתכן שחלק מהאפשרויות חסרות בו או נראות אחרת. אם אינן מופיעות אצלכם, ממשיכים לרענן ידנית באמצעות ״רענן את הכל״ (Refresh All).':
      'We have not tested this window in Excel for Mac: some options may be missing or look different. If they do not appear for you, keep refreshing manually with "Refresh All".',
    'שלב 3: בוחרים מתי להתרענן':
      'Step 3: Choose when to refresh',
    'בקבוצה ״בקרת רענון״ מסמנים את מה שמתאים לכם:':
      'In the "Refresh control" group, tick what suits you:',
    '״רענון נתונים בעת פתיחת הקובץ״ (Refresh data when opening the file): אקסל שואב נתונים חדשים בכל פעם שפותחים את הקובץ. זו הבחירה הנוחה לרוב המשתמשים.':
      '"Refresh data when opening the file": Excel pulls new data every time the file is opened. This is the convenient choice for most people.',
    '״רענן כל n דקות״ (Refresh every n minutes): אקסל שואב מחדש כל כמה דקות, אבל רק כל עוד הקובץ פתוח. מתאים לקובץ שנשאר פתוח כל היום. הנתונים באתר מתעדכנים פעם בלילה, ולכן אין צורך במרווח קצר; 60 דקות ומעלה מספיקים.':
      '"Refresh every n minutes": Excel pulls again every few minutes, but only while the file is open. It suits a file that stays open all day. The data on the site updates once a night, so a short interval is not needed; 60 minutes or more is enough.',
    '״הפיכת רענון רקע לזמין״ (Enable background refresh): מאפשר להמשיך לעבוד באקסל בזמן הרענון. אפשר להשאיר מסומן.':
      '"Enable background refresh": lets you keep working in Excel while it refreshes. You can leave it ticked.',
    'לוחצים ״אישור״ (OK) ושומרים את הקובץ.':
      'Click "OK" and save the file.',
    'שלב 4: מאשרים לאקסל להתחבר כשהקובץ נפתח':
      'Step 4: Let Excel connect when the file opens',
    'אקסל חוסם חיבורי נתונים חיצוניים בקבצים שאינו סומך עליהם, למשל קבצים שהורדו מהאינטרנט או נשלחו במייל, ובלי אישור הרענון בפתיחה לא יתבצע.':
      'Excel blocks external data connections in files it does not trust, for example files downloaded from the internet or received by email, and without your approval the refresh on opening will not happen.',
    'אם מופיע פס ״תצוגה מוגנת״ (Protected View), לוחצים ״אפשר עריכה״ (Enable Editing).':
      'If a "Protected View" bar appears, click "Enable Editing".',
    'אם מופיע פס אזהרה על חיבורי נתונים חיצוניים, לוחצים ״הפעל תוכן״ (Enable Content).':
      'If a warning bar about external data connections appears, click "Enable Content".',
    'אם הארגון שלכם חוסם חיבורי נתונים חיצוניים, ההגדרה לא תעבוד, ויש לפנות למנהל המערכת.':
      'If your organization blocks external data connections, the setting will not work, and you need to contact your system administrator.',
    'שלב 5: בודקים שהרענון עובד':
      'Step 5: Check that the refresh works',
    'סוגרים את הקובץ ופותחים אותו שוב (אם בחרתם רענון בפתיחה).':
      'Close the file and open it again (if you chose refresh on opening).',
    'ממתינים כמה שניות עד שהרענון מסתיים.':
      'Wait a few seconds for the refresh to finish.',
    'בודקים את השורה האחרונה בטבלה: בריבית זה השינוי האחרון בריבית, ובמדד זה החודש האחרון שפורסם.':
      'Check the last row of the table: for the interest rate it is the latest change in the rate, and for the index it is the latest month published.',
    'שלב 6: מה קורה כשמתווסף נתון חדש':
      'Step 6: What happens when a new reading is added',
    'כשהאתר מוסיף נתון חדש, הרענון הבא מוסיף אותו בסוף הטבלה, והטבלה מתארכת מעצמה. הנתונים באתר מתעדכנים פעמיים ביום, ב-02:00 שעון ישראל ובשעות הערב, אבל נתון חדש מגיע אליהם רק אחרי שהלמ״ס או בנק ישראל פרסמו אותו, ולכן אין טעם לרענן בתדירות גבוהה מפעמיים ביום.':
      'When the site adds a new reading, the next refresh adds it at the end of the table, and the table grows by itself. The data on the site updates twice a day, at 02:00 Israel time and in the evening, but a new reading reaches it only after the CBS or the Bank of Israel has published it, so there is no point refreshing more than twice a day.',
    'נוסחאות שמפנות לטבלה לפי שם העמודה (Structured References), ותרשימים שמבוססים על הטבלה, כוללים את השורות החדשות אוטומטית. טווח תאים קבוע לא יכלול אותן.':
      'Formulas that refer to the table by column name (Structured References), and charts based on the table, include the new rows automatically. A fixed cell range will not include them.',
    'לא שמים נתונים או חישובים ישירות מתחת לטבלה: שם היא תמשיך להתארך.':
      'Do not put data or calculations directly below the table: it keeps growing there.',
    'אקסל מרענן רק כשהקובץ פתוח. אם הוא סגור, הנתונים החדשים ייכנסו בפעם הבאה שתפתחו אותו (אם בחרתם רענון בפתיחה).':
      'Excel refreshes only while the file is open. If it is closed, the new data enters the next time you open it (if you chose refresh on opening).',
    'אם משהו לא מתעדכן':
      'If something does not update',
    'הטבלה לא התארכה: בדקו שתאריך הסיום בקוד רחוק (שלב 1).':
      'The table did not grow: check that the end date in the code is far off (step 1).',
    'הרענון לא התחיל: ודאו שיש חיבור לאינטרנט ושאישרתם את הפסים בראש החוברת (שלב 4).':
      'The refresh did not start: make sure you have an internet connection and that you approved the bars at the top of the workbook (step 4).',
    'מופיעה הודעה על אישורים: בוחרים ״אנונימי״ (Anonymous), כמו בשלב החיבור במדריך הראשון.':
      'A message about credentials appears: choose "Anonymous", as in the connection step of the first guide.',
    'הנתון החדש עדיין לא הגיע: ייתכן שהוא טרם פורסם, או שהאתר טרם התעדכן בלילה. נסו שוב למחרת.':
      'The new reading has not arrived yet: it may not have been published yet, or the site may not have updated overnight yet. Try again the next day.',
    'זה המשך של המדריך':
      'This continues the guide',
    '. קודם שואבים את הנתונים עם Power Query כמתואר שם, ורק אחר כך מגדירים כאן רענון. ההגדרות כאן אינן חלות על הורדה ידנית של CSV או על נוסחת WEBSERVICE.':
      '. First pull the data with Power Query as described there, then set up refresh here. These settings do not apply to a manual CSV download or to the WEBSERVICE formula.',
    'בעמוד':
      'On the',
    'בוחרים תאריך סיום, והקוד שהעמוד מפיק מסנן את הנתונים עד התאריך הזה. ברירת המחדל היא היום, ולכן נתון חדש שהתאריך שלו (במדד: החודש שלו) מאוחר מתאריך הסיום לא ייכנס לטבלה, גם אחרי רענון.':
      'page you choose an end date, and the code the page produces filters the data up to that date. The default is today, so a new reading whose date (for the index: its month) is later than the end date does not enter the table, even after a refresh.',
    'בקוד של המדד: השורה':
      'In the index code: the line',
    ', למשל':
      ', for example',
    'בקוד של הריבית ושל שערי החליפין: השורה':
      'In the interest-rate and exchange-rate code: the line',

  };

  function currencyName(name) { return en[name] !== undefined ? en[name] : name; }

  // Sentences the modules assemble at run time. First match wins.
  const enPatterns = [
    [/^נוסע (\d+)$/, function (all, p1) { return 'Traveller ' + p1; }],
    [/^מספר הנוסעים: (.*?)\.$/, function (all, p1) { return 'Number of travellers: ' + currencyName(p1) + '.'; }],
    [/^נוסע (.*?) נוסף\. מספר הנוסעים: (.*?)\.$/, function (all, p1, p2) { return 'Traveller ' + currencyName(p1) + ' added. Number of travellers: ' + currencyName(p2) + '.'; }],
    [/^נוסע (.*?) הוסר\. מספר הנוסעים: (.*?)\.$/, function (all, p1, p2) { return 'Traveller ' + currencyName(p1) + ' removed. Number of travellers: ' + currencyName(p2) + '.'; }],
    [/^סה״כ ימי הנסיעה: (.*?)\.$/, function (all, p1) { return 'Total travel days: ' + currencyName(p1) + '.'; }],
    [/^מספר הימים העסקיים חייב להיות שלם בטווח 1 עד (.*?)\.$/, function (all, p1) { return 'Business days must be an integer from 1 to ' + currencyName(p1) + '.'; }],
    [/^מספר ימי הלינה לא יעלה על (.*?)$/, function (all, p1) { return 'Lodging days must not exceed ' + currencyName(p1); }],
    [/^יש להזין סכום תקין שאינו שלילי בשורה (.*?)\.$/, function (all, p1) { return 'Enter a valid non-negative amount for ' + currencyName(p1) + '.'; }],
    [/^יש לבחור מטבע נתמך בשורה (.*?)\.$/, function (all, p1) { return 'Select a supported currency for ' + currencyName(p1) + '.'; }],
    [/^אין שער עבור (.*?) בתאריך היציאה או לפניו\.$/, function (all, p1) { return 'No rate for ' + currencyName(p1) + ' on or before departure.'; }],
    [/^שימו לב: שנת תאריך היציאה או החזרה שונה משנת המס שנבחרה \((.*?)\)\. התקרות נקבעות לפי שנת המס שנבחרה בלבד\.$/, function (all, p1) { return 'Please note: the departure or return year differs from the selected tax year (' + currencyName(p1) + '). Caps are based only on the selected tax year.'; }],
    [/^הימים העסקיים \((.*?)\) פחותים מסך ימי הנסיעה \((.*?)\)\.$/, function (all, p1, p2) { return 'Business days (' + currencyName(p1) + ') are fewer than total travel days (' + currencyName(p2) + ').'; }],
    [/^שימו לב: אין שער בטווח 7 ימים מתאריך היציאה עבור (.*?)\. נעשה שימוש בשער האחרון שפורסם ל־(.*?)\.$/, function (all, p1, p2) { return 'Please note: no rate is available within 7 days of departure for ' + currencyName(p1) + '. Using the last published rate, dated ' + currencyName(p2) + '.'; }],
    [/^(.*?) \((.*?)\): (.*?) ₪ ליחידה — שער יציג שפורסם ל־(.*?)$/, function (all, p1, p2, p3, p4) { return currencyName(p1) + ' (' + currencyName(p2) + '): ILS ' + currencyName(p3) + ' per unit — representative rate published for ' + currencyName(p4); }],
    [/^(.*?) \((.*?)\): (.*?) ₪ ל־(.*?) יחידות — שער יציג שפורסם ל־(.*?)$/, function (all, p1, p2, p3, p4, p5) { return currencyName(p1) + ' (' + currencyName(p2) + '): ILS ' + currencyName(p3) + ' per ' + currencyName(p4) + ' units — representative rate published for ' + currencyName(p5); }],
    [/^תקרה: (.*?) דולר ללילה(.*?) · לילות: (.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7) { return 'Cap: USD ' + currencyName(p1) + ' per night' + currencyName(p2) + ' · nights: ' + currencyName(p3) + ' · travellers: ' + currencyName(p4) + ' = USD ' + currencyName(p5) + ' · at rate ' + currencyName(p6) + ' = ILS ' + currencyName(p7) + '.'; }],
    [/^אין לילות בטווח 8–90 \(סה״כ לילות: (.*?)\), ולכן אין הכרה בשורה זו\.$/, function (all, p1) { return 'No nights fall in the 8–90 range (total nights: ' + currencyName(p1) + '), so this row is not deductible.'; }],
    [/^ממוצע ללילה לנוסע (.*?) דולר, עד הסף של (.*?) דולר(.*?) — מוכר במלואו\.$/, function (all, p1, p2, p3) { return 'Average per night per traveller: USD ' + currencyName(p1) + ', within the USD ' + currencyName(p2) + ' threshold' + currencyName(p3) + ' — fully deductible.'; }],
    [/^ממוצע ללילה לנוסע (.*?) דולר, מעל הסף של (.*?) דולר(.*?): 75% הם (.*?) דולר; בגבולות (.*?)–(.*?) דולר מוכרים (.*?) דולר ללילה · לילות: (.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12) { return 'Average per night per traveller: USD ' + currencyName(p1) + ', above the USD ' + currencyName(p2) + ' threshold' + currencyName(p3) + ': 75% is USD ' + currencyName(p4) + '; within USD ' + currencyName(p5) + '–' + currencyName(p6) + ', USD ' + currencyName(p7) + ' per night is deductible · nights: ' + currencyName(p8) + ' · travellers: ' + currencyName(p9) + ' = USD ' + currencyName(p10) + ' · at rate ' + currencyName(p11) + ' = ILS ' + currencyName(p12) + '.'; }],
    [/^מעל 90 לילות: כל הלילות, מהלילה הראשון, לפי (.*?) דולר ללילה(.*?) \(תקרת הסף ללילות 8–90 בשנת (.*?)\) · לילות: (.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7, p8) { return 'Over 90 nights: all nights from the first, at USD ' + currencyName(p1) + ' per night' + currencyName(p2) + ' (the threshold for nights 8–90 in ' + currencyName(p3) + ') · nights: ' + currencyName(p4) + ' · travellers: ' + currencyName(p5) + ' = USD ' + currencyName(p6) + ' · at rate ' + currencyName(p7) + ' = ILS ' + currencyName(p8) + '.'; }],
    [/^ימים: (.*?) · (.*?) דולר ליום \((.*?)\)(.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7, p8) { return 'Days: ' + currencyName(p1) + ' · USD ' + currencyName(p2) + ' per day (' + currencyName(p3) + ')' + currencyName(p4) + ' · travellers: ' + currencyName(p5) + ' = USD ' + currencyName(p6) + ' · at rate ' + currencyName(p7) + ' = ILS ' + currencyName(p8) + '.'; }],
    [/^ימים עם לינה: (.*?) · (.*?) דולר; ימים בלי לינה: (.*?) · (.*?) דולר(.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7, p8, p9) { return 'Days with lodging: ' + currencyName(p1) + ' · USD ' + currencyName(p2) + '; days without lodging: ' + currencyName(p3) + ' · USD ' + currencyName(p4) + currencyName(p5) + ' · travellers: ' + currencyName(p6) + ' = USD ' + currencyName(p7) + ' · at rate ' + currencyName(p8) + ' = ILS ' + currencyName(p9) + '.'; }],
    [/^תקרה: (.*?) דולר ליום(.*?) · ימים: (.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7) { return 'Cap: USD ' + currencyName(p1) + ' per day' + currencyName(p2) + ' · days: ' + currencyName(p3) + ' · travellers: ' + currencyName(p4) + ' = USD ' + currencyName(p5) + ' · at rate ' + currencyName(p6) + ' = ILS ' + currencyName(p7) + '.'; }],
    [/^תקרה: (.*?) דולר לאדם · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪ \(ללא תוספת 25%\)\.$/, function (all, p1, p2, p3, p4, p5) { return 'Cap: USD ' + currencyName(p1) + ' per person · travellers: ' + currencyName(p2) + ' = USD ' + currencyName(p3) + ' · at rate ' + currencyName(p4) + ' = ILS ' + currencyName(p5) + ' (no 25% uplift).'; }],
    [/^([\d.]+) דולר ללילה לנוסע(.*?)$/, function (all, p1, p2) { return 'USD ' + currencyName(p1) + ' per night per traveller' + currencyName(p2); }],
    [/^סף ([\d.]+) דולר, מקסימום ([\d.]+) דולר ללילה לנוסע(.*?)$/, function (all, p1, p2, p3) { return 'Threshold USD ' + currencyName(p1) + ', maximum USD ' + currencyName(p2) + ' per night per traveller' + currencyName(p3); }],
    [/^([\d.]+) דולר ליום עם לינה, ([\d.]+) דולר ליום בלי לינה, לנוסע(.*?)$/, function (all, p1, p2, p3) { return 'USD ' + currencyName(p1) + ' per day with lodging, USD ' + currencyName(p2) + ' per day without lodging, per traveller' + currencyName(p3); }],
    [/^([\d.]+) דולר ליום לנוסע(.*?)$/, function (all, p1, p2) { return 'USD ' + currencyName(p1) + ' per day per traveller' + currencyName(p2); }],
    [/^([\d.]+) דולר לנוסע \(ללא תוספת 25%\)$/, function (all, p1) { return 'USD ' + currencyName(p1) + ' per traveller (no 25% uplift)'; }],
    [/^([\d.]+) דולר לילד לחודש$/, function (all, p1) { return 'USD ' + currencyName(p1) + ' per child per month'; }],
    [/^מקסימום אפשרי: (.*?) דולר ללילה(.*?) · לילות: (.*?) · נוסעים: (.*?) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7) { return 'Maximum possible: USD ' + currencyName(p1) + ' per night' + currencyName(p2) + ' · nights: ' + currencyName(p3) + ' · travellers: ' + currencyName(p4) + ' = USD ' + currencyName(p5) + ' · at rate ' + currencyName(p6) + ' = ILS ' + currencyName(p7) + '.'; }],
    [/^טווח ללילה לנוסע: (.*?)–(.*?) דולר\. התקרה בפועל תלויה בסכום\.$/, function (all, p1, p2) { return 'Range per night per traveller: USD ' + currencyName(p1) + '–' + currencyName(p2) + '. The actual cap depends on the amount.'; }],
    [/^תקרה: (.*?) דולר לילד לחודש · ילדים: (.*?) · חודשים: (.*?) \(ימי הנסיעה: (.*?) × 12 ÷ 365\) = (.*?) דולר · לפי שער (.*?) = (.*?) ₪\.$/, function (all, p1, p2, p3, p4, p5, p6, p7) { return 'Cap: USD ' + currencyName(p1) + ' per child per month · children: ' + currencyName(p2) + ' · months: ' + currencyName(p3) + ' (trip days: ' + currencyName(p4) + ' × 12 ÷ 365) = USD ' + currencyName(p5) + ' · at rate ' + currencyName(p6) + ' = ILS ' + currencyName(p7) + '.'; }],
    [/^המרה ל־([A-Z]{3}): (.*?) ₪ ÷ (.*?) = (.*?) ([A-Z]{3})\.$/, function (all, p1, p2, p3, p4, p5) { return 'Conversion to ' + p1 + ': ILS ' + currencyName(p2) + ' ÷ ' + currencyName(p3) + ' = ' + currencyName(p4) + ' ' + p5 + '.'; }],
    [/^סכום החינוך לילד לחודש בשנת (\d+) \((.*?) דולר\) שוחזר לפי מדד המחירים לצרכן בארה״ב, ולא אומת ממקור רשמי\.$/, function (all, p1, p2) { return 'The education amount per child per month for ' + p1 + ' (USD ' + currencyName(p2) + ') was reconstructed from the US consumer price index and was not verified from an official source.'; }],
    [/^סכום החינוך לילד לחודש בשנת (\d+) \((.*?) דולר\) נלקח מאתרי רואי חשבון ולא ממקור רשמי\.$/, function (all, p1, p2) { return 'The education amount per child per month for ' + p1 + ' (USD ' + currencyName(p2) + ') was taken from accountants’ websites and not from an official source.'; }],
    [/^לשנת (\d+) לא נקבע סכום חינוך: נלקח סכום שנת (\d+) \((.*?) דולר לילד לחודש\)\.$/, function (all, p1, p2, p3) { return 'No education amount is set for ' + p1 + ': the ' + p2 + ' amount (USD ' + currencyName(p3) + ' per child per month) was used.'; }],
    [/^הופק ב־(.*?) · אינו ייעוץ מס\. יש לאמת את הנתונים, התקרות והתוצאות מול רואה חשבון או יועץ מס מוסמך לפני המילוי ואחריו\. · oStat$/, function (all, p1) { return 'Produced ' + currencyName(p1) + ' · Not tax advice. Verify the data, caps and results with a licensed accountant or tax adviser before and after completing this report. · oStat'; }],
    [/^הופק ב־(.*?) · Not tax advice\. Verify the data, caps and results with a licensed accountant or tax adviser before and after completing this report\. · oStat$/, function (all, p1) { return 'Produced ' + currencyName(p1) + ' · Not tax advice. Verify the data, caps and results with a licensed accountant or tax adviser before and after completing this report. · oStat'; }],

    [/^סכום ממומר \((.+)\)$/, 'Converted amount ($1)'],
    [/^(.+) \(מוסכם\)$/, '$1 (agreed)'],
    [/^(.+) \(מדד ידוע במועד ההסכם\)$/, '$1 (known index at signing)'],
    [/^(.+) ← (.+) · מדד בסיס (.+)$/, '$1 → $2 · base index $3'],
    [/^שבוע של (.+)$/, 'Week of $1'],
    [/^(\d+) שורות בטווח שנבחר\. כל שער שפורסם בטווח\. הסדרות אינן רציפות — אין פרסום בסופי שבוע ובחלק מהחגים\.(.*)$/,
      '$1 rows in the selected range. Every rate published in it; the series are not continuous — nothing is published at weekends or on some holidays.$2'],
    [/^(\d+) שורות בטווח שנבחר\. כל שורה היא ממוצע השערים שפורסמו באותה תקופה\.(.*)$/,
      '$1 rows in the selected range. Each row is the average of the rates published in that period.$2'],
    [/^ מוצגות (\d+) השורות הראשונות; הייצוא וההעתקה כוללים את כל הטווח\.$/,
      ' Showing the first $1 rows; the export and the copy cover the whole range.'],
    [/^בחודש (.+), מדד בגין הוא מדד (.+)\. מדד ידוע באותו חודש הוא מדד (.+)\. מדד בגין החודש מתפרסם ב-(.+)$/,
      'In $1, the index for the month is the $2 reading. The known index that month is the $3 reading. The index for $1 is published on $4'],
    [/^(.+)–(.+) · (.+) ₪ לחודש$/, '$1–$2 · $3 ₪ per month'],
    [/^מדד המחירים לצרכן · מדד (.+) = (.+) · מדד (.+) = (.+) \(באותו בסיס\) · מקדם (.+)$/,
      'Consumer price index · index $1 = $2 · index $3 = $4 (same base) · coefficient $5'],
    [/^מדד תשומות הבנייה למגורים · מדד (.+) = (.+) · מדד (.+) = (.+) \(באותו בסיס\) · מקדם (.+)$/,
      'Residential construction inputs price index · index $1 = $2 · index $3 = $4 (same base) · coefficient $5'],
    [/^שער (.+) · לפי השער שפורסם ל־(.+)$/, 'Rate $1 · using the rate published for $2'],
    [/^שער (.+) ב־(.+) = (.+) · ב־(.+) = (.+) · הפרש (.+) ₪$/,
      'Rate $1 on $2 = $3 · on $4 = $5 · difference $6 ₪'],
    [/^(\d+(?:\.\d+)?) שערים שפורסמו$/, '$1 published rates'],
    [/^המדד לחודש (.+) אינו זמין\. הטווח הוא (.+)\.$/,
      'The index for $1 is not available. The available range is $2.'],
    [/^המדד לחודש (.+) (אינו קיים בסדרה|מחוץ לטווח הנתונים)\. הטווח הזמין הוא (.+)\.$/,
      'The index for $1 is unavailable. The available range is $3.'],
    [/^מדד הבסיס לחודש (.+) אינו זמין בסדרה\.$/, 'The base index for $1 is not in the series.'],
    [/^המדד לחודש (.+) טרם פורסם$/, 'The index for $1 has not been published yet'],
    [/^יש להשלים את חודשי תקופת האופציה (\d+)\.$/, 'Complete the months of option period $1.'],
    [/^בתקופת אופציה (\d+) חודש הסיום מוקדם מחודש ההתחלה\.$/,
      'In option period $1 the last month comes before the first.'],
    [/^יש להזין דמי שכירות חודשיים בתקופת אופציה (\d+)\.$/,
      'Enter a monthly rent for option period $1.'],
    [/^תקופת אופציה (\d+)$/, 'Option period $1'],
    [/^תקופת אופציה (\d+) הוסרה\. מספר תקופות האופציה: (\d+)\.$/, 'Option period $1 removed. Number of option periods: $2.'],
    [/^לא ניתן לטעון את (.+)$/, 'Could not load $1'],
    // The currency name is built into the sentence at run time, so it is looked up on its own.
    [/^אין שער ל(.+) לפני (.+)\.$/, function (all, name, date) { return 'No rate for ' + currencyName(name) + ' before ' + date + '.'; }],
    [/^אין נתוני שער עבור (.+)\.$/, function (all, name) { return 'No rate data for ' + currencyName(name) + '.'; }],
    [/^לפי השער שפורסם ל־(.+)$/, 'Using the rate published for $1'],
    [/^מדד ידוע במועד ההסכם: (.+)$/, 'Known index at signing: $1'],
    [/^מדד בסיס מוסכם: (.+)$/, 'Agreed base index: $1'],
    [/^שער ([\d.,]+)$/, 'Rate $1'],   // ILS to ILS has no publication date to add
    [/^שער ל־(.+)$/, 'Rate at $1'],
    [/^שער סוף (\d+)$/, 'Year-end $1'],
    [/^ממוצע (\d+)$/, '$1 average'],
    [/^הופק ב־(.+?) · נתוני מקור: הלשכה המרכזית לסטטיסטיקה ובנק ישראל · oStat$/,
      'Produced $1 · Sources: Israel Central Bureau of Statistics and Bank of Israel · oStat'],
    [/^סך ההפרשים לתשלום:$/, 'Total amount due:'],
    [/^שלב (\d+)$/, 'Step $1'],
    [/^אקסל בעברית — שלב (\d+)$/, 'Excel in Hebrew — step $1'],
    [/^אקסל באנגלית — שלב (\d+)$/, 'Excel in English — step $1'],
    [/^אקסל בעברית — שלב (\d+), תמונה (\d+)$/, 'Excel in Hebrew — step $1, picture $2'],
    [/^אקסל באנגלית — שלב (\d+), תמונה (\d+)$/, 'Excel in English — step $1, picture $2'],
    [/^חודש לא תקין בתקופת אופציה (\d+) — יש להזין חודש ושנה, למשל 7\/2025\.$/, 'Invalid month in option period $1 — enter a month and year, for example 7/2025.'],
    [/^סכומים עדכניים \(מע״מ (.+)%\)$/, 'Current figures (VAT $1%)']
  ];

  OStat.lang = {en: en, enPatterns: enPatterns};
})(window);
