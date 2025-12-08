#!/usr/bin/env python3
"""
Simplified test script for FIR extraction system
Tests extraction rules directly with the provided PDF text content
"""

import json
import logging
import sys
import io
from extractor_rules import extract_known_fields, generate_incident_summary

# Set UTF-8 encoding for stdout
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Raw text content from the FIR PDF (as provided by user)
FIR_TEXT_CONTENT = """
1.
P.S. (पोलीस ठाणे): कासारवडवली
FIR No. (म खबर ): 0440Date and Time of FIR  (म. ख. दिनांक आणण वेळ): 
31/12/2021 14:11 वाजता
District (जिल्हा): ठाणे शहरYear (वष): 2021
2.
S.No. (क्र.)Acts (कायदे)Sections (कलम)
1
भारतीय दंड संहिता १८६० ३४
2
भारतीय दंड संहिता १८६० ४०६
3
भारतीय दंड संहिता १८६० ४२०
FIRST INFORMATION REPORT
     (Under Section 154 Cr.P.C.)
 म खबर विवरण
  (फिर्यादी मजकूरया संदर्भया कलम १५४ विवये)
3.(a)
Occurrence of offence(गुन्ह्याची घटना):
(b)
Information received at P.S. (पोलीस ठाण्यावर माहिती मिळण्याचा):
Date (दिनांक): 
30/12/2021
Time (वेळ): 
13:00 तास 
(c)
General Diary Reference (ठाणे दैनंदिनी संदर्भ):
Date and Time
(दिनांक आणण वेळ): 31/12/2021 
14:11 तास 
Entry No. (नोंद क्र.):  
004
Day (दिवस): गुरूवार 
Date from (दिनांक पासून): 
30/12/2021
Date To (दिनांक पर्यंत): 
30/12/2021
Time Period (कालावधी): १ तास 
Time From (वेळेपासून): 
12:30 तास 
Time To (वेळेपर्यंत): 
13:00 तास 
1
4.
Type of Information (माहितीचा प्रकार): लेखी
5.
Place of Occurrence (घटनास्थळ):
Beat No. (बिट क्र.): 
(c) In case, outside the limit of this Police Station, then  Name of P.S. (पोलीस ठाण्याच्या हद्दीत बाहेर असल्यास, पोलीस ठाण्याचे नाव): 
   
1.
(a) Direction and distance from P.S. (पोलीस ठाण्यापासून दिशा आणि अंतर): उत्तर, 3 कि.मी.
(b) Address (पत्ता): ठाणे शहर ,
1
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

District (State) (जिल्हा (राज्य)):  
6.
Complainant / Informant (तक्रारदार / माहिती देणारा):
(a)
Name (नाव):  अनिल   रमेश  वाकळे
(b)
Father's/Husband's Name (वडिलांचे/पतीचे नाव): 
(c)
Date/Year of Birth (जन्मदिनांक/वर्ष): 
1994 
(d)  Nationality (राष्ट्रीयता):  भारत
(e)
UID No. (यू.आय.डी. क्र.): 
(f)
Passport No. (पासपोर्ट क्र.): 
Place of Issue (दिल्याचे ठिकाण): 
(h)
Occupation (व्यवसाय): 
Date of Issue (दिल्याची तारीख ): 
(i)
Address (पत्ता):
(j)
Phone number (फोन नं.): Mobile (मोबाइल क्र.): 0
S.No. 
(क्र.)
Address Type (पत्ता प्रकार)
Address (पत्ता)::
1
वर्तमान पत्ता01, जी बी रोड ठाणे , समता नगर पालीवाडा, ठाणे 
शहर, पालीवाडा , कासारवडवली , ठाणे शहर, 
महाराष्ट्र, भारत
2
कायमस्वरूपी पत्ता01, जी बी रोड ठाणे , समता नगर पालीवाडा, ठाणे 
शहर, पालीवाडा , कासारवडवली , ठाणे शहर, 
महाराष्ट्र, भारत
(g)ID Details (Ration Card, Voter ID Card, Passport, UID No., Driving License, PAN) 
(ओळखपत्र विवरण (राशन कार्ड,मतदान कार्ड ,पासपोर्ट, यूआईडी सं., ड्राइविंग लायसनस, पैन 
कार्ड))
S. No. 
(क्र.)
ID Type (ओळखपत्राचा प्रकार)ID Number (ओळखपत्र क्रमांक)
2
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

Particulars of properties of interest (संबंधित मालमत्तेचा तपशील):
9.
8.
Reasons for delay in reporting by the complainant / informant ( तक्रारदार/माहिती देणाराकडून 
तक्रार करण्यात आलेल्या विलंबाची कारणे ):
7.
Details of known / suspected / unknown accused with full particulars (आज / संशयित / अज्ञात 
आरोपीचे संपूर्ण तपशील):
 
S. No. 
(क्र.) 
Name (नाव)Alias (उपनाव)
Relative's Name 
(नातेवाईकाचे नाव)
Present Address(वर्तमान 
(पत्ता))
1
करण  अमत  
बिसोडे
1. 205,जी बी रोड 
ठाणे,चौकीदार 
अलाझा,Town/Village (शहर / 
गाव): मलंगगडरो 
कळ्याण,Tehsil (तहसील): 
गणेश चौक,Police Station 
(पोलीस ठाणे): 
कासारवडवली,District (जिल्हा): 
ठाणे शहर,State (राज्य): 
महाराष्ट्र,भारत
2
अतुल  कुमार 
वमाड
1. Town/Village (शहर / गाव): 
ठाणे शहर,Tehsil (तहसील): 
Police Station (पोलीस ठाणे): 
कासारवडवली,District (जिल्हा): 
ठाणे शहर,State (राज्य): 
महाराष्ट्र,भारत
3
मिजीत    ससंग1. Town/Village (शहर / गाव): 
ठाणे शहर,Tehsil (तहसील): 
Police Station (पोलीस ठाणे): 
कासारवडवली,District (जिल्हा): 
ठाणे शहर,State (राज्य): 
महाराष्ट्र,भारत
Accused More Than (अधिक आरोपी एका पेक्षा जास्तिल झाल्यास संबंधित): 0
3
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

S. No. 
(क्र.)
Propertty Category 
(मालमत्ता वर्ग)
Property Type 
(मालमत्ता प्रकार)
Description 
(विवरण)
Value(In 
Rs/-)  मूल्य 
(रु. मते)
12.
First Information contents (पहिली माहिती तथ्य):
मी कु. अनिल रमेश वाकळे वय 27 वर्ष, व्यवसाय-डेलिवरी बॉय, राह. १ नं. 01, चौकीदाराचे घर, 
हार्डसी टॉयलेट्सच्या बाजूला,समता नगर पालीवाडा, घोडबंदर रोड, ठाणे. मोबा. 
7039699798 समक्ष पोलीस ठाण्यात हजर राहून 
त्यांना सल्ला 
सल्ला देतो की, मी दिवसभरात 
माझे कुटुंबासाठी पैसे कमावण्यासाठी जाते. मी रिक्शा रिक्शा लाईटनिंग मध्ये काम 
करण्यासाठी असतो, रिक्शा रिक्शा लाईटनिंगत डिलीवरी करण्याच्या शॉपिंगच्या शॉपिंगच्या वेळी  
डेलीवरी 
करण्याचे काम मी करतो. रिक्शा रिक्शा लाईटनिंगचे शॉपिस डिलीवरी हा.सल. या ठिकाणी आहे, तेथे 
सदर डेलीवरीचे सामान घेऊन 
गाहकांना घरपोच डेलीवरी 
करतो. सदर डेलीवरी करण्यासाठी मी दररोज सो_ि
सार कामावर 
जात असतो, सदर डेलीवरी करीता मोटार सायकलचा वापर करतो. ज्या दिवशी 30/12/2021 
रोजी सकाळी 09.30 वाजत्यास 
मी नेहमीप्रमाणे, मोटार सायकल घेऊन मे  
शॉपिस 
हार्ड, जी. बी. रोड, ठाणे या ठिकाणी जाऊन डेलीवरीचे सामान घेऊन 
गाहकांना डेलीवरी 
करण्याकरीता निघालो. सदर डेलीवरीच्या वेळी 
 गाहकांना देवून 
तं  
तंत करत, सकाळी 10.30 वा. 
सकाळास, सोलिटेअर बिल्डिंग, हरानंदाटी प्लॉट या ठिकाणी येऊन, सदर डीलरातील शॉप 
असते, फका कारंग वेळीचे सामानावर राजस्वर या गाहकाचा 
तं  
नाव व पत्ता सांगितले, 
जाहाला डिलीवरी कंपनी   
रहीत झालेल्या शॉप कोड क्रमांकासमोरील कलवाडी संपर्क केला 
असता, राजस्वर तावासमे तो बाहेर असल्याचे सांगितले, फक-हदड तासात डोहचतो असे 
सांगितले. मी डुहा तर गाहकंची शॉपची डेलीवरी करण्यासाठी गेलो. द  
गरी 12.30 
वाजत्यास 
सकाळास, डुहा राजस्वर तावासमा माझा मोबा_ल क्रमांक 7039699798 यावर 
फोन आला व फोनमध्ये मला भ  
मी फकर, हरानंदाटी प्लॉट, जी. बी. रोड, ठाणे या ठिकाणी बोलवले.  
फयाप्रमाणे मी तेथे गेलो असता, तेथे दोन अनोखी म  
ले, फका तावासमे कारया व द  
स-या तावासमे  
फॅवज्या रंगाचे टाटस 
डीलराईत केले होते. त्यांचे शॉपची किं  
मत 44900/-रु. व त्याचा कारंग  
जय डी नं. FMPC1625784561  या प्रमाणे होते. फॅवज्या रंगाचे टी सट घातलेल्या म  
लाईे मला 
डेलीवरीची रोख रक्कम (कश) हदली, तरंत
सदर डेलीवरीची रक्कम मोठी असल्याईे, व ते 
रक्कयावरच डेलीवरी घेत असल्याईे, मी त्यांकडे डताजणी करण्यासाठी जयडी काडा मागतले 
10.
Total value of property (In Rs/-)  मालमत्तेचे एकूण मूल्य (रु. मते) :  
11.
Inquest Report / U.D. case No., if any (मृत्युविषयण विवाल/अकस्मात मृ  
ऩय  
ू  प्रकाण क्र. जखी 
असल्यास):
S. No. 
(क्र.)
UIDB Number (यू.आय.डी.बि.)
4
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

असता, फॅवज्या रंगाचे टाटस डीलराईत केलेल्या तावासमे त्याचे अतुल कुमार 
वमाड तावाचे काडा 
दाखवले. तरंत  
  डेलीवरीवर राजस्वर ताव असल्याईे, सदर तावाचे जयडी काडा दाखवा असे सांगितले, 
मी डुओसे मोजत असतांना, कारया रंगाचे टाटस डीलराईत केलेल्या तावासमे माझे किक्त मोटार 
सायकलवर ठेवलेले वरील शॉपचे पासल घेऊन 
जयडी काडा जणन्यासाठी काही अंतरावर 
असलेल्या माठती डिलीवरी कारकडे गेला व ते शॉप कारमते बसलेल्या तावाकडे हदले. फॅवज्या 
रंगाचे टी सट डीलराईत केलेल्या तावासमे मला हदलेले डुओसे शॉपच्या किं  
मतीपेठा कमी असल्याईे, 
मी डुहा सदर घेतलेले डुओसे त्याला पैसे केले व शॉप पैसे मागवले. त्यावेळी फॅवज्या टी सट 
डीलराईत केलेल्या तावासमे राहलेले पैसे घेऊन 
येतो असे सांगितले तो कारमते  
निघून 
गेला. त्याखर 
कारया रंगाचे टाटस डीलराईत केलेला ताव शॉपचे डेलीवरी पासल घेऊन 
जला, असता, सदर 
पासलवर मला द  
सरी ७चकटी ७चटकवायचे संषय जणरे, सदर तावास मी अडवून 
ठेवले व 
मी लागलीच सदर घटनेची माहिती डिलीवरीचे शॉपिस सलडर नामे असभम  
उय ग  
ठता, समग जत  
शमा, संचि यादव यांना हदली असता, ते तात्काळ जणरे जाही सदर तावास पोलीस ठाण्यात 
घेऊन 
जलो. त्यावेळी पोलीसांनी सदर तावास ताव पत्ता विचारले असता, त्याचे ताव करण अम  
त 
बिसोडे वय 25 वर्ष, राह. चौकीदार अलाझा, ठलट नंबर 205, काका ढाबा गणेश चौक, मलंगगड 
रोड, कळ्याण असे असल्याचे सांगितले, तसेच त्याचेकडे त्याचे सोबत असलेल्या दोन तावांची 
चौकषी केली असता, त्यांनी सांगितले कि, फॅवज्या रंगाचे टी सट घातलेल्या तावाचे ताव अतुल 
कुमार वमाड व डिलीवरी कारमते बसलेल्या तावाचे ताव मिजीत ससंग असे सांगितले. तसेच ते शॉप जडी कडी घालले असता, त्यामते साबणांच्या वडया घाल केलेल्या हदस  
जणरे. 
त्यावेळी जमचा शॉपिस सलडर असभमउय  
 ग  
ठता यांचे शॉपवरील कारंग  
जय डी वरि कारंगमते  
वेळी 
 टेस केली असता, त्यामते अड्ल कडीचे जमाट वच होते ही माहिती समझाली. त्यावेळी 
माझी खाती झाली कि, माझी डसवण  
क झाली ही.  तरी हदिांक 30/12/2021 रोजी द  
गरी 12.30 
वाजत्यास 
सकाळास, भ  
मी फकर, फेज-1 मेगे गेट, हरानंदाटी प्लॉट, पालीवाडा, जी. बी. रोड, 
ठाणे या ठिकाणी मी डिलीवरी शॉपिंगची शॉप 
कारंग  
जय डी नं. FMPC1625784561, 
किं  
मत 44900/-रु. ही शॉप  
प्रमाणे डेलीवरी करती असतांना, ताव नामे 1) करण अम  
त बिसोडे 
2) अतुल कुमार वमाड व 3) मिजीत ससंग यांची जकसांत संगठामत कडी, वरील शॉपच्या 
वेळी  
या किं  
मतीपेठा कमी पैसे देवून, मला बोलण्यात ग  
तंव  
ऩी माझी डजर च  
कव  
डी वरील शॉपचे 
डेलीवरी पासल माझे  
स  
डि द  
र डेव  
ऩी, त्यामती अड्ल कडीचे जमाट वच काढून 
व त्याघजी 
साबणांच्या वड्या असलेले कारंग ठेवून माझी डसवण  
क कडी जेतवतांच्या शॅयदयासाठी अंहार 
केलेला ही. हण  
ऩी माझी वर डम  
द तावांवर कायदेसर तआर ही.           माझा वरिल 
जबाब काल हदिांक 30/12/2021 रोजी घेण्यात जला अस  
डी पोलीस इश्टेशीचे ,संगणक प्रणाली बंद 
डडयाईे जया हदिांक 31/12/2021रोजी माझे समक्ष दाखल करण्यात येत ही माझी वरील 
शॉयद मराठ्यत सलहीली अस  
डी, मी वाचून 
घालहली. ती माझे सांगणेप्रमाणे बरोबर व खरी ही.  
13.
5
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

Action taken: Since the above information reveals commission of offence(s) u/s as 
mentioned at Item No. 2.
(केलेली कारवाई बाब क्र.२ मते नमू  
ि केलेल्या कलमावये वरील विवरणावरण अपराध दिसून 
आयाम  
ऩी):
(1)
Registered the case and took up the investigation (अपराध नोंदवले आणि तपासाचे काम 
घेतले):  RAJESH KALYANAPPA BABSHETTY (पोलीस निरीक्षक) or (किंमवा): 
(2)
(3)
Directed (Name of I.O.) (तपास अधिका-याचे नाव): Rank (पद): 
No. (क्र.):         to take up the Investigation (तपास कार्याचे अधिकार दिले) or 
(किंमवा)
Refused investigation due to (का कारणामते तपास कार्यास नकार दिला):          
 or (किंमवा)
(4)
Transferred to P.S. (गुहा ि  
ू सडीकिे पाठवला असल्यास को पोलीस ठाण्याचे नाव): 
District (जिल्हा): 
on point of jurisdiction (अधिकार्याच्या 
अधिकारक्षेत्राला ).
F.I.R. read over to the complainant / informant, admitted to be correctly recorded 
and a copy given to the complainant /informant, free of cost. (पहिली खबर 
तक्रारदाराला/खबरीला वाचून 
ढाखवली, बोबक नोंदवली असल्याचे प्रमाणे माग्य के ले आणण 
तक्रारदाराला/खबरीला खबरीची प्रति मोफक दिली)
R.O.A.C. (आक.ज.ए.सि.)
14.
Signature / Thumb impression
of the complainant / informant 
(तक्रारदाराचि/खबर डेणा-याचि 
सही/अंगठा)
Signature of Officer in charge, Police 
Station (ठाणे अभारी अधिका-याचि 
सहीठा)
Name (नाव): RAJESH 
KALYANAPPA BABSHETTY
Rank (पद): I (Inspector)
No. (क्र.): PBMH54368
Date and time of dispatch to the court (न्यायालयाला पाठवण्याची तारीख व वेळ):
15.
Attachment to item 7 of First Information Report (पहिली खबरीला जोडण)
6
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

S. No. 
(क्र) 
 )
Sex 
(लिंग)
Date / Year 
Of Birth  
(ज्ञम जाणीख/ 
वर्ष)
Build (बांधा)
Heigh
t 
(cms) 
(उंची(से  
ि.मि)
Complexion 
(रंग)
Identification Mark(s)  
(ओळखिीचा ख  
ना)
1234567
1
पुरुष
1996-    
                
चेचक: क्र.  
2
पुरुष
1996-    
                
चेचक: क्र.  
3
पुरुष
1995-    
                
चेचक: क्र.  
Deformities / 
Peculiarities (र यंग / 
वैलिंशच टये)
Teeth (दांत)Hair (केस)Eye (डोळे)
Habit(s)
(सवयी)
Dress Habit 
(s)  (पोषाखांची 
सवयी)
8910111213
                 
                 
                 
Language/Dia
lect 
(भाषा/बोली)
  Place of (चे ठिकाण)Others (इतर)
Burn Mark 
(भाजांच्या 
ख  
ना)
Leucoderm
a (कोड)
Mole 
(नाळ)
Scar (इण)
Tattoo 
(गोळण)
14151617181920
Physical features, deformities and other details of the suspect/accused: ( If known / seen )
(संशयित/आरोपीचे (माहित \सलेया/दाखलेया) शारिरीक वैलिंशच टये, र यंग आणण इतर तपशील)   
7
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)

These fields will be entered only if complainant/informant gives any one or more particulars about 
the suspect/accused.
(जक तक्रारदार/माहिती डेणा-याने संशयित/आरोपीविषयि एक किं  
वा जा पेक्षा अधिक तपशील दिला यास 
फळ 
याठिल ठकांची नोंद घेतली जाईल)
8
I.I.F.-I (एकीकृत अपराध विवरण फॉर्म - १)
N.C.R.B (एन.सी.आर.बी)
"""

