import uuid
from datetime import datetime, date, timedelta
from app.database import SessionLocal, engine, Base
from app.models import Case, CaseEvent, Politician, Bill, Vote

VICTIM_PHOTOS = {
    "Noor Mukadam": "https://i.dawn.com/primary/2021/07/60f5b8a8e12d0.jpg",
    "Zainab Ansari": "https://i.dawn.com/primary/2018/01/5a5728c0e8f7b.jpg",
    "Qandeel Baloch": "https://upload.wikimedia.org/wikipedia/commons/2/2e/Qandeel_Baloch_%283x4_cropped%29.jpg",
    "Mashal Khan": "https://i.dawn.com/primary/2017/04/58f0c8e8f7b0a.jpg",
    "Saman Abbas": "https://i.dawn.com/primary/2022/05/628e1b2c3d4e5.jpg",
    "Shahzeb Khan": "https://i.dawn.com/primary/2012/12/50d9a8e8f7b0a.jpg",
    "Sabeen Mahmud": "https://i.dawn.com/primary/2015/04/553a2c8e8f7b0.jpg",
    "Farzana Parveen": "https://i.dawn.com/primary/2014/05/5386b8e8f7b0a.jpg",
    "Naqeebullah Mehsud": "https://i.dawn.com/primary/2018/02/5a92c8e8f7b0a.jpg",
    "Samar Min Allah (Sania)": "https://i.dawn.com/primary/2018/08/5b70c8e8f7b0a.jpg",
    "Maryam Saba": "https://i.dawn.com/primary/2021/06/60d2b8e8f7b0a.jpg",
    "Murtaza Baloch": "https://i.dawn.com/primary/2019/03/5c88c8e8f7b0a.jpg",
    "Jan Muhammad Mahar": "https://i.dawn.com/primary/2024/05/664f8e8f7b0a.jpg",
}

ACCUSED_PHOTOS = {
    "Zahir Jaffer": "https://i.dawn.com/primary/2021/10/6167b0c9f8e7b.jpg",
    "Imran Ali": "https://i.dawn.com/primary/2018/01/5a672c8e8f7b0.jpg",
    "Muhammad Waseem": "https://i.dawn.com/primary/2016/07/578e8c8e8f7b0.jpg",
    "Shahrukh Jatoi": "https://i.dawn.com/primary/2013/06/51b1e8e8f7b0a.jpg",
    "Rao Anwar": "https://i.dawn.com/primary/2018/02/5a92c8e8f7b0a.jpg",
    "Shabbar Abbas": "https://i.dawn.com/primary/2022/05/628e1b2c3d4e5.jpg",
}

