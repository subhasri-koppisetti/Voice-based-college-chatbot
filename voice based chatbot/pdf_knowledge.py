import os
import re
from difflib import SequenceMatcher
from pypdf import PdfReader


# ============================================================
# PDF CONFIGURATION
# ============================================================

PDF_PATH = os.path.join(
    os.path.dirname(__file__),
    "college_info.pdf"
)


# ============================================================
# READ PDF
# ============================================================

def extract_pdf_text():

    if not os.path.exists(PDF_PATH):
        print("ERROR: college_info.pdf not found!")
        print("Expected location:")
        print(PDF_PATH)
        return ""

    try:

        reader = PdfReader(PDF_PATH)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text

    except Exception as e:

        print("ERROR READING PDF:", e)

        return ""


PDF_TEXT = extract_pdf_text()


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(text):

    if not text:
        return ""

    text = text.lower()

    # Remove PDF extraction characters
    text = text.replace("�", " ")
    text = text.replace("■", " ")

    # Handle common words
    text = text.replace("b.tech", "btech")
    text = text.replace("b tech", "btech")
    text = text.replace("m.tech", "mtech")
    text = text.replace("m tech", "mtech")

    # Remove punctuation
    text = re.sub(
        r"[^a-z0-9₹.\s-]",
        " ",
        text
    )

    # Multiple spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# STOP WORDS
# ============================================================

STOP_WORDS = {
    "what",
    "what's",
    "what is",
    "what are",
    "which",
    "where",
    "when",
    "who",
    "why",
    "how",
    "how many",
    "how much",
    "is",
    "are",
    "was",
    "were",
    "do",
    "does",
    "did",
    "can",
    "could",
    "will",
    "would",
    "the",
    "a",
    "an",
    "of",
    "for",
    "to",
    "in",
    "at",
    "on",
    "with",
    "from",
    "about",
    "me",
    "tell",
    "please",
    "give",
    "details",
    "information"
}


# ============================================================
# IMPORTANT KEYWORD GROUPS
# ============================================================

SYNONYMS = {

    "location": {
        "location",
        "located",
        "address",
        "place",
        "situated"
    },

    "courses": {
        "course",
        "courses",
        "program",
        "programs",
        "degree",
        "degrees"
    },

    "branch": {
        "branch",
        "branches",
        "stream",
        "streams"
    },

    "admission": {
        "admission",
        "admissions",
        "admit",
        "apply",
        "application",
        "eligibility"
    },

    "fee": {
        "fee",
        "fees",
        "cost",
        "costs",
        "tuition",
        "tuitionfee",
        "payment"
    },

    "placement": {
        "placement",
        "placements",
        "job",
        "jobs",
        "recruiter",
        "recruiters",
        "company",
        "companies",
        "package",
        "salary"
    },

    "hostel": {
        "hostel",
        "accommodation",
        "room",
        "rooms",
        "mess",
        "stay"
    },

    "scholarship": {
        "scholarship",
        "scholarships",
        "financial",
        "reimbursement",
        "deevena"
    },

    "transport": {
        "transport",
        "transportation",
        "bus",
        "buses",
        "route",
        "routes"
    },

    "exam": {
        "exam",
        "exams",
        "examination",
        "examinations",
        "test",
        "tests",
        "mids",
        "mid"
    },

    "faculty": {
        "faculty",
        "teacher",
        "teachers",
        "professor",
        "professors",
        "phd",
        "ratio"
    },

    "fest": {
        "fest",
        "fests",
        "festival",
        "festivals",
        "event",
        "events"
    }
}


# ============================================================
# GET WORDS
# ============================================================

def get_words(text):

    words = clean_text(text).split()

    return {
        word
        for word in words
        if word not in STOP_WORDS
        and len(word) > 1
    }


# ============================================================
# EXTRACT PDF Q&A
# ============================================================