def test_extraction_direct():
    """Test extraction rules directly with the provided text content"""
    
    try:
        logger.info("Testing FIR extraction with direct text content...")
        
        # Extract fields using the current rules
        result = extract_known_fields(FIR_TEXT_CONTENT)
        
        # Generate summary
        summary = generate_incident_summary(result)
        
        # Print results
        print("\n" + "="*80)
        print("FIR EXTRACTION TEST RESULTS (Direct Text)")
        print("="*80)
        
        # Basic Information
        print(f"\nBASIC INFORMATION:")
        print(f"   FIR No: {result.get('fir_no', 'Not found')}")
        print(f"   Date: {result.get('fir_date', 'Not found')}")
        print(f"   Time: {result.get('fir_time', 'Not found')}")
        print(f"   Police Station: {result.get('police_station', 'Not found')}")
        print(f"   District: {result.get('district', 'Not found')}")
        print(f"   Year: {result.get('year', 'Not found')}")
        
        # Complainant Details
        print(f"\nCOMPLAINANT DETAILS:")
        print(f"   Name: {result.get('complainant_name', 'Not found')}")
        print(f"   Father/Husband Name: {result.get('complainant_father_name', 'Not found')}")
        print(f"   DOB: {result.get('complainant_dob', 'Not found')}")
        print(f"   Phone: {result.get('complainant_phone', 'Not found')}")
        print(f"   Nationality: {result.get('complainant_nationality', 'Not found')}")
        print(f"   Occupation: {result.get('complainant_occupation', 'Not found')}")
        
        # Show addresses in a safer way
        current_addr = result.get('current_address', '')
        if current_addr:
            print(f"   Current Address: {current_addr[:50]}...")
        else:
            print(f"   Current Address: Not found")
            
        permanent_addr = result.get('permanent_address', '')
        if permanent_addr:
            print(f"   Permanent Address: {permanent_addr[:50]}...")
        else:
            print(f"   Permanent Address: Not found")
        
        # Legal Sections
        print(f"\nLEGAL SECTIONS:")
        acts_sections = result.get('acts_and_sections', [])
        if acts_sections:
            for section in acts_sections:
                serial = section.get('serial_no', 'N/A')
                act = section.get('act', 'N/A')
                sec = section.get('section', 'N/A')
                print(f"   {serial}: {act} - Section {sec}")
        else:
            print("   No legal sections found")
        
        # Accused Information
        print(f"\nACCUSED DETAILS:")
        accused_list = result.get('accused_details', [])
        if accused_list:
            for i, accused in enumerate(accused_list, 1):
                name = accused.get('name', 'Not found')
                addr = accused.get('address', 'Not found')
                print(f"   {i}. Name: {name}")
                if len(addr) > 50:
                    addr = addr[:50] + "..."
                print(f"      Address: {addr}")
        else:
            print("   No accused details found")
        
        # Incident Summary
        print(f"\nINCIDENT SUMMARY:")
        if summary:
            print(f"   {summary[:100]}...")
        else:
            print("   No summary available")
        
        # First Information Contents
        first_info_content = result.get('first_information_contents', '')
        if first_info_content:
            print(f"\nFIRST INFORMATION CONTENTS:")
            print(f"   {first_info_content[:100]}...")
        
        # Processing metadata
        total_fields = len(result)
        non_empty_fields = len([v for v in result.values() if v])
        extraction_percentage = (non_empty_fields / total_fields) * 100 if total_fields > 0 else 0
        
        print(f"\nEXTRACTION STATISTICS:")
        print(f"   Total Fields: {total_fields}")
        print(f"   Successfully Extracted: {non_empty_fields}")
        print(f"   Extraction Percentage: {extraction_percentage:.1f}%")
        
        # Fields that are still missing
        missing_fields = [field for field, value in result.items() if not value]
        if missing_fields:
            print(f"\nMISSING FIELDS ({len(missing_fields)}):")
            for field in missing_fields[:10]:  # Show first 10 missing fields
                print(f"   - {field}")
            if len(missing_fields) > 10:
                print(f"   ... and {len(missing_fields) - 10} more")
        
        print("\n" + "="*80)
        
        # Save detailed results to file
        detailed_result = {
            "success": True,
            "extraction_method": "rule_based_direct_text",
            "extracted_data": result,
            "incident_summary": summary,
            "statistics": {
                "total_fields": total_fields,
                "extracted_fields": non_empty_fields,
                "extraction_percentage": extraction_percentage,
                "missing_fields_count": len(missing_fields)
            }
        }
        
        with open("test_results_direct.json", "w", encoding="utf-8") as f:
            json.dump(detailed_result, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Direct text test completed. Extraction percentage: {extraction_percentage:.1f}%")
        logger.info("Test results saved to test_results_direct.json")
        
        return detailed_result
        
    except Exception as e:
        logger.error(f"Direct text test failed: {e}")
        print(f"Test failed: {e}")
        return None

if __name__ == "__main__":
    print("Starting FIR Extraction System Test (Direct Text)")
    print("="*60)
    
    result = test_extraction_direct()
    
    if result:
        print(f"\nTest completed successfully!")
        print(f"Current extraction accuracy: {result['statistics']['extraction_percentage']:.1f}%")
        print("Check test_results_direct.json for detailed output")
    else:
        print("\nTest failed!")
    
    print("\n" + "="*60)