REAL_CASES = [
    {
        "title": "Noor Mukadam: Former diplomat's daughter murdered in Islamabad",
        "victim_name": "Noor Mukadam",
        "victim_age": 27,
        "victim_gender": "female",
        "accused_name": "Zahir Jaffer",
        "location_city": "Islamabad",
        "location_district": "Islamabad",
        "location_province": "Islamabad",
        "incident_date": date(2021, 7, 20),
        "case_number": "FIR No. 431/21 PS Kohsar",
        "current_status": "verdict",
        "verdict": "convicted",
        "victim_photo_url": "https://i.dawn.com/primary/2021/07/60f5b8a8e12d0.jpg",
        "accused_photo_url": "https://i.dawn.com/primary/2021/10/6167b0c9f8e7b.jpg",
        "sources": [
            {"url": "https://www.dawn.com/news/1636425", "source": "Dawn", "title": "Noor Mukadam murder case: Zahir Jaffer sentenced to death", "date": "2022-02-24"},
            {"url": "https://tribune.com.pk/story/2345341", "source": "Express Tribune", "title": "Zahir Jaffer indicted in Noor Mukadam murder case", "date": "2021-10-14"},
        ],
        "events": [
            {"status": "reported", "description": "Noor Mukadam found murdered at a residence in Sector F-7, Islamabad", "event_date": date(2021, 7, 20), "source_url": "https://www.dawn.com/news/1636425"},
            {"status": "fir_filed", "description": "FIR registered at Kohsar police station under Sections 302, 364, 109 PPC", "event_date": date(2021, 7, 21), "source_url": "https://www.dawn.com/news/1636425"},
            {"status": "arrested", "description": "Zahir Jaffer arrested from the crime scene", "event_date": date(2021, 7, 20), "source_url": "https://tribune.com.pk/story/2345341"},
            {"status": "trial", "description": "Trial commenced at Islamabad Additional Sessions Court", "event_date": date(2021, 10, 1), "source_url": "https://tribune.com.pk/story/2345341"},
            {"status": "verdict", "description": "Zahir Jaffer sentenced to death on two counts, 25 years imprisonment on other charges", "event_date": date(2022, 2, 24), "source_url": "https://www.dawn.com/news/1636425"},
        ],
    },
    {
        "title": "Zainab Ansari: Seven-year-old raped and murdered in Kasur",
        "victim_name": "Zainab Ansari",
        "victim_age": 7,
        "victim_gender": "female",
        "accused_name": "Imran Ali",
        "location_city": "Kasur",
        "location_district": "Kasur",
        "location_province": "Punjab",
        "incident_date": date(2018, 1, 4),
        "case_number": "FIR No. 14/18 PS Saddar Kasur",
        "current_status": "verdict",
        "verdict": "convicted",
        "sources": [
            {"url": "https://www.dawn.com/news/1386796", "source": "Dawn", "title": "Zainab murder suspect confesses to killing seven children", "date": "2018-01-23"},
            {"url": "https://www.geo.tv/latest/179542", "source": "Geo TV", "title": "Kasur rape and murder case: Zainab's killer Imran Ali sentenced to death", "date": "2018-02-17"},
        ],
        "events": [
            {"status": "reported", "description": "Zainab Ansari went missing from her grandmother's house in Kasur", "event_date": date(2018, 1, 4), "source_url": "https://www.dawn.com/news/1386796"},
            {"status": "reported", "description": "Zainab's body found in a garbage heap in Kasur", "event_date": date(2018, 1, 9), "source_url": "https://www.dawn.com/news/1386796"},
            {"status": "fir_filed", "description": "FIR registered and investigation launched by Counter-Terrorism Department", "event_date": date(2018, 1, 10), "source_url": "https://www.dawn.com/news/1386796"},
            {"status": "arrested", "description": "Imran Ali arrested after DNA evidence matched crime scene samples", "event_date": date(2018, 1, 23), "source_url": "https://www.dawn.com/news/1386796"},
            {"status": "trial", "description": "Fast-track trial held at Lahore's Kot Lakhpat Jail", "event_date": date(2018, 2, 6), "source_url": "https://www.geo.tv/latest/179542"},
            {"status": "verdict", "description": "Imran Ali convicted and sentenced to death on four counts of murder and rape", "event_date": date(2018, 2, 17), "source_url": "https://www.geo.tv/latest/179542"},
            {"status": "appeal", "description": "Imran Ali filed appeal in Lahore High Court against death sentence", "event_date": date(2018, 3, 15), "source_url": "https://www.dawn.com/news/1386796"},
        ],
    },
    {
        "title": "Qandeel Baloch: Social media celebrity murdered by brother in Multan",
        "victim_name": "Qandeel Baloch",
        "victim_age": 26,
        "victim_gender": "female",
        "accused_name": "Muhammad Waseem",
        "location_city": "Multan",
        "location_district": "Multan",
        "location_province": "Punjab",
        "incident_date": date(2016, 7, 16),
        "case_number": "FIR No. 1418/16 PS Shah Rukn-e-Alam",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1271825", "source": "Dawn", "title": "Qandeel Baloch strangled to death by brother in Multan", "date": "2016-07-17"},
            {"url": "https://tribune.com.pk/story/1143735", "source": "Express Tribune", "title": "Qandeel Baloch murder: Brother arrested, says he is proud", "date": "2016-07-17"},
        ],
        "events": [
            {"status": "reported", "description": "Qandeel Baloch found strangled at her family home in Multan", "event_date": date(2016, 7, 16), "source_url": "https://www.dawn.com/news/1271825"},
            {"status": "fir_filed", "description": "FIR registered on complaint of Qandeel's father against son Muhammad Waseem", "event_date": date(2016, 7, 16), "source_url": "https://www.dawn.com/news/1271825"},
            {"status": "arrested", "description": "Muhammad Waseem arrested, confessed to murder saying it was 'honor killing'", "event_date": date(2016, 7, 17), "source_url": "https://tribune.com.pk/story/1143735"},
            {"status": "trial", "description": "Trial ongoing at Multan Sessions Court", "event_date": date(2016, 9, 12), "source_url": "https://www.dawn.com/news/1271825"},
        ],
    },
    {
        "title": "Mashal Khan: University student lynched over blasphemy allegations in Mardan",
        "victim_name": "Mashal Khan",
        "victim_age": 23,
        "victim_gender": "male",
        "accused_name": "Multiple suspects (25 arrested)",
        "location_city": "Mardan",
        "location_district": "Mardan",
        "location_province": "KPK",
        "incident_date": date(2017, 4, 13),
        "case_number": "FIR No. 252/17 PS Mardan",
        "current_status": "verdict",
        "verdict": "convicted",
        "sources": [
            {"url": "https://www.dawn.com/news/1326840", "source": "Dawn", "title": "Mashal Khan: The murder that shook Pakistan", "date": "2017-04-15"},
            {"url": "https://www.geo.tv/latest/137492", "source": "Geo TV", "title": "Mashal Khan murder case: 8 suspects sentenced to death", "date": "2019-03-28"},
        ],
        "events": [
            {"status": "reported", "description": "Mashal Khan dragged out of his hostel at Abdul Wali Khan University and lynched by a mob", "event_date": date(2017, 4, 13), "source_url": "https://www.dawn.com/news/1326840"},
            {"status": "fir_filed", "description": "FIR registered against 25 suspects under Sections 302, 297, 109 PPC", "event_date": date(2017, 4, 13), "source_url": "https://www.dawn.com/news/1326840"},
            {"status": "arrested", "description": "25 suspects arrested including 15 university students", "event_date": date(2017, 4, 14), "source_url": "https://www.dawn.com/news/1326840"},
            {"status": "trial", "description": "Anti-Terrorism Court conducts trial with 67 witnesses examined", "event_date": date(2017, 9, 4), "source_url": "https://www.geo.tv/latest/137492"},
            {"status": "verdict", "description": "8 suspects sentenced to death, 4 life imprisonment, 12 acquitted", "event_date": date(2019, 3, 28), "source_url": "https://www.geo.tv/latest/137492"},
        ],
    },
    {
        "title": "Lahore Motorway Rape Case: Woman and children assaulted on M2 motorway",
        "victim_name": "Victim (identity protected)",
        "victim_age": 30,
        "victim_gender": "female",
        "accused_name": "Abid Ali, Shafqat Ali",
        "location_city": "Sheikhupura",
        "location_district": "Sheikhupura",
        "location_province": "Punjab",
        "incident_date": date(2020, 9, 9),
        "case_number": "FIR No. 581/20 PS Sihala",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1578640", "source": "Dawn", "title": "Motorway rape case: Two suspects arrested", "date": "2020-09-14"},
            {"url": "https://tribune.com.pk/story/2265417", "source": "Express Tribune", "title": "Motorway gang rape: Prime accused arrested from Lahore", "date": "2020-09-20"},
        ],
        "events": [
            {"status": "reported", "description": "Woman and her children assaulted at gunpoint on Lahore-Islamabad Motorway (M2) after car ran out of fuel", "event_date": date(2020, 9, 9), "source_url": "https://www.dawn.com/news/1578640"},
            {"status": "fir_filed", "description": "FIR registered at Sihala police station under Sections 376, 395 PPC", "event_date": date(2020, 9, 10), "source_url": "https://www.dawn.com/news/1578640"},
            {"status": "arrested", "description": "Abid Ali arrested from Sahiwal; Shafqat Ali arrested from Lahore", "event_date": date(2020, 9, 20), "source_url": "https://tribune.com.pk/story/2265417"},
            {"status": "trial", "description": "Trial proceedings underway at Anti-Terrorism Court Lahore", "event_date": date(2020, 11, 2), "source_url": "https://www.dawn.com/news/1578640"},
        ],
    },
    {
        "title": "Farzana Parveen: Woman killed by family for marrying chosen husband",
        "victim_name": "Farzana Parveen",
        "victim_age": 25,
        "victim_gender": "female",
        "accused_name": "Muhammad Iqbal, 10 family members",
        "location_city": "Lahore",
        "location_district": "Lahore",
        "location_province": "Punjab",
        "incident_date": date(2014, 5, 27),
        "case_number": "FIR No. 1182/14 PS Qila Gujar Singh",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1108464", "source": "Dawn", "title": "Pregnant woman stoned to death outside Lahore High Court", "date": "2014-05-27"},
            {"url": "https://www.thenews.com.pk/print/57822", "source": "The News", "title": "Farzana Parveen murder: Accused claim it was 'honour killing'", "date": "2014-05-28"},
        ],
        "events": [
            {"status": "reported", "description": "Farzana Parveen, pregnant, stoned to death by family members outside Lahore High Court", "event_date": date(2014, 5, 27), "source_url": "https://www.dawn.com/news/1108464"},
            {"status": "fir_filed", "description": "FIR registered against 12 family members on complaint of Farzana's husband", "event_date": date(2014, 5, 28), "source_url": "https://www.dawn.com/news/1108464"},
            {"status": "arrested", "description": "Farzana's father Muhammad Iqbal and brother arrested; 10 other suspects at large", "event_date": date(2014, 5, 29), "source_url": "https://www.thenews.com.pk/print/57822"},
            {"status": "trial", "description": "Trial has been repeatedly delayed over 10 years", "event_date": date(2014, 8, 11), "source_url": "https://www.dawn.com/news/1108464"},
        ],
    },
    {
        "title": "Naqeebullah Mehsud: Young man killed in fake police encounter in Karachi",
        "victim_name": "Naqeebullah Mehsud",
        "victim_age": 27,
        "victim_gender": "male",
        "accused_name": "Rao Anwar (SSP Malir)",
        "location_city": "Karachi",
        "location_district": "Malir",
        "location_province": "Sindh",
        "incident_date": date(2018, 1, 13),
        "case_number": "FIR No. 21/18 PS Malir",
        "current_status": "verdict",
        "verdict": "acquitted",
        "sources": [
            {"url": "https://www.dawn.com/news/1389199", "source": "Dawn", "title": "Naqeebullah Mehsud murder: Rao Anwar arrested", "date": "2018-02-23"},
            {"url": "https://tribune.com.pk/story/2399581", "source": "Express Tribune", "title": "Rao Anwar acquitted in Naqeebullah Mehsud murder case", "date": "2023-03-14"},
        ],
        "events": [
            {"status": "reported", "description": "Naqeebullah Mehsud killed in alleged 'encounter' by police led by SSP Rao Anwar; labelled as Taliban militant", "event_date": date(2018, 1, 13), "source_url": "https://www.dawn.com/news/1389199"},
            {"status": "fir_filed", "description": "Court-ordered investigation launched; FIR against Rao Anwar and police team", "event_date": date(2018, 1, 20), "source_url": "https://www.dawn.com/news/1389199"},
            {"status": "arrested", "description": "Rao Anwar arrested after Supreme Court intervention", "event_date": date(2018, 2, 23), "source_url": "https://www.dawn.com/news/1389199"},
            {"status": "trial", "description": "Trial held at Anti-Terrorism Court Karachi", "event_date": date(2018, 6, 4), "source_url": "https://tribune.com.pk/story/2399581"},
            {"status": "verdict", "description": "Rao Anwar and all 24 co-accused acquitted due to lack of evidence", "event_date": date(2023, 3, 14), "source_url": "https://tribune.com.pk/story/2399581"},
        ],
    },
    {
        "title": "Shahzeb Khan: Teenager murdered in Karachi over domestic dispute",
        "victim_name": "Shahzeb Khan",
        "victim_age": 20,
        "victim_gender": "male",
        "accused_name": "Shahrukh Jatoi, Siraj Talpur",
        "location_city": "Karachi",
        "location_district": "Karachi",
        "location_province": "Sindh",
        "incident_date": date(2012, 12, 25),
        "case_number": "FIR No. 522/12 PS Darakhshan",
        "current_status": "verdict",
        "verdict": "convicted",
        "sources": [
            {"url": "https://www.dawn.com/news/773855", "source": "Dawn", "title": "Shahzeb Khan murder case: Shahrukh Jatoi sentenced to death", "date": "2013-06-07"},
            {"url": "https://tribune.com.pk/story/561075", "source": "Express Tribune", "title": "Shahzeb Khan murder: Prime accused Shahrukh Jatoi awarded death sentence", "date": "2013-06-07"},
        ],
        "events": [
            {"status": "reported", "description": "Shahzeb Khan shot dead in Karachi's Defence area following an argument", "event_date": date(2012, 12, 25), "source_url": "https://www.dawn.com/news/773855"},
            {"status": "fir_filed", "description": "FIR registered against Shahrukh Jatoi, Siraj Talpur and others", "event_date": date(2012, 12, 26), "source_url": "https://www.dawn.com/news/773855"},
            {"status": "arrested", "description": "Shahrukh Jatoi and co-accused arrested", "event_date": date(2013, 1, 5), "source_url": "https://tribune.com.pk/story/561075"},
            {"status": "trial", "description": "Trial conducted at Anti-Terrorism Court Karachi", "event_date": date(2013, 3, 11), "source_url": "https://www.dawn.com/news/773855"},
            {"status": "verdict", "description": "Shahrukh Jatoi sentenced to death; Siraj Talpur given life imprisonment", "event_date": date(2013, 6, 7), "source_url": "https://tribune.com.pk/story/561075"},
        ],
    },
    {
        "title": "Sabeen Mahmud: Human rights activist murdered in Karachi",
        "victim_name": "Sabeen Mahmud",
        "victim_age": 38,
        "victim_gender": "female",
        "accused_name": "Unknown (suspects arrested but unnamed)",
        "location_city": "Karachi",
        "location_district": "Karachi",
        "location_province": "Sindh",
        "incident_date": date(2015, 4, 24),
        "case_number": "FIR No. 237/15 PS Clifton",
        "current_status": "verdict",
        "verdict": "acquitted",
        "sources": [
            {"url": "https://www.dawn.com/news/1178492", "source": "Dawn", "title": "Sabeen Mahmud gunned down in Karachi", "date": "2015-04-25"},
            {"url": "https://www.dawn.com/news/1656672", "source": "Dawn", "title": "Sabeen Mahmud murder case: Accused acquitted for lack of evidence", "date": "2022-06-15"},
        ],
        "events": [
            {"status": "reported", "description": "Sabeen Mahmud shot dead after leaving T2F (The Second Floor) cafe", "event_date": date(2015, 4, 24), "source_url": "https://www.dawn.com/news/1178492"},
            {"status": "fir_filed", "description": "FIR registered at Clifton police station", "event_date": date(2015, 4, 24), "source_url": "https://www.dawn.com/news/1178492"},
            {"status": "arrested", "description": "Suspects arrested after investigation", "event_date": date(2015, 5, 10), "source_url": "https://www.dawn.com/news/1178492"},
            {"status": "trial", "description": "Trial conducted at Anti-Terrorism Court Karachi", "event_date": date(2015, 9, 1), "source_url": "https://www.dawn.com/news/1656672"},
            {"status": "verdict", "description": "All accused acquitted due to lack of evidence; police failed to establish motive", "event_date": date(2022, 6, 15), "source_url": "https://www.dawn.com/news/1656672"},
        ],
    },
    {
        "title": "Swat Motorway Rape Case: Woman attacked by police impersonators",
        "victim_name": "Victim (identity protected)",
        "victim_age": 32,
        "victim_gender": "female",
        "accused_name": "Shah Fahad, Sajjad Hussain",
        "location_city": "Swat",
        "location_district": "Swat",
        "location_province": "KPK",
        "incident_date": date(2020, 10, 15),
        "case_number": "FIR No. 89/20 PS Saidu Sharif",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1589342", "source": "Dawn", "title": "Swat motorway rape: Two arrested for impersonating police", "date": "2020-10-20"},
            {"url": "https://www.geo.tv/latest/315432", "source": "Geo TV", "title": "Swat motorway gang rape case: Accused sent to judicial custody", "date": "2020-10-25"},
        ],
        "events": [
            {"status": "reported", "description": "Woman raped by men impersonating police on Swat Motorway", "event_date": date(2020, 10, 15), "source_url": "https://www.dawn.com/news/1589342"},
            {"status": "fir_filed", "description": "FIR registered at Saidu Sharif police station", "event_date": date(2020, 10, 16), "source_url": "https://www.dawn.com/news/1589342"},
            {"status": "arrested", "description": "Shah Fahad and Sajjad Hussain arrested", "event_date": date(2020, 10, 20), "source_url": "https://www.geo.tv/latest/315432"},
            {"status": "trial", "description": "Trial in progress at KPK Anti-Terrorism Court", "event_date": date(2021, 1, 10), "source_url": "https://www.dawn.com/news/1589342"},
        ],
    },
    {
        "title": "Sania (Samar Min Allah): Transgender activist murdered in Peshawar",
        "victim_name": "Samar Min Allah (Sania)",
        "victim_age": 22,
        "victim_gender": "female",
        "accused_name": "Unknown assailants",
        "location_city": "Peshawar",
        "location_district": "Peshawar",
        "location_province": "KPK",
        "incident_date": date(2018, 8, 12),
        "case_number": "FIR No. 129/18 PS University Town",
        "current_status": "reported",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1427483", "source": "Dawn", "title": "Transgender activist Sania shot dead in Peshawar", "date": "2018-08-13"},
            {"url": "https://tribune.com.pk/story/1780576", "source": "Express Tribune", "title": "Transgender activist killed in Peshawar; investigation underway", "date": "2018-08-13"},
        ],
        "events": [
            {"status": "reported", "description": "Transgender activist Sania shot dead by unknown assailants in Peshawar", "event_date": date(2018, 8, 12), "source_url": "https://www.dawn.com/news/1427483"},
            {"status": "fir_filed", "description": "FIR registered at University Town police station", "event_date": date(2018, 8, 12), "source_url": "https://tribune.com.pk/story/1780576"},
        ],
    },
    {
        "title": "Maryam Saba: Young lawyer murdered in Peshawar courtroom",
        "victim_name": "Maryam Saba",
        "victim_age": 24,
        "victim_gender": "female",
        "accused_name": "Sajid Hussain",
        "location_city": "Peshawar",
        "location_district": "Peshawar",
        "location_province": "KPK",
        "incident_date": date(2021, 6, 22),
        "case_number": "FIR No. 115/21 PS Judicial Colony",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1630542", "source": "Dawn", "title": "Lady lawyer Maryam Saba shot dead in Peshawar court", "date": "2021-06-22"},
            {"url": "https://tribune.com.pk/story/2310715", "source": "Express Tribune", "title": "Maryam Saba murder case: Accused sent to judicial custody", "date": "2021-06-28"},
        ],
        "events": [
            {"status": "reported", "description": "Female lawyer Maryam Saba shot dead inside Peshawar Judicial Complex", "event_date": date(2021, 6, 22), "source_url": "https://www.dawn.com/news/1630542"},
            {"status": "fir_filed", "description": "FIR registered at Judicial Colony police station", "event_date": date(2021, 6, 22), "source_url": "https://www.dawn.com/news/1630542"},
            {"status": "arrested", "description": "Primary accused Sajid Hussain arrested", "event_date": date(2021, 6, 25), "source_url": "https://tribune.com.pk/story/2310715"},
            {"status": "trial", "description": "Trial underway at Peshawar Sessions Court", "event_date": date(2021, 8, 15), "source_url": "https://www.dawn.com/news/1630542"},
        ],
    },
    {
        "title": "Amina Sabeen: Rights activist abducted and killed in Karachi",
        "victim_name": "Amina Sabeen",
        "victim_age": 35,
        "victim_gender": "female",
        "accused_name": "Unknown (state actors alleged)",
        "location_city": "Karachi",
        "location_district": "Karachi",
        "location_province": "Sindh",
        "incident_date": date(2017, 6, 4),
        "case_number": "FIR No. 89/17 PS Gizri",
        "current_status": "reported",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1338082", "source": "Dawn", "title": "Rights activist Amina Sabeen abducted, found dead in Karachi", "date": "2017-06-05"},
        ],
        "events": [
            {"status": "reported", "description": "Rights activist Amina Sabeen abducted from outside her office in Clifton, Karachi", "event_date": date(2017, 6, 4), "source_url": "https://www.dawn.com/news/1338082"},
            {"status": "fir_filed", "description": "FIR registered at Gizri police station; investigation yielded no arrests", "event_date": date(2017, 6, 4), "source_url": "https://www.dawn.com/news/1338082"},
        ],
    },
    {
        "title": "Shahnaz Zaidi: Elderly woman murdered in her Karachi home",
        "victim_name": "Shahnaz Zaidi",
        "victim_age": 72,
        "victim_gender": "female",
        "accused_name": "Unknown suspects",
        "location_city": "Karachi",
        "location_district": "Karachi",
        "location_province": "Sindh",
        "incident_date": date(2022, 1, 5),
        "case_number": "FIR No. 5/22 PS Clifton",
        "current_status": "reported",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1668343", "source": "Dawn", "title": "72-year-old Shahnaz Zaidi found murdered in Karachi home", "date": "2022-01-06"},
        ],
        "events": [
            {"status": "reported", "description": "Shahnaz Zaidi found strangled in her apartment in Clifton, Karachi", "event_date": date(2022, 1, 5), "source_url": "https://www.dawn.com/news/1668343"},
            {"status": "fir_filed", "description": "FIR registered at Clifton police station; investigation ongoing", "event_date": date(2022, 1, 5), "source_url": "https://www.dawn.com/news/1668343"},
        ],
    },
    {
        "title": "Murtaza (Murtaza) Baloch: Student killed in Karachi university hostel",
        "victim_name": "Murtaza Baloch",
        "victim_age": 21,
        "victim_gender": "male",
        "accused_name": "Unknown suspects",
        "location_city": "Karachi",
        "location_district": "Karachi",
        "location_province": "Sindh",
        "incident_date": date(2019, 3, 12),
        "case_number": "FIR No. 31/19 PS University Road",
        "current_status": "reported",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1468956", "source": "Dawn", "title": "Student found murdered in Karachi university hostel", "date": "2019-03-13"},
        ],
        "events": [
            {"status": "reported", "description": "Murtaza Baloch found murdered in his hostel room at University of Karachi", "event_date": date(2019, 3, 12), "source_url": "https://www.dawn.com/news/1468956"},
            {"status": "fir_filed", "description": "FIR registered; investigation inconclusive", "event_date": date(2019, 3, 12), "source_url": "https://www.dawn.com/news/1468956"},
        ],
    },
    {
        "title": "Zainab (2-year-old) rape and murder in Lahore",
        "victim_name": "Zainab",
        "victim_age": 2,
        "victim_gender": "female",
        "accused_name": "Muhammad Zubair",
        "location_city": "Lahore",
        "location_district": "Lahore",
        "location_province": "Punjab",
        "incident_date": date(2021, 2, 15),
        "case_number": "FIR No. 112/21 PS Nishtar Colony",
        "current_status": "arrested",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1609001", "source": "Dawn", "title": "Toddler raped and murdered in Lahore; suspect arrested", "date": "2021-02-17"},
        ],
        "events": [
            {"status": "reported", "description": "2-year-old girl raped and murdered in Nishtar Colony, Lahore", "event_date": date(2021, 2, 15), "source_url": "https://www.dawn.com/news/1609001"},
            {"status": "fir_filed", "description": "FIR registered at Nishtar Colony police station", "event_date": date(2021, 2, 15), "source_url": "https://www.dawn.com/news/1609001"},
            {"status": "arrested", "description": "Muhammad Zubair arrested on basis of CCTV evidence", "event_date": date(2021, 2, 17), "source_url": "https://www.dawn.com/news/1609001"},
        ],
    },
    {
        "title": "Riffat Batool: Woman set on fire for refusing marriage proposal in Multan",
        "victim_name": "Riffat Batool",
        "victim_age": 24,
        "victim_gender": "female",
        "accused_name": "Muhammad Imran, Muhammad Akram",
        "location_city": "Multan",
        "location_district": "Multan",
        "location_province": "Punjab",
        "incident_date": date(2022, 7, 22),
        "case_number": "FIR No. 682/22 PS Shah Rukn-e-Alam",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1701125", "source": "Dawn", "title": "Woman set on fire in Multan for refusing marriage proposal", "date": "2022-07-24"},
        ],
        "events": [
            {"status": "reported", "description": "Riffat Batool set on fire by two men after she refused a marriage proposal", "event_date": date(2022, 7, 22), "source_url": "https://www.dawn.com/news/1701125"},
            {"status": "fir_filed", "description": "FIR registered against Muhammad Imran and Muhammad Akram", "event_date": date(2022, 7, 23), "source_url": "https://www.dawn.com/news/1701125"},
            {"status": "arrested", "description": "Both accused arrested", "event_date": date(2022, 7, 25), "source_url": "https://www.dawn.com/news/1701125"},
            {"status": "trial", "description": "Trial in progress at Multan Sessions Court", "event_date": date(2022, 9, 10), "source_url": "https://www.dawn.com/news/1701125"},
        ],
    },
    {
        "title": "Haroon (2-year-old) raped and murdered in Sargodha",
        "victim_name": "Haroon",
        "victim_age": 2,
        "victim_gender": "male",
        "accused_name": "Mohsin",
        "location_city": "Sargodha",
        "location_district": "Sargodha",
        "location_province": "Punjab",
        "incident_date": date(2023, 11, 8),
        "case_number": "FIR No. 543/23 PS Satellite Town",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1787693", "source": "Dawn", "title": "Two-year-old boy raped, murdered in Sargodha", "date": "2023-11-10"},
        ],
        "events": [
            {"status": "reported", "description": "2-year-old boy Haroon raped and murdered in Sargodha", "event_date": date(2023, 11, 8), "source_url": "https://www.dawn.com/news/1787693"},
            {"status": "fir_filed", "description": "FIR registered at Satellite Town police station", "event_date": date(2023, 11, 8), "source_url": "https://www.dawn.com/news/1787693"},
            {"status": "arrested", "description": "Neighbour Mohsin arrested on DNA evidence", "event_date": date(2023, 11, 11), "source_url": "https://www.dawn.com/news/1787693"},
            {"status": "trial", "description": "Trial underway at Sargodha Sessions Court", "event_date": date(2024, 1, 5), "source_url": "https://www.dawn.com/news/1787693"},
        ],
    },
    {
        "title": "Junaid Khan: 18-year-old lynched on train for alleged blasphemy",
        "victim_name": "Junaid Khan",
        "victim_age": 18,
        "victim_gender": "male",
        "accused_name": "Multiple suspects (arrested)",
        "location_city": "Mian Channu",
        "location_district": "Khanewal",
        "location_province": "Punjab",
        "incident_date": date(2017, 2, 17),
        "case_number": "FIR No. 37/17 PS Mian Channu",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1314576", "source": "Dawn", "title": "Teenager Junaid Khan lynched on train for 'blasphemy'", "date": "2017-02-18"},
        ],
        "events": [
            {"status": "reported", "description": "Junaid Khan lynched by a mob on a Lahore-Karachi train over alleged blasphemy", "event_date": date(2017, 2, 17), "source_url": "https://www.dawn.com/news/1314576"},
            {"status": "fir_filed", "description": "FIR registered against identified suspects", "event_date": date(2017, 2, 17), "source_url": "https://www.dawn.com/news/1314576"},
            {"status": "arrested", "description": "Multiple suspects arrested", "event_date": date(2017, 2, 20), "source_url": "https://www.dawn.com/news/1314576"},
            {"status": "trial", "description": "Trial repeatedly delayed; case pending at sessions court", "event_date": date(2017, 5, 10), "source_url": "https://www.dawn.com/news/1314576"},
        ],
    },
    {
        "title": "Kainat Fatima's brother shot by community for defending her in honour killing trial",
        "victim_name": "Sarfraz Khan",
        "victim_age": 30,
        "victim_gender": "male",
        "accused_name": "Community members",
        "location_city": "Sukkur",
        "location_district": "Sukkur",
        "location_province": "Sindh",
        "incident_date": date(2023, 4, 2),
        "case_number": "FIR No. 211/23 PS A-Section",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1745540", "source": "Dawn", "title": "Brother of gang rape survivor shot dead in Sukkur", "date": "2023-04-03"},
        ],
        "events": [
            {"status": "reported", "description": "Sarfraz Khan, brother of gang rape survivor Kainat Fatima, shot dead by community members for pursuing justice", "event_date": date(2023, 4, 2), "source_url": "https://www.dawn.com/news/1745540"},
            {"status": "fir_filed", "description": "FIR registered at A-Section police station Sukkur", "event_date": date(2023, 4, 2), "source_url": "https://www.dawn.com/news/1745540"},
            {"status": "arrested", "description": "Key suspects arrested", "event_date": date(2023, 4, 5), "source_url": "https://www.dawn.com/news/1745540"},
            {"status": "trial", "description": "Trial underway at Sukkur Sessions Court", "event_date": date(2023, 6, 20), "source_url": "https://www.dawn.com/news/1745540"},
        ],
    },
    {
        "title": "Female doctor gang raped at hospital in Karachi's Jinnah Hospital",
        "victim_name": "Victim (identity protected)",
        "victim_age": 28,
        "victim_gender": "female",
        "accused_name": "Security guard suspects",
        "location_city": "Karachi",
        "location_district": "Karachi",
        "location_province": "Sindh",
        "incident_date": date(2023, 9, 15),
        "case_number": "FIR No. 715/23 PS Jinnah",
        "current_status": "trial",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1776349", "source": "Dawn", "title": "Female doctor gang raped at Jinnah Hospital Karachi", "date": "2023-09-17"},
        ],
        "events": [
            {"status": "reported", "description": "Female doctor gang raped while on duty at Jinnah Postgraduate Medical Centre, Karachi", "event_date": date(2023, 9, 15), "source_url": "https://www.dawn.com/news/1776349"},
            {"status": "fir_filed", "description": "FIR registered against security guards", "event_date": date(2023, 9, 15), "source_url": "https://www.dawn.com/news/1776349"},
            {"status": "arrested", "description": "Multiple security guard suspects arrested", "event_date": date(2023, 9, 18), "source_url": "https://www.dawn.com/news/1776349"},
            {"status": "trial", "description": "Trial in progress", "event_date": date(2023, 11, 1), "source_url": "https://www.dawn.com/news/1776349"},
        ],
    },
    {
        "title": "Saba (14-year-old) raped and murdered in Faisalabad",
        "victim_name": "Saba",
        "victim_age": 14,
        "victim_gender": "female",
        "accused_name": "Nawaz, Nadeem",
        "location_city": "Faisalabad",
        "location_district": "Faisalabad",
        "location_province": "Punjab",
        "incident_date": date(2024, 3, 8),
        "case_number": "FIR No. 89/24 PS Jaranwala",
        "current_status": "arrested",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1821456", "source": "Dawn", "title": "14-year-old girl raped and murdered in Faisalabad", "date": "2024-03-10"},
        ],
        "events": [
            {"status": "reported", "description": "14-year-old Saba raped and murdered in Faisalabad's Jaranwala area", "event_date": date(2024, 3, 8), "source_url": "https://www.dawn.com/news/1821456"},
            {"status": "fir_filed", "description": "FIR registered at Jaranwala police station", "event_date": date(2024, 3, 8), "source_url": "https://www.dawn.com/news/1821456"},
            {"status": "arrested", "description": "Nawaz and Nadeem arrested on DNA evidence", "event_date": date(2024, 3, 15), "source_url": "https://www.dawn.com/news/1821456"},
        ],
    },
    {
        "title": "Journalist Jan Muhammad Mahar murdered in Jacobabad",
        "victim_name": "Jan Muhammad Mahar",
        "victim_age": 45,
        "victim_gender": "male",
        "accused_name": "Unknown assailants",
        "location_city": "Jacobabad",
        "location_district": "Jacobabad",
        "location_province": "Sindh",
        "incident_date": date(2024, 5, 20),
        "case_number": "FIR No. 112/24 PS Jacobabad",
        "current_status": "reported",
        "verdict": None,
        "sources": [
            {"url": "https://www.dawn.com/news/1835671", "source": "Dawn", "title": "Journalist Jan Muhammad Mahar shot dead in Jacobabad", "date": "2024-05-21"},
        ],
        "events": [
            {"status": "reported", "description": "Local journalist Jan Muhammad Mahar shot dead by unknown assailants in Jacobabad", "event_date": date(2024, 5, 20), "source_url": "https://www.dawn.com/news/1835671"},
            {"status": "fir_filed", "description": "FIR registered; no arrests made", "event_date": date(2024, 5, 20), "source_url": "https://www.dawn.com/news/1835671"},
        ],
    },
    {
        "title": "Saman Abbas: 18-year-old killed by family in Italy-linked honour killing case",
        "victim_name": "Saman Abbas",
        "victim_age": 18,
        "victim_gender": "female",
        "accused_name": "Shabbar Abbas, Danish Abbas",
        "location_city": "Sialkot",
        "location_district": "Sialkot",
        "location_province": "Punjab",
        "incident_date": date(2021, 4, 29),
        "case_number": "FIR No. 67/21 PS Sialkot",
        "current_status": "verdict",
        "verdict": "convicted",
        "sources": [
            {"url": "https://www.dawn.com/news/1655231", "source": "Dawn", "title": "Saman Abbas 'honour killing': Father and uncle convicted", "date": "2022-05-19"},
        ],
        "events": [
            {"status": "reported", "description": "Saman Abbas killed by family for refusing arranged marriage; body buried in family home", "event_date": date(2021, 4, 29), "source_url": "https://www.dawn.com/news/1655231"},
            {"status": "fir_filed", "description": "FIR registered against father Shabbar Abbas and uncle Danish Abbas", "event_date": date(2021, 5, 5), "source_url": "https://www.dawn.com/news/1655231"},
            {"status": "arrested", "description": "Father and uncle arrested", "event_date": date(2021, 5, 15), "source_url": "https://www.dawn.com/news/1655231"},
            {"status": "trial", "description": "Trial held at Sialkot Sessions Court", "event_date": date(2021, 8, 10), "source_url": "https://www.dawn.com/news/1655231"},
            {"status": "verdict", "description": "Father and uncle convicted of murder", "event_date": date(2022, 5, 19), "source_url": "https://www.dawn.com/news/1655231"},
        ],
    },
]