def get_qa_pairs():

    if not PDF_TEXT:
        return []

    text = PDF_TEXT

    # Fix PDF artifacts before Q extraction
    text = text.replace("�Q:", "\nQ:")
    text = text.replace("� Q:", "\nQ:")
    text = text.replace("�Q :", "\nQ:")
    text = text.replace("Q :", "\nQ:")

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Put every Q on a new line
    text = re.sub(
        r"\s+(?=Q\s*:)",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    # Split at every Q:
    sections = re.split(
        r"(?=Q\s*:)",
        text,
        flags=re.IGNORECASE
    )

    pairs = []

    for section in sections:

        section = section.strip()

        if not section:
            continue

        # -----------------------------------------------
        # QUESTION
        # -----------------------------------------------

        q_match = re.search(
            r"Q\s*:\s*(.*?)(?=\s*A\s*:)",
            section,
            flags=re.IGNORECASE | re.DOTALL
        )

        if not q_match:
            continue

        question = q_match.group(1).strip()


        # -----------------------------------------------
        # ANSWER
        # -----------------------------------------------

        a_match = re.search(
            r"A\s*:\s*(.*?)(?=\s*Q\s*:|$)",
            section,
            flags=re.IGNORECASE | re.DOTALL
        )

        if not a_match:
            continue

        answer = a_match.group(1).strip()


        # -----------------------------------------------
        # CLEAN
        # -----------------------------------------------

        question = re.sub(
            r"\s+",
            " ",
            question
        )

        answer = answer.replace("�", " ")
        answer = answer.replace("■", "₹")

        answer = re.sub(
            r"\s+",
            " ",
            answer
        )

        question = question.strip()
        answer = answer.strip()


        if question and answer:

            pairs.append({
                "question": question,
                "answer": answer
            })


    return pairs


# ============================================================
# LOAD Q&A
# ============================================================

QA_PAIRS = get_qa_pairs()


print()
print("==========================================")
print("      VIET PDF CHATBOT KNOWLEDGE")
print("==========================================")
print("PDF:", PDF_PATH)
print("PDF TEXT:", len(PDF_TEXT), "characters")
print("Q&A PAIRS:", len(QA_PAIRS))
print("==========================================")
print()


# ============================================================
# FIND INTENT
# ============================================================

def detect_intent(question):

    q = clean_text(question)

    words = set(q.split())


    # --------------------------------------------------------
    # LOCATION
    # --------------------------------------------------------

    if (
        "location" in words
        or "located" in words
        or "address" in words
        or "where is viet" in q
        or "where is the college" in q
    ):
        return "location"


    # --------------------------------------------------------
    # ESTABLISHED
    # --------------------------------------------------------

    if (
        "established" in words
        or "founded" in words
        or "started" in words
        or "when was viet" in q
    ):
        return "established"


    # --------------------------------------------------------
    # APPROVALS
    # --------------------------------------------------------

    if (
        "approval" in q
        or "approvals" in q
        or "accreditation" in q
        or "accreditations" in q
        or "aicte" in q
        or "naac" in q
    ):
        return "approvals"


    # --------------------------------------------------------
    # AFFILIATION
    # --------------------------------------------------------

    if (
        "affiliated" in q
        or "affiliation" in q
        or "university" in q
    ):
        return "affiliation"


    # --------------------------------------------------------
    # AUTONOMOUS
    # --------------------------------------------------------

    if "autonomous" in q:
        return "autonomous"


    # --------------------------------------------------------
    # CAMPUS
    # --------------------------------------------------------

    if (
        "campus size" in q
        or "campus" in q
        or "acres" in q
    ):
        return "campus"


    # --------------------------------------------------------
    # TOTAL COURSES
    # --------------------------------------------------------

    if (
        q in ["course", "courses", "program", "programs"]
        or "total courses" in q
        or "courses available" in q
        or "courses offered" in q
        or "programs available" in q
        or "programs offered" in q
    ):
        return "total_courses"


    # --------------------------------------------------------
    # FLAGSHIP
    # --------------------------------------------------------

    if (
        "flagship" in q
        or "main course" in q
        or "popular course" in q
    ):
        return "flagship"


    # --------------------------------------------------------
    # FACULTY STRENGTH
    # --------------------------------------------------------

    if (
        "faculty strength" in q
        or "faculty members" in q
        or "number of faculty" in q
    ):
        return "faculty_strength"


    # --------------------------------------------------------
    # WEBSITE
    # --------------------------------------------------------

    if (
        "website" in q
        or "web site" in q
        or "official site" in q
    ):
        return "website"


    # --------------------------------------------------------
    # CONTACT
    # --------------------------------------------------------

    if (
        "contact" in q
        or "phone" in q
        or "number" in q
        or "telephone" in q
    ):
        return "contact"


    # --------------------------------------------------------
    # BTECH BRANCHES
    # --------------------------------------------------------

    if (
        "branch" in q
        or "branches" in q
        or "btech branches" in q
        or "btech streams" in q
    ):
        return "btech_branches"


    # --------------------------------------------------------
    # CSE SEATS
    # --------------------------------------------------------

    if (
        "cse seat" in q
        or "cse seats" in q
        or "cse intake" in q
        or "cse intake" in q
    ):
        return "cse_seats"


    # --------------------------------------------------------
    # BTECH FIRST YEAR FEE
    # --------------------------------------------------------

    if (
        "first year fee" in q
        or "first year fees" in q
        or "btech first year" in q
    ):
        return "btech_first_fee"


    # --------------------------------------------------------
    # BTECH TOTAL FEE
    # --------------------------------------------------------

    if (
        "total 4 year fee" in q
        or "total 4 year fees" in q
        or "4 year fee" in q
        or "4 year fees" in q
        or "btech total fee" in q
    ):
        return "btech_total_fee"


    # --------------------------------------------------------
    # ADMISSION
    # --------------------------------------------------------

    if (
        q in [
            "admission",
            "admissions",
            "eligibility"
        ]
        or "admission details" in q
        or "admission criteria" in q
        or "how to get admission" in q
    ):
        return "btech_admission"


    # --------------------------------------------------------
    # LATERAL ENTRY
    # --------------------------------------------------------

    if (
        "lateral" in q
        or "ecet" in q
    ):
        return "lateral_entry"


    # --------------------------------------------------------
    # MANAGEMENT QUOTA
    # --------------------------------------------------------

    if (
        "management quota" in q
        or "management seats" in q
    ):
        return "management_quota"


    # --------------------------------------------------------
    # BTECH DURATION
    # --------------------------------------------------------

    if (
        "btech duration" in q
        or "b tech duration" in q
        or "how many years btech" in q
        or "btech years" in q
    ):
        return "btech_duration"


    # --------------------------------------------------------
    # ATTENDANCE
    # --------------------------------------------------------

    if (
        "attendance" in q
        or "minimum attendance" in q
    ):
        return "attendance"


    # --------------------------------------------------------
    # BTECH EXAM PATTERN
    # --------------------------------------------------------

    if (
        "exam pattern" in q
        or "exams pattern" in q
        or "btech exam" in q
    ):
        return "btech_exam_pattern"


    # --------------------------------------------------------
    # EAMCET CUTOFF
    # --------------------------------------------------------

    if (
        "eamcet" in q
        and "cutoff" in q
    ):
        return "eamcet_cutoff"


    # --------------------------------------------------------
    # JEE MAIN
    # --------------------------------------------------------

    if "jee main" in q:
        return "jee_main"


    # --------------------------------------------------------
    # BTECH SCHOLARSHIP
    # --------------------------------------------------------

    if (
        "btech scholarship" in q
        or "scholarship eligibility" in q
    ):
        return "btech_scholarship"


    # --------------------------------------------------------
    # HOSTEL MANDATORY BTECH
    # --------------------------------------------------------

    if (
        "hostel mandatory" in q
        or "hostel compulsory" in q
    ):
        return "btech_hostel_mandatory"


    # --------------------------------------------------------
    # UNIFORM
    # --------------------------------------------------------

    if "uniform" in q:
        return "uniform"


    # --------------------------------------------------------
    # MBA DURATION
    # --------------------------------------------------------

    if (
        "mba duration" in q
        or "mba course duration" in q
    ):
        return "mba_duration"


    # --------------------------------------------------------
    # MBA FIRST YEAR FEE
    # --------------------------------------------------------

    if (
        "mba first year" in q
        or "mba fee" in q
        or "mba fees" in q
    ):
        return "mba_fee"


    # --------------------------------------------------------
    # MCA SEATS
    # --------------------------------------------------------

    if (
        "mca seats" in q
        or "mca seat" in q
        or "mca intake" in q
    ):
        return "mca_seats"


    # --------------------------------------------------------
    # MCA ELIGIBILITY
    # --------------------------------------------------------

    if (
        "mca eligibility" in q
        or "mca admission" in q
    ):
        return "mca_eligibility"


    # --------------------------------------------------------
    # MTECH SPECIALIZATIONS
    # --------------------------------------------------------

    if (
        "mtech specialization" in q
        or "mtech specializations" in q
        or "mtech branches" in q
    ):
        return "mtech_specializations"


    # --------------------------------------------------------
    # MTECH GATE
    # --------------------------------------------------------

    if (
        "mtech gate" in q
        or "gate required" in q
    ):
        return "mtech_gate"


    # --------------------------------------------------------
    # MBA PLACEMENT
    # --------------------------------------------------------

    if (
        "mba placement" in q
        or "mba package" in q
    ):
        return "mba_placement"


    # --------------------------------------------------------
    # MCA TOTAL FEE
    # --------------------------------------------------------

    if (
        "mca fee" in q
        or "mca fees" in q
        or "mca total fee" in q
    ):
        return "mca_fee"


    # --------------------------------------------------------
    # PG HOSTEL
    # --------------------------------------------------------

    if (
        "pg hostel" in q
        or "pg hostels" in q
    ):
        return "pg_hostel"


    # --------------------------------------------------------
    # AP ICET
    # --------------------------------------------------------

    if (
        "icet" in q
        or "mba cutoff" in q
        or "ap icet cutoff" in q
    ):
        return "icet_cutoff"


    # --------------------------------------------------------
    # PLACEMENT RATE
    # --------------------------------------------------------

    if (
        q in [
            "placement",
            "placements"
        ]
        or "placement rate" in q
        or "placement percentage" in q
        or "how many students placed" in q
    ):
        return "placement_rate"


    # --------------------------------------------------------
    # HIGHEST PACKAGE
    # --------------------------------------------------------

    if (
        "highest package" in q
        or "maximum package" in q
    ):
        return "highest_package"


    # --------------------------------------------------------
    # AVERAGE CSE PACKAGE
    # --------------------------------------------------------

    if (
        "average cse package" in q
        or "cse average package" in q
        or "cse salary" in q
    ):
        return "average_cse_package"


    # --------------------------------------------------------
    # RECRUITING COMPANIES
    # --------------------------------------------------------

    if (
        "recruiting companies" in q
        or "recruiting company" in q
        or "top recruiters" in q
        or "top recruiting" in q
        or "companies recruit" in q
        or "which companies recruit" in q
    ):
        return "recruiting_companies"


    # --------------------------------------------------------
    # PLACEMENT TRAINING
    # --------------------------------------------------------

    if (
        "placement training" in q
        or "training for placement" in q
    ):
        return "placement_training"


    # --------------------------------------------------------
    # INTERNSHIPS
    # --------------------------------------------------------

    if (
        "internship" in q
        or "internships" in q
    ):
        return "internships"


    # --------------------------------------------------------
    # INTERNATIONAL PACKAGE
    # --------------------------------------------------------

    if (
        "international package" in q
        or "international salary" in q
    ):
        return "international_package"


    # --------------------------------------------------------
    # BOYS HOSTEL
    # --------------------------------------------------------

    if (
        "boys hostel" in q
        and "capacity" in q
    ):
        return "boys_hostel_capacity"


    # --------------------------------------------------------
    # GIRLS HOSTEL
    # --------------------------------------------------------

    if (
        "girls hostel" in q
        and "capacity" in q
    ):
        return "girls_hostel_capacity"


    # --------------------------------------------------------
    # HOSTEL FEE
    # --------------------------------------------------------

    if (
        "hostel fee" in q
        or "hostel fees" in q
    ):
        return "hostel_fee"


    # --------------------------------------------------------
    # HOSTEL FACILITY
    # --------------------------------------------------------

    if (
        q == "hostel"
        or "hostel facilities" in q
        or "hostel facility" in q
        or "does viet provide hostel" in q
    ):
        return "hostel_facility"


    # --------------------------------------------------------
    # HOSTEL ROOMS
    # --------------------------------------------------------

    if (
        "hostel rooms furnished" in q
        or "rooms furnished" in q
    ):
        return "hostel_furnished"


    # --------------------------------------------------------
    # WIFI
    # --------------------------------------------------------

    if (
        "wifi" in q
        or "wi fi" in q
        or "wi-fi" in q
    ):
        return "wifi"


    # --------------------------------------------------------
    # SPORTS
    # --------------------------------------------------------

    if (
        "sport" in q
        or "sports" in q
        or "gym" in q
    ):
        return "sports"


    # --------------------------------------------------------
    # VIDYA DEEVENA
    # --------------------------------------------------------

    if (
        "vidya deevena" in q
        or "jagananna" in q
    ):
        return "vidya_deevena"


    # --------------------------------------------------------
    # EBC
    # --------------------------------------------------------

    if "ebc" in q:
        return "ebc"


    # --------------------------------------------------------
    # INSTALLMENT
    # --------------------------------------------------------

    if (
        "installment" in q
        or "installments" in q
    ):
        return "installment"


    # --------------------------------------------------------
    # INTERNAL EXAMS
    # --------------------------------------------------------

    if (
        "internal exam" in q
        or "internal exams" in q
        or "mids" in q
    ):
        return "internal_exams"


    # --------------------------------------------------------
    # FACULTY PHD
    # --------------------------------------------------------

    if (
        "faculty phd" in q
        or "phd percentage" in q
        or "phd holders" in q
    ):
        return "faculty_phd"


    # --------------------------------------------------------
    # STUDENT FACULTY
    # --------------------------------------------------------

    if (
        "student faculty" in q
        or "student faculty ratio" in q
    ):
        return "student_faculty"


    # --------------------------------------------------------
    # FESTS
    # --------------------------------------------------------

    if (
        "fest" in q
        or "fests" in q
        or "festival" in q
    ):
        return "fests"


    # --------------------------------------------------------
    # BUS TRANSPORT
    # --------------------------------------------------------

    if (
        q in [
            "bus",
            "transport",
            "transportation"
        ]
        or "bus transportation" in q
        or "bus facility" in q
        or "bus facilities" in q
    ):
        return "bus_facility"


    # --------------------------------------------------------
    # BUS AREAS
    # --------------------------------------------------------

    if (
        "bus areas" in q
        or "which areas" in q
        or "bus operate" in q
        or "buses operate" in q
    ):
        return "bus_areas"


    # --------------------------------------------------------
    # BUS STUDENTS STAFF
    # --------------------------------------------------------

    if (
        "bus students staff" in q
        or "bus facility for students" in q
        or "bus facility for staff" in q
        or "both students and staff" in q
    ):
        return "bus_students_staff"


    # --------------------------------------------------------
    # BUS OPTIONAL
    # --------------------------------------------------------

    if (
        "bus optional" in q
        or "bus service optional" in q
    ):
        return "bus_optional"


    # --------------------------------------------------------
    # BUS FEE
    # --------------------------------------------------------

    if (
        "bus fee" in q
        or "bus fees" in q
        or "transport fee" in q
        or "transportation fee" in q
    ):
        return "bus_fee"


    # --------------------------------------------------------
    # ACADEMIC YEARS
    # --------------------------------------------------------

    if (
        "academic years" in q
        or "all academic years" in q
    ):
        return "bus_academic_years"


    # --------------------------------------------------------
    # NUMBER OF BUSES
    # --------------------------------------------------------

    if (
        "how many buses" in q
        or "number of buses" in q
    ):
        return "number_of_buses"


    # --------------------------------------------------------
    # WORKING DAYS
    # --------------------------------------------------------

    if (
        "working days" in q
        or "all working days" in q
    ):
        return "bus_working_days"


    # --------------------------------------------------------
    # EXAM BUS
    # --------------------------------------------------------

    if (
        "buses during exams" in q
        or "bus during exams" in q
    ):
        return "bus_exams"


    # --------------------------------------------------------
    # BUS SAFETY
    # --------------------------------------------------------

    if (
        "bus safe" in q
        or "buses safe" in q
        or "bus safety" in q
    ):
        return "bus_safety"


    # --------------------------------------------------------
    # BUS TIMETABLE
    # --------------------------------------------------------

    if (
        "timetable" in q
        or "time table" in q
    ):
        return "bus_timetable"


    # --------------------------------------------------------
    # BUS CONTACT
    # --------------------------------------------------------

    if (
        "bus contact" in q
        or "transport contact" in q
        or "contact for bus" in q
    ):
        return "bus_contact"


    # --------------------------------------------------------
    # HOSTEL SEPARATE
    # --------------------------------------------------------

    if (
        "separate hostel" in q
        or "separate hostels" in q
        or "boys girls hostel" in q
    ):
        return "separate_hostels"


    # --------------------------------------------------------
    # ROOM SHARING
    # --------------------------------------------------------

    if (
        "room shared" in q
        or "rooms shared" in q
        or "single room" in q
        or "room sharing" in q
    ):
        return "room_sharing"


    # --------------------------------------------------------
    # HOSTEL FOOD
    # --------------------------------------------------------

    if (
        "food in hostel" in q
        or "hostel food" in q
        or "mess" in q
    ):
        return "hostel_food"


    # --------------------------------------------------------
    # MESS FEE
    # --------------------------------------------------------

    if "mess fee" in q:
        return "mess_fee"


    # --------------------------------------------------------
    # HOSTEL WIFI
    # --------------------------------------------------------

    if (
        "wifi in hostel" in q
        or "hostel wifi" in q
    ):
        return "hostel_wifi"


    # --------------------------------------------------------
    # HOSTEL SECURITY
    # --------------------------------------------------------

    if (
        "hostel security" in q
        or "security in hostel" in q
    ):
        return "hostel_security"


    # --------------------------------------------------------
    # LAUNDRY
    # --------------------------------------------------------

    if "laundry" in q:
        return "laundry"


    # --------------------------------------------------------
    # HOSTEL COMPULSORY
    # --------------------------------------------------------

    if (
        "hostel compulsory" in q
        or "hostel mandatory" in q
    ):
        return "hostel_compulsory"


    # --------------------------------------------------------
    # VISITORS
    # --------------------------------------------------------

    if (
        "visitors" in q
        or "visitor" in q
    ):
        return "visitors"


    # --------------------------------------------------------
    # BOYS/GIRLS RULES
    # --------------------------------------------------------

    if (
        "different rules" in q
        or "rules for boys" in q
        or "rules for girls" in q
    ):
        return "hostel_rules"


    # --------------------------------------------------------
    # PARENTS
    # --------------------------------------------------------

    if (
        "parents stay" in q
        or "parent stay" in q
    ):
        return "parents_stay"


    # --------------------------------------------------------
    # MEDICAL
    # --------------------------------------------------------

    if (
        "medical support" in q
        or "medical" in q
        or "first aid" in q
    ):
        return "medical"


    # --------------------------------------------------------
    # CLEANING
    # --------------------------------------------------------

    if (
        "rooms cleaned" in q
        or "room cleaned" in q
        or "cleaning" in q
    ):
        return "room_cleaning"


    # --------------------------------------------------------
    # LATE EXIT
    # --------------------------------------------------------

    if (
        "late exit" in q
        or "late exits" in q
        or "late" in q and "exit" in q
    ):
        return "late_exit"


    # --------------------------------------------------------
    # APPLY HOSTEL
    # --------------------------------------------------------

    if (
        "apply for hostel" in q
        or "hostel application" in q
        or "how to apply hostel" in q
    ):
        return "apply_hostel"


    return None


# ============================================================
# INTENT → PDF QUESTION
# ============================================================

INTENT_QUESTIONS = {

    "location":
        "Where is VIET located?",

    "established":
        "When was VIET established?",

    "approvals":
        "VIET approvals/accreditations?",

    "affiliation":
        "Is the college affiliated with a university?",

    "autonomous":
        "Is the college autonomous?",

    "campus":
        "Campus size of VIET?",

    "total_courses":
        "Total courses at VIET?",

    "flagship":
        "VIET's flagship course?",

    "faculty_strength":
        "Total faculty strength?",

    "website":
        "VIET official website?",

    "contact":
        "VIET contact numbers?",

    "btech_branches":
        "B.Tech branches offered?",

    "cse_seats":
        "B.Tech CSE seat intake?",

    "btech_first_fee":
        "B.Tech first year fees?",

    "btech_total_fee":
        "B.Tech total 4-year fees?",

    "btech_admission":
        "B.Tech admission criteria?",

    "lateral_entry":
        "Lateral entry B.Tech available?",

    "management_quota":
        "Management quota seats?",

    "btech_duration":
        "B.Tech duration?",

    "attendance":
        "Minimum attendance required?",

    "btech_exam_pattern":
        "B.Tech exams pattern?",

    "eamcet_cutoff":
        "AP EAMCET 2025 CSE cutoff?",

    "jee_main":
        "JEE Main admissions accepted?",

    "btech_scholarship":
        "B.Tech scholarship eligibility?",

    "btech_hostel_mandatory":
        "Hostel mandatory for B.Tech?",

    "uniform":
        "B.Tech uniform required?",

    "mba_duration":
        "MBA course duration?",

    "mba_fee":
        "MBA first year fees?",

    "mca_seats":
        "MCA seats available?",

    "mca_eligibility":
        "MCA eligibility?",

    "mtech_specializations":
        "M.Tech specializations?",

    "mtech_gate":
        "M.Tech GATE required?",

    "mba_placement":
        "MBA placement average?",

    "mca_fee":
        "MCA total fees?",

    "pg_hostel":
        "PG hostel separate?",

    "icet_cutoff":
        "AP ICET cutoff MBA?",

    "placement_rate":
        "VIET placement rate overall?",

    "highest_package":
        "Highest package offered?",

    "average_cse_package":
        "Average CSE package?",

    "recruiting_companies":
        "Top recruiting companies?",

    "placement_training":
        "Placement training provided?",

    "internships":
        "Internship opportunities?",

    "international_package":
        "Highest international package?",

    "boys_hostel_capacity":
        "Boys hostel capacity?",

    "girls_hostel_capacity":
        "Girls hostel capacity?",

    "hostel_fee":
        "Hostel fees per year?",

    "hostel_facility":
        "Does VIET provide hostel facilities?",

    "hostel_furnished":
        "Are hostel rooms furnished?",

    "wifi":
        "WiFi availability?",

    "sports":
        "Sports facilities?",

    "vidya_deevena":
        "Jagananna Vidya Deevena eligibility?",

    "ebc":
        "EBC scholarship amount?",

    "installment":
        "Fee installment facility?",

    "internal_exams":
        "Internal exams frequency?",

    "faculty_phd":
        "Faculty PhD percentage?",

    "student_faculty":
        "Student-faculty ratio?",

    "fests":
        "College fests count?",

    "bus_facility":
        "Does VIET provide bus transportation facilities?",

    "bus_areas":
        "From which areas do college buses operate?",

    "bus_students_staff":
        "Is bus facility for both students and staff?",

    "bus_optional":
        "Is bus service optional?",

    "bus_fee":
        "What is the bus fee?",

    "bus_academic_years":
        "Buses for all academic years?",

    "number_of_buses":
        "How many buses?",

    "bus_working_days":
        "Buses on all working days?",

    "bus_exams":
        "Buses during exams?",

    "bus_safety":
        "Are buses safe?",

    "bus_timetable":
        "Fixed timetable?",

    "bus_contact":
        "Contact for bus details?",

    "separate_hostels":
        "Separate hostels for boys/girls?",

    "room_sharing":
        "Rooms shared or single?",

    "hostel_food":
        "Food in hostel?",

    "mess_fee":
        "Mess fee included?",

    "hostel_wifi":
        "Wi-Fi in hostel?",

    "hostel_security":
        "Security?",

    "laundry":
        "Laundry?",

    "hostel_compulsory":
        "Hostel compulsory?",

    "visitors":
        "Visitors allowed?",

    "hostel_rules":
        "Different rules for boys/girls?",

    "parents_stay":
        "Parents stay?",

    "medical":
        "Medical support?",

    "room_cleaning":
        "Rooms cleaned?",

    "late_exit":
        "Late exits?",

    "apply_hostel":
        "Apply for hostel?"
}


# ============================================================
# FIND PDF ANSWER FOR INTENT
# ============================================================

def answer_from_intent(intent):

    if not intent:
        return None

    target_question = INTENT_QUESTIONS.get(intent)

    if not target_question:
        return None

    target_clean = clean_text(
        target_question
    )

    best_pair = None
    best_score = 0


    for pair in QA_PAIRS:

        stored_question = clean_text(
            pair["question"]
        )

        score = SequenceMatcher(
            None,
            target_clean,
            stored_question
        ).ratio()


        if score > best_score:

            best_score = score
            best_pair = pair


    if best_pair and best_score >= 0.55:

        return best_pair["answer"]


    return None


# ============================================================
# MAIN FIND ANSWER FUNCTION
# ============================================================

def find_answer(user_question):

    if not user_question:

        return "Please ask a question."


    # --------------------------------------------------------
    # Detect intent
    # --------------------------------------------------------

    intent = detect_intent(
        user_question
    )


    # --------------------------------------------------------
    # Use exact PDF Q&A based on intent
    # --------------------------------------------------------

    if intent:

        answer = answer_from_intent(
            intent
        )

        if answer:

            print(
                f"[INTENT] {intent}"
            )

            print(
                f"[ANSWER] {answer}"
            )

            return answer


    # --------------------------------------------------------
    # Fallback similarity matching
    # --------------------------------------------------------

    user_clean = clean_text(
        user_question
    )

    user_words = get_words(
        user_question
    )


    best_pair = None
    best_score = 0


    for pair in QA_PAIRS:

        pdf_question = pair["question"]

        pdf_clean = clean_text(
            pdf_question
        )

        pdf_words = get_words(
            pdf_question
        )


        # Exact match
        if user_clean == pdf_clean:

            return pair["answer"]


        common = (
            user_words & pdf_words
        )


        if not common:
            continue


        # Require meaningful overlap
        user_ratio = (
            len(common)
            / max(len(user_words), 1)
        )

        pdf_ratio = (
            len(common)
            / max(len(pdf_words), 1)
        )


        similarity = SequenceMatcher(
            None,
            user_clean,
            pdf_clean
        ).ratio()


        score = (
            user_ratio * 0.50
            +
            pdf_ratio * 0.25
            +
            similarity * 0.25
        )


        if score > best_score:

            best_score = score

            best_pair = pair


    if best_pair and best_score >= 0.45:

        print(
            "[SIMILARITY]",
            best_pair["question"]
        )

        print(
            "[ANSWER]",
            best_pair["answer"]
        )

        return best_pair["answer"]


    # --------------------------------------------------------
    # No answer
    # --------------------------------------------------------

    return (
        "I'm sorry, I couldn't find an answer to that "
        "question in my college information. "
        "Please ask me about VIET courses, admissions, "
        "fees, placements, hostel, scholarships, "
        "transportation, examinations or other college "
        "facilities."
    )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("TESTING PDF CHATBOT")
    print("----------------------------")

    tests = [

        "When was VIET established?",

        "location",

        "courses",

        "What courses are available?",

        "admissions",

        "What are the B.Tech admission criteria?",

        "fees",

        "What are the B.Tech first year fees?",

        "Top recruiting companies",

        "placements",

        "hostel",

        "transportation",

        "bus fee",

        "wifi",

        "scholarship"

    ]


    for question in tests:

        print()
        print("QUESTION:", question)

        print(
            "ANSWER:",
            find_answer(question)
        )