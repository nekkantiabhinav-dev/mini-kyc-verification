from difflib import SequenceMatcher
from datetime import datetime,date

from customers.face_verification import generate_face_report
def normalize_name(name):
    if name:
        name=name.lower().strip()
        words=name.split()
        name=' '.join(words)
        return name
    return None
def name_match_score(entered_name, extracted_name):
    entered_name=normalize_name(entered_name)
    extracted_name=normalize_name(extracted_name)
    if entered_name and extracted_name:
        score = SequenceMatcher(None, entered_name, extracted_name).ratio() * 100
        return round(score,2)
    return None

def normalize_dob(dob):
    if dob:
        if isinstance(dob, date):
            return dob
        formats=["%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d", "%Y/%m/%d"]
        for fmt in formats:
            try:
                result = datetime.strptime(dob,fmt)
                return result.date()
            except ValueError:
                continue
    return None

def dob_match_score(entered_dob, extracted_dob):
    entered_dob=normalize_dob(entered_dob)
    extracted_dob=normalize_dob(extracted_dob)
    if entered_dob and extracted_dob:
        return 100.0 if entered_dob == extracted_dob else 0.0
    return None

def average_score(score1, score2):
    if score1 is not None and score2 is not None:
        return round((score1 + score2) / 2, 2)
    else:
        return None

def generate_verification_report(customer, pan_details, aadhaar_details):
    pan_name_score = name_match_score(
    customer.name,
    pan_details["name"])
    pan_dob_score = dob_match_score(
    customer.dob,
    pan_details["dob"])
    aadhaar_name_score = name_match_score(
    customer.name,
    aadhaar_details["name"])
    aadhaar_dob_score = dob_match_score(
    customer.dob,
    aadhaar_details["dob"])
    name_score=average_score(pan_name_score, aadhaar_name_score)
    dob_score=average_score(pan_dob_score, aadhaar_dob_score)
    face_report = generate_face_report(
    customer.pan.path,
    customer.aadhaar.path,
    customer.photo.path
    )
    face_score = face_report["face_score"]
    overall_score = calculate_overall_score(
    name_score,
    dob_score,
    face_score
    )
    review_required = (
    face_report["review_required"]
    or pan_dob_score != 100
    or aadhaar_dob_score != 100
    or name_score is None
    or name_score < 80
    or overall_score is None
    )
    return {
        "pan_name_score": pan_name_score,
        "pan_dob_score": pan_dob_score,
        "aadhaar_name_score": aadhaar_name_score,
        "aadhaar_dob_score": aadhaar_dob_score,
        "name_score": name_score,
        "dob_score": dob_score,
        "face_score": face_score,
        "face_report": face_report,
        "review_required": review_required,
        "overall_score": overall_score
    }

def calculate_overall_score(name_score, dob_score, face_score):
    if (name_score is None or dob_score is None or face_score is None):
        return None
    overall_score = (
    name_score * 0.20
    + dob_score * 0.20
    + face_score * 0.60
    )
    return round(overall_score,2)