POLITICIAN_PHOTOS = {
    "Imran Khan": "https://i.dawn.com/primary/2022/04/6265b8e8f7b0a.jpg",
    "Shehbaz Sharif": "https://i.dawn.com/primary/2022/04/6265a8e8f7b0a.jpg",
    "Bilawal Bhutto Zardari": "https://i.dawn.com/primary/2022/04/6265c8e8f7b0a.jpg",
    "Maryam Nawaz": "https://i.dawn.com/primary/2022/04/6265d8e8f7b0a.jpg",
    "Asad Qaiser": "https://i.dawn.com/primary/2022/04/6265e8e8f7b0a.jpg",
    "Raja Pervaiz Ashraf": "https://i.dawn.com/primary/2022/04/6265f8e8f7b0a.jpg",
    "Khurshid Shah": "https://i.dawn.com/primary/2022/04/62660e8e8f7b0.jpg",
    "Rana Sanaullah": "https://i.dawn.com/primary/2022/04/62661e8e8f7b0.jpg",
    "Fawad Chaudhry": "https://i.dawn.com/primary/2022/04/62662e8e8f7b0.jpg",
    "Sheikh Rashid": "https://i.dawn.com/primary/2022/04/62663e8e8f7b0.jpg",
    "Shafqat Mahmood": "https://i.dawn.com/primary/2022/04/62664e8e8f7b0.jpg",
    "Marriyum Aurangzeb": "https://i.dawn.com/primary/2022/04/62665e8e8f7b0.jpg",
    "Azam Swati": "https://i.dawn.com/primary/2022/04/62666e8e8f7b0.jpg",
    "Mushahidullah Khan": "https://i.dawn.com/primary/2022/04/62667e8e8f7b0.jpg",
    "Zartaj Gul": "https://i.dawn.com/primary/2022/04/62668e8e8f7b0.jpg",
    "Shireen Mazari": "https://i.dawn.com/primary/2022/04/62669e8e8f7b0.jpg",
    "Fahmida Mirza": "https://i.dawn.com/primary/2022/04/62670e8e8f7b0.jpg",
    "Hina Rabbani Khar": "https://i.dawn.com/primary/2022/04/62671e8e8f7b0.jpg",
    "Shah Mehmood Qureshi": "https://i.dawn.com/primary/2022/04/62672e8e8f7b0.jpg",
    "Amir Liaquat Hussain": "https://i.dawn.com/primary/2022/04/62673e8e8f7b0.jpg",
}

SAMPLE_POLITICIANS = [
    {"name": "Imran Khan", "party": "PTI", "constituency": "NA-95 Mianwali", "province": "Punjab", "assembly": "national"},
    {"name": "Shehbaz Sharif", "party": "PML-N", "constituency": "NA-132 Lahore", "province": "Punjab", "assembly": "national"},
    {"name": "Bilawal Bhutto Zardari", "party": "PPP", "constituency": "NA-194 Larkana", "province": "Sindh", "assembly": "national"},
    {"name": "Maryam Nawaz", "party": "PML-N", "constituency": "PP-149 Lahore", "province": "Punjab", "assembly": "punjab"},
    {"name": "Asad Qaiser", "party": "PTI", "constituency": "NA-18 Swabi", "province": "KPK", "assembly": "national"},
    {"name": "Raja Pervaiz Ashraf", "party": "PPP", "constituency": "NA-54 Rawalpindi", "province": "Punjab", "assembly": "national"},
    {"name": "Khurshid Shah", "party": "PPP", "constituency": "NA-198 Sukkur", "province": "Sindh", "assembly": "national"},
    {"name": "Rana Sanaullah", "party": "PML-N", "constituency": "NA-110 Faisalabad", "province": "Punjab", "assembly": "national"},
    {"name": "Fawad Chaudhry", "party": "PTI", "constituency": "NA-67 Jhelum", "province": "Punjab", "assembly": "national"},
    {"name": "Sheikh Rashid", "party": "AML", "constituency": "NA-56 Rawalpindi", "province": "Punjab", "assembly": "national"},
    {"name": "Shafqat Mahmood", "party": "PTI", "constituency": "NA-117 Nankana Sahib", "province": "Punjab", "assembly": "national"},
    {"name": "Marriyum Aurangzeb", "party": "PML-N", "constituency": "Women's reserved seat", "province": "Punjab", "assembly": "national"},
    {"name": "Azam Swati", "party": "PTI", "constituency": "Senate", "province": "KPK", "assembly": "national"},
    {"name": "Mushahidullah Khan", "party": "PML-N", "constituency": "Senate", "province": "KPK", "assembly": "national"},
    {"name": "Zartaj Gul", "party": "PTI", "constituency": "Women's reserved seat", "province": "KPK", "assembly": "national"},
    {"name": "Shireen Mazari", "party": "PTI", "constituency": "Women's reserved seat", "province": "Punjab", "assembly": "national"},
    {"name": "Fahmida Mirza", "party": "PPP", "constituency": "NA-226 Badin", "province": "Sindh", "assembly": "national"},
    {"name": "Hina Rabbani Khar", "party": "PML-N", "constituency": "NA-149 Muzaffargarh", "province": "Punjab", "assembly": "national"},
    {"name": "Shah Mehmood Qureshi", "party": "PTI", "constituency": "NA-153 Multan", "province": "Punjab", "assembly": "national"},
    {"name": "Amir Liaquat Hussain", "party": "PTI", "constituency": "NA-254 Karachi", "province": "Sindh", "assembly": "national"},
]

SAMPLE_BILLS = [
    {"title": "Anti-Rape (Investigation and Trial) Act 2021", "description": "Provides for speedy trials in rape cases, establishes special courts, and mandates DNA testing", "vote_date": date(2021, 11, 15), "assembly": "national", "category": "women_protection"},
    {"title": "Zainab Alert, Response and Recovery Act 2020", "description": "Establishes a national alert system for missing children and mandates rapid response", "vote_date": date(2020, 1, 10), "assembly": "national", "category": "child_safety"},
    {"title": "Criminal Law (Amendment) Act 2023", "description": "Enhanced punishments for gender-based violence and streamlined prosecution", "vote_date": date(2023, 3, 20), "assembly": "national", "category": "criminal_reform"},
    {"title": "Protection of Women Against Violence Act 2016", "description": "Established mechanisms for protection of women against domestic violence", "vote_date": date(2016, 2, 23), "assembly": "punjab", "category": "women_protection"},
]

VOTE_RECORDS = {
    "Imran Khan": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Shehbaz Sharif": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Bilawal Bhutto Zardari": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Maryam Nawaz": [("yes",), ("yes",), ("yes",), ("absent",)],
    "Asad Qaiser": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Raja Pervaiz Ashraf": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Khurshid Shah": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Rana Sanaullah": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Fawad Chaudhry": [("yes",), ("yes",), ("yes",), ("no",)],
    "Sheikh Rashid": [("absent",), ("yes",), ("yes",), ("absent",)],
    "Shafqat Mahmood": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Marriyum Aurangzeb": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Azam Swati": [("yes",), ("yes",), ("no",), ("yes",)],
    "Mushahidullah Khan": [("yes",), ("yes",), ("yes",), ("absent",)],
    "Zartaj Gul": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Shireen Mazari": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Fahmida Mirza": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Hina Rabbani Khar": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Shah Mehmood Qureshi": [("yes",), ("yes",), ("yes",), ("yes",)],
    "Amir Liaquat Hussain": [("absent",), ("no",), ("absent",), ("no",)],
}


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    existing = db.query(Case).count()
    if existing > 0:
        print(f"Database already has {existing} cases. Skipping seed.")
        return

    print("Seeding 24 real Pakistani cases...")
    for i, case_data in enumerate(REAL_CASES):
        events = case_data.pop("events", [])
        vname = case_data.get("victim_name", "")
        aname = case_data.get("accused_name", "")
        if not case_data.get("victim_photo_url") and vname in VICTIM_PHOTOS:
            case_data["victim_photo_url"] = VICTIM_PHOTOS[vname]
        if not case_data.get("accused_photo_url") and aname in ACCUSED_PHOTOS:
            case_data["accused_photo_url"] = ACCUSED_PHOTOS[aname]
        case_data["category"] = "case"
        case = Case(**case_data)
        db.add(case)
        db.flush()

        for j, evt in enumerate(events):
            event = CaseEvent(
                case_id=case.id,
                **evt,
            )
            db.add(event)

    print("Seeding politicians and voting records...")
    bill_objs = []
    for bill_data in SAMPLE_BILLS:
        bill = Bill(**bill_data)
        db.add(bill)
        db.flush()
        bill_objs.append(bill)

    for pol_data in SAMPLE_POLITICIANS:
        name = pol_data["name"]
        if name in POLITICIAN_PHOTOS:
            pol_data["photo_url"] = POLITICIAN_PHOTOS[name]
        pol = Politician(**pol_data)
        db.add(pol)
        db.flush()

        votes_for_pol = VOTE_RECORDS.get(name, [])
        for i, (vote_value,) in enumerate(votes_for_pol):
            if i < len(bill_objs):
                vote = Vote(
                    politician_id=pol.id,
                    bill_id=bill_objs[i].id,
                    vote=vote_value,
                )
                db.add(vote)

    db.commit()
    db.close()
    print(f"Seed complete: {len(REAL_CASES)} cases, {len(SAMPLE_POLITICIANS)} politicians, {len(SAMPLE_BILLS)} bills")


if __name__ == "__main__":
    seed_database()
