"""Seed script to populate the knowledge base tables with realistic sample data."""

import os
import sys
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, engine, Base
from models.hospital import Specialty, Doctor, AppointmentSlot
from models.knowledge import Service, DoctorProfile, Package, InsurancePlan, FAQ, Testimonial


def seed_knowledge():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # First ensure specialties and doctors exist (run seed_doctors first or create here)
    specialties = {}
    for name in ["Orthopedics", "Cardiology", "Pediatrics", "Diagnostics", "Dentistry", "Ophthalmology", "Obstetrics", "Health Checkup", "General Medicine"]:
        spec = db.query(Specialty).filter(Specialty.name == name).first()
        if not spec:
            spec = Specialty(name=name, preparation_instructions="")
            db.add(spec)
            db.commit()
            db.refresh(spec)
        specialties[name] = spec

    # Ensure doctors exist
    doctors_data = [
        ("Dr. Rajesh Menon", "Orthopedics"),
        ("Dr. Sunita Kapoor", "Cardiology"),
        ("Dr. Anil Gupta", "Pediatrics"),
        ("Dr. Priya Sharma", "Dentistry"),
        ("Dr. Vikram Reddy", "Ophthalmology"),
        ("Dr. Meera Iyer", "Obstetrics"),
        ("Dr. Arjun Nair", "General Medicine"),
    ]
    doctors = {}
    for doc_name, spec_name in doctors_data:
        doc = db.query(Doctor).filter(Doctor.name == doc_name).first()
        if not doc:
            doc = Doctor(name=doc_name, specialty_id=specialties[spec_name].id)
            db.add(doc)
            db.commit()
            db.refresh(doc)
        doctors[doc_name] = doc

    # ── 1. SERVICES ──
    print("Seeding services...")
    services_data = [
        # Orthopedics
        {"specialty": "Orthopedics", "name": "Knee Replacement Surgery", "description": "Total or partial knee replacement for patients with severe arthritis or knee damage. Uses latest prosthetic implants.", "duration_minutes": 120, "consultation_fee": 1200, "procedure_cost_min": 180000, "procedure_cost_max": 350000, "preparation": "Fast for 8 hours before surgery. Bring previous X-rays and MRI reports. Stop blood thinners 7 days before.", "recovery_info": "3-5 day hospital stay. 6-8 weeks physiotherapy. Full recovery in 3-6 months."},
        {"specialty": "Orthopedics", "name": "Hip Replacement Surgery", "description": "Total hip arthroplasty for hip joint damage due to arthritis, fractures, or avascular necrosis.", "duration_minutes": 150, "consultation_fee": 1200, "procedure_cost_min": 200000, "procedure_cost_max": 400000, "preparation": "Pre-operative blood tests required. Fast for 8 hours. Bring all imaging reports.", "recovery_info": "4-6 day hospital stay. Walker needed for 4-6 weeks. Full mobility in 3 months."},
        {"specialty": "Orthopedics", "name": "Arthroscopy (Knee/Shoulder)", "description": "Minimally invasive keyhole surgery to diagnose and treat joint problems like ligament tears, cartilage damage.", "duration_minutes": 60, "consultation_fee": 1200, "procedure_cost_min": 50000, "procedure_cost_max": 120000, "preparation": "Fast for 6 hours. Bring MRI reports. Wear loose comfortable clothing.", "recovery_info": "Day surgery or 1 night stay. Return to desk work in 1 week. Sports in 6-12 weeks."},
        {"specialty": "Orthopedics", "name": "Fracture Treatment & Casting", "description": "Emergency and scheduled treatment for bone fractures including casting, splinting, and surgical fixation.", "duration_minutes": 45, "consultation_fee": 800, "procedure_cost_min": 5000, "procedure_cost_max": 80000, "preparation": "Bring X-ray reports if available. No fasting needed for casting.", "recovery_info": "Cast for 4-8 weeks depending on fracture. Follow-up X-rays every 2 weeks."},
        {"specialty": "Orthopedics", "name": "Physiotherapy Session", "description": "Individual physiotherapy sessions for post-surgery rehab, sports injuries, chronic pain, and mobility issues.", "duration_minutes": 45, "consultation_fee": 600, "procedure_cost_min": 500, "procedure_cost_max": 1500, "preparation": "Wear comfortable clothing. Bring referral letter if post-surgery.", "recovery_info": "Typically 10-15 sessions over 6-8 weeks. Home exercises prescribed."},
        # Cardiology
        {"specialty": "Cardiology", "name": "Cardiac Consultation & ECG", "description": "Comprehensive cardiac evaluation including physical exam, ECG, and risk assessment. Ideal for chest pain, palpitations, breathlessness.", "duration_minutes": 30, "consultation_fee": 1000, "procedure_cost_min": 1000, "procedure_cost_max": 2500, "preparation": "Fast for 12 hours if lipid profile needed. Bring list of current medications. Avoid caffeine 24 hours before.", "recovery_info": "No recovery needed. Reports available same day."},
        {"specialty": "Cardiology", "name": "2D Echocardiography", "description": "Non-invasive ultrasound imaging of the heart to assess heart function, valve health, and structural abnormalities.", "duration_minutes": 30, "consultation_fee": 1000, "procedure_cost_min": 2000, "procedure_cost_max": 3500, "preparation": "No special preparation. Wear a two-piece outfit for easy chest access.", "recovery_info": "No recovery needed. Results within 1 hour."},
        {"specialty": "Cardiology", "name": "Coronary Angiography", "description": "Diagnostic procedure using X-ray imaging to visualize coronary arteries and detect blockages.", "duration_minutes": 60, "consultation_fee": 1500, "procedure_cost_min": 25000, "procedure_cost_max": 40000, "preparation": "Fast for 6-8 hours. Blood tests required beforehand. Stop certain medications as advised.", "recovery_info": "Day procedure. Rest for 24 hours. Avoid heavy lifting for 48 hours."},
        {"specialty": "Cardiology", "name": "Angioplasty & Stenting", "description": "Minimally invasive procedure to open blocked coronary arteries using balloon catheter and stent placement.", "duration_minutes": 90, "consultation_fee": 1500, "procedure_cost_min": 150000, "procedure_cost_max": 350000, "preparation": "Fasting required. Pre-procedure blood work and ECG mandatory. Hospital admission needed.", "recovery_info": "1-2 day hospital stay. Resume normal activities in 1 week. Lifelong medications prescribed."},
        # Pediatrics
        {"specialty": "Pediatrics", "name": "Well-Child Consultation", "description": "Routine checkup for children including growth monitoring, developmental assessment, and vaccination review.", "duration_minutes": 30, "consultation_fee": 800, "procedure_cost_min": 800, "procedure_cost_max": 1500, "preparation": "Bring vaccination records and previous health reports. Note down any concerns.", "recovery_info": "N/A"},
        {"specialty": "Pediatrics", "name": "Vaccination (Single Dose)", "description": "All standard childhood vaccinations available including Hepatitis, MMR, DPT, Polio, Pneumococcal, and optional vaccines.", "duration_minutes": 15, "consultation_fee": 500, "procedure_cost_min": 500, "procedure_cost_max": 3500, "preparation": "Child should not have fever. Bring vaccination card. Keep child hydrated.", "recovery_info": "Mild fever or soreness possible for 1-2 days. Paracetamol as prescribed."},
        {"specialty": "Pediatrics", "name": "Pediatric Emergency Consultation", "description": "Urgent evaluation for high fever, breathing difficulty, seizures, severe infections, or injuries in children.", "duration_minutes": 30, "consultation_fee": 1200, "procedure_cost_min": 1200, "procedure_cost_max": 5000, "preparation": "No preparation needed for emergencies. Bring any medications child is currently taking.", "recovery_info": "Depends on condition. Follow-up within 48 hours recommended."},
        # Diagnostics
        {"specialty": "Diagnostics", "name": "MRI Scan", "description": "High-resolution magnetic resonance imaging for brain, spine, joints, and soft tissue evaluation.", "duration_minutes": 45, "consultation_fee": 0, "procedure_cost_min": 5000, "procedure_cost_max": 12000, "preparation": "Remove all metal objects. Inform if you have implants or pacemaker. Fast for 4 hours if contrast needed.", "recovery_info": "No recovery needed. Reports in 24-48 hours."},
        {"specialty": "Diagnostics", "name": "CT Scan", "description": "Computed tomography scan for chest, abdomen, brain, and skeletal imaging with 3D reconstruction.", "duration_minutes": 20, "consultation_fee": 0, "procedure_cost_min": 3000, "procedure_cost_max": 8000, "preparation": "Fast for 4 hours if contrast required. Inform about allergies and kidney conditions.", "recovery_info": "No recovery needed. Reports in 4-6 hours."},
        {"specialty": "Diagnostics", "name": "Complete Blood Panel (CBC + Lipid + Thyroid + Sugar)", "description": "Comprehensive blood work including complete blood count, lipid profile, thyroid function, and blood sugar levels.", "duration_minutes": 15, "consultation_fee": 0, "procedure_cost_min": 1200, "procedure_cost_max": 2500, "preparation": "12-hour fasting required. Avoid alcohol 24 hours before. Morning samples preferred.", "recovery_info": "Reports available same day or within 24 hours."},
        # Dentistry
        {"specialty": "Dentistry", "name": "Dental Consultation & Cleaning", "description": "Comprehensive dental exam with X-rays, scaling, and polishing. Includes cavity check and gum assessment.", "duration_minutes": 45, "consultation_fee": 500, "procedure_cost_min": 500, "procedure_cost_max": 2000, "preparation": "Brush teeth before visit. List any dental concerns or pain areas.", "recovery_info": "Mild sensitivity for 1-2 days after cleaning is normal."},
        {"specialty": "Dentistry", "name": "Dental Implant (Single Tooth)", "description": "Permanent titanium implant to replace missing tooth. Includes implant, abutment, and ceramic crown.", "duration_minutes": 90, "consultation_fee": 500, "procedure_cost_min": 25000, "procedure_cost_max": 45000, "preparation": "Dental X-ray and CT scan required. Inform about blood thinners or medical conditions.", "recovery_info": "Soft diet for 1 week. Full integration in 3-6 months. Crown placed after healing."},
        {"specialty": "Dentistry", "name": "Root Canal Treatment", "description": "Endodontic treatment to save severely infected or damaged teeth. Includes post and crown if needed.", "duration_minutes": 60, "consultation_fee": 500, "procedure_cost_min": 5000, "procedure_cost_max": 12000, "preparation": "Eat before the appointment (numbness lasts 2-3 hours). Bring dental X-rays if available.", "recovery_info": "Mild discomfort for 2-3 days. Avoid chewing on treated side. Crown placement in follow-up visit."},
        # Ophthalmology
        {"specialty": "Ophthalmology", "name": "Comprehensive Eye Exam", "description": "Full eye examination including visual acuity, refraction, intraocular pressure, and retinal evaluation.", "duration_minutes": 30, "consultation_fee": 800, "procedure_cost_min": 800, "procedure_cost_max": 2000, "preparation": "Bring current glasses or contact lenses. Pupils may be dilated — arrange transport home.", "recovery_info": "Dilated pupils may cause light sensitivity for 4-6 hours."},
        {"specialty": "Ophthalmology", "name": "Cataract Surgery (Phacoemulsification)", "description": "Advanced micro-incision cataract removal with premium intraocular lens implant. Day surgery procedure.", "duration_minutes": 30, "consultation_fee": 1000, "procedure_cost_min": 25000, "procedure_cost_max": 65000, "preparation": "Pre-operative eye drops for 3 days. Fast for 4 hours. Pre-op blood tests required.", "recovery_info": "Eye patch for 1 day. Eye drops for 4-6 weeks. Full vision recovery in 1-2 weeks."},
        {"specialty": "Ophthalmology", "name": "LASIK Vision Correction", "description": "Bladeless LASIK surgery using femtosecond laser for correction of myopia, hyperopia, and astigmatism.", "duration_minutes": 20, "consultation_fee": 1000, "procedure_cost_min": 35000, "procedure_cost_max": 85000, "preparation": "Stop wearing contact lenses 2 weeks before. Comprehensive eye mapping required beforehand.", "recovery_info": "Rest eyes for 24 hours. No swimming for 2 weeks. Most patients see 20/20 within days."},
        # Obstetrics
        {"specialty": "Obstetrics", "name": "Prenatal Consultation", "description": "Regular pregnancy checkup including fetal monitoring, ultrasound review, blood pressure, and weight tracking.", "duration_minutes": 30, "consultation_fee": 1000, "procedure_cost_min": 1000, "procedure_cost_max": 3000, "preparation": "Bring previous ultrasound reports and blood work. Note any new symptoms.", "recovery_info": "N/A. Monthly visits in first two trimesters, then bi-weekly, then weekly."},
        {"specialty": "Obstetrics", "name": "Normal Delivery Package", "description": "Comprehensive delivery package including labor room, delivery, 3-day stay, neonatologist, and basic medications.", "duration_minutes": 0, "consultation_fee": 0, "procedure_cost_min": 50000, "procedure_cost_max": 80000, "preparation": "Hospital bag packed by week 36. Pre-registration recommended. Bring all pregnancy records.", "recovery_info": "2-3 day hospital stay. 6-week postpartum checkup. Lactation support available."},
    ]

    for s in services_data:
        existing = db.query(Service).filter(Service.name == s["name"]).first()
        if not existing:
            service = Service(
                specialty_id=specialties[s["specialty"]].id,
                name=s["name"],
                description=s["description"],
                duration_minutes=s["duration_minutes"],
                consultation_fee=s["consultation_fee"],
                procedure_cost_min=s["procedure_cost_min"],
                procedure_cost_max=s["procedure_cost_max"],
                is_available=True,
                preparation=s["preparation"],
                recovery_info=s["recovery_info"],
            )
            db.add(service)
    db.commit()
    print(f"  -> {len(services_data)} services seeded")

    # ── 2. DOCTOR PROFILES ──
    print("Seeding doctor profiles...")
    profiles_data = [
        {"doctor": "Dr. Rajesh Menon", "qualification": "MS Orthopedics (AIIMS Delhi), Fellowship in Joint Replacement (UK)", "experience_years": 18, "bio": "One of Bengaluru's leading joint replacement surgeons with over 3000+ successful knee and hip replacements. Pioneer of robotic-assisted surgery at HealthFirst.", "languages": "English, Hindi, Kannada, Malayalam", "consultation_fee": 1200, "rating": 4.9},
        {"doctor": "Dr. Sunita Kapoor", "qualification": "DM Cardiology (PGIMER Chandigarh), FACC (USA)", "experience_years": 22, "bio": "Senior interventional cardiologist with expertise in complex angioplasties and structural heart disease. Performed 5000+ catheterization procedures.", "languages": "English, Hindi, Punjabi", "consultation_fee": 1500, "rating": 4.8},
        {"doctor": "Dr. Anil Gupta", "qualification": "MD Pediatrics (KEM Mumbai), DCH", "experience_years": 15, "bio": "Specialist in pediatric infectious diseases and neonatal care. Known for his gentle approach with children and thorough developmental assessments.", "languages": "English, Hindi, Kannada", "consultation_fee": 800, "rating": 4.7},
        {"doctor": "Dr. Priya Sharma", "qualification": "BDS, MDS Prosthodontics (Manipal), Fellowship in Implantology", "experience_years": 12, "bio": "Expert in dental implants, cosmetic dentistry, and full-mouth rehabilitation. Uses digital smile design technology.", "languages": "English, Hindi, Kannada", "consultation_fee": 500, "rating": 4.8},
        {"doctor": "Dr. Vikram Reddy", "qualification": "MS Ophthalmology (LVPEI), Fellowship in Cornea & Refractive Surgery", "experience_years": 16, "bio": "Performed over 10,000 cataract surgeries and 2000+ LASIK procedures. Specialist in corneal transplants and advanced refractive corrections.", "languages": "English, Hindi, Telugu, Kannada", "consultation_fee": 1000, "rating": 4.9},
        {"doctor": "Dr. Meera Iyer", "qualification": "MD Obstetrics & Gynecology (St. John's Bengaluru), Fellowship in High-Risk Pregnancy", "experience_years": 14, "bio": "Specialist in high-risk pregnancies, minimally invasive gynecological surgeries, and fertility consultations. Over 2500 deliveries handled.", "languages": "English, Kannada, Tamil, Hindi", "consultation_fee": 1000, "rating": 4.7},
        {"doctor": "Dr. Arjun Nair", "qualification": "MD General Medicine (CMC Vellore), MRCP (UK)", "experience_years": 20, "bio": "Senior physician with expertise in diabetes management, hypertension, and preventive health. Heads the Executive Health Checkup program.", "languages": "English, Hindi, Malayalam, Kannada", "consultation_fee": 800, "rating": 4.6},
    ]

    for p in profiles_data:
        doc = doctors.get(p["doctor"])
        if doc:
            existing = db.query(DoctorProfile).filter(DoctorProfile.doctor_id == doc.id).first()
            if not existing:
                profile = DoctorProfile(
                    doctor_id=doc.id,
                    qualification=p["qualification"],
                    experience_years=p["experience_years"],
                    bio=p["bio"],
                    languages=p["languages"],
                    consultation_fee=p["consultation_fee"],
                    rating=p["rating"],
                )
                db.add(profile)
    db.commit()
    print(f"  -> {len(profiles_data)} doctor profiles seeded")

    # ── 3. PACKAGES ──
    print("Seeding packages...")
    packages_data = [
        {
            "name": "Basic Health Checkup",
            "description": "Essential screening for adults. Ideal for annual health monitoring and early detection of common conditions.",
            "includes": json.dumps(["Complete Blood Count (CBC)", "Blood Sugar (Fasting & PP)", "Lipid Profile", "Liver Function Test", "Kidney Function Test", "Urine Analysis", "BMI Assessment", "Doctor Consultation"]),
            "price": 1999,
            "duration_hours": 2.0,
        },
        {
            "name": "Executive Health Checkup",
            "description": "Comprehensive screening for professionals aged 30+. Covers cardiac, metabolic, and cancer markers.",
            "includes": json.dumps(["Everything in Basic Package", "ECG", "Chest X-Ray", "Thyroid Profile (T3, T4, TSH)", "HbA1c", "Vitamin D & B12", "PSA (Men) / Pap Smear (Women)", "Eye Checkup", "Dental Screening", "Dietician Consultation", "Senior Doctor Consultation"]),
            "price": 4999,
            "duration_hours": 4.0,
        },
        {
            "name": "Cardiac Health Package",
            "description": "Specialized cardiac screening for those with family history of heart disease, hypertension, or diabetes.",
            "includes": json.dumps(["2D Echocardiography", "ECG", "Treadmill Test (TMT)", "Lipid Profile", "HbA1c", "hs-CRP", "Homocysteine", "Blood Pressure Monitoring", "Cardiologist Consultation"]),
            "price": 6999,
            "duration_hours": 3.0,
        },
        {
            "name": "Women's Wellness Package",
            "description": "Complete health screening designed for women. Includes gynecological evaluation and bone health assessment.",
            "includes": json.dumps(["Complete Blood Count", "Thyroid Profile", "Vitamin D & B12", "Iron Studies", "Pap Smear", "Breast Examination", "Pelvic Ultrasound", "Bone Density Scan (DEXA)", "Gynecologist Consultation", "Dietician Consultation"]),
            "price": 5999,
            "duration_hours": 3.5,
        },
    ]

    for p in packages_data:
        existing = db.query(Package).filter(Package.name == p["name"]).first()
        if not existing:
            package = Package(
                name=p["name"],
                description=p["description"],
                includes=p["includes"],
                price=p["price"],
                duration_hours=p["duration_hours"],
                is_active=True,
            )
            db.add(package)
    db.commit()
    print(f"  -> {len(packages_data)} packages seeded")

    # ── 4. INSURANCE PLANS ──
    print("Seeding insurance plans...")
    insurance_data = [
        {"provider_name": "Star Health", "plan_types": "Cashless, Reimbursement", "covered_services": "All inpatient procedures, ICU, surgeries, day-care procedures (cataract, dialysis). Outpatient consultations covered under select plans.", "network_tier": "Preferred", "tpa_name": "Medi Assist", "helpdesk_number": "1800-425-2255", "notes": "Pre-authorization required for planned surgeries. 24-hour emergency admissions auto-approved. Room rent capped at ₹5000/day on base plans."},
        {"provider_name": "HDFC ERGO", "plan_types": "Cashless, Reimbursement", "covered_services": "Inpatient hospitalization, pre and post hospitalization (30/60 days), day-care procedures, ambulance charges up to ₹2000.", "network_tier": "Preferred", "tpa_name": "Paramount Health Services", "helpdesk_number": "1800-266-0700", "notes": "Cashless approval within 4 hours for planned admissions. No sub-limits on Optima Restore plan. 2-year waiting period for pre-existing diseases."},
        {"provider_name": "ICICI Lombard", "plan_types": "Cashless, Reimbursement", "covered_services": "Inpatient treatment, AYUSH treatments, organ donor expenses, maternity benefits (after 2 years waiting). Mental health covered.", "network_tier": "Standard", "tpa_name": "ICICI Lombard (in-house TPA)", "helpdesk_number": "1800-266-7888", "notes": "Digital cashless claims via IL TakeCare app. Pre-authorization needed 48 hours before planned admission."},
        {"provider_name": "Niva Bupa", "plan_types": "Cashless, Reimbursement", "covered_services": "Hospitalization, day-care, pre/post hospitalization, annual health checkup, second opinion benefit. Maternity on select plans.", "network_tier": "Preferred", "tpa_name": "Niva Bupa (in-house)", "helpdesk_number": "1800-200-1245", "notes": "Fastest cashless approval in Bengaluru (avg 2 hours). No room rent limits on ReAssure plan. Covers modern treatments (robotic surgery, stem cell therapy)."},
        {"provider_name": "CGHS (Central Government Health Scheme)", "plan_types": "Cashless (empanelled), Reimbursement", "covered_services": "All inpatient and outpatient services as per CGHS rates. Surgeries, diagnostics, medicines as per approved list.", "network_tier": "Government Empanelled", "tpa_name": "N/A — Direct CGHS", "helpdesk_number": "011-2306-2400", "notes": "Valid CGHS card and referral letter from CGHS dispensary required. Rates as per CGHS schedule. Some procedures need prior permission from CMO."},
        {"provider_name": "Aditya Birla Health", "plan_types": "Cashless, Reimbursement", "covered_services": "Inpatient, day-care, wellness benefits, chronic disease management. Unique HealthReturns program gives premium discounts for healthy habits.", "network_tier": "Standard", "tpa_name": "Medi Assist", "helpdesk_number": "1800-270-7000", "notes": "Earn up to 30% premium discount through HealthReturns wellness rewards. Pre-authorization within 6 hours. Covers AYUSH treatments."},
    ]

    for ip in insurance_data:
        existing = db.query(InsurancePlan).filter(InsurancePlan.provider_name == ip["provider_name"]).first()
        if not existing:
            plan = InsurancePlan(**ip)
            db.add(plan)
    db.commit()
    print(f"  -> {len(insurance_data)} insurance plans seeded")

    # ── 5. FAQs ──
    print("Seeding FAQs...")
    faqs_data = [
        # Visiting
        {"category": "visiting", "question": "What are the visiting hours?", "answer": "General Ward: 4:00 PM to 7:00 PM daily. ICU: 11:00 AM to 12:00 PM and 5:00 PM to 6:00 PM (max 2 visitors at a time).", "keywords": "visit, hours, timing, when, see patient"},
        {"category": "visiting", "question": "Can I stay overnight with the patient?", "answer": "Yes, one attendant is allowed to stay overnight in general and private rooms. A foldable bed is provided. ICU does not allow overnight attendants.", "keywords": "stay, overnight, attendant, accompany, night"},
        # Parking
        {"category": "parking", "question": "Is parking available?", "answer": "Yes, 24/7 underground parking with 500+ spots. First 2 hours free for patients. Valet service at the main entrance for ₹100.", "keywords": "park, car, vehicle, valet, parking"},
        # Billing
        {"category": "billing", "question": "How much does a general consultation cost?", "answer": "General physician consultation: ₹600. Specialist consultations: ₹800-₹1500 depending on the doctor. Follow-up visits within 7 days: 50% off.", "keywords": "cost, price, fee, charge, consultation, pay, how much, rate"},
        {"category": "billing", "question": "What payment methods do you accept?", "answer": "Cash, all major credit/debit cards, UPI (GPay, PhonePe, Paytm), net banking, and EMI options (0% EMI on HDFC/ICICI cards for procedures above ₹50,000).", "keywords": "payment, pay, card, upi, emi, cash, gpay, paytm"},
        {"category": "billing", "question": "Do you offer EMI or payment plans for surgeries?", "answer": "Yes! 0% EMI available on HDFC and ICICI credit cards for procedures above ₹50,000 (3/6/9 month tenure). We also partner with Bajaj Finserv for no-cost EMI.", "keywords": "emi, installment, finance, payment plan, loan"},
        # Insurance
        {"category": "insurance", "question": "Which insurance providers do you accept?", "answer": "Star Health, HDFC ERGO, ICICI Lombard, Niva Bupa, CGHS, and Aditya Birla Health. Cashless facility available for all listed providers.", "keywords": "insurance, accept, cover, cashless, provider, which"},
        {"category": "insurance", "question": "How does cashless treatment work?", "answer": "Show your insurance card at admission. We send pre-authorization to your insurer (approval in 2-6 hours for planned, instant for emergency). You only pay the non-covered amount.", "keywords": "cashless, how, process, claim, insurance work"},
        # Telemedicine
        {"category": "telemedicine", "question": "Do you offer online/video consultations?", "answer": "Yes! Tele-consultations available for General Medicine, Dermatology, Psychiatry, Pediatrics follow-ups, and Dietician consultations. Book via our website or WhatsApp.", "keywords": "online, video, tele, virtual, remote, consultation, telemedicine"},
        # Pharmacy
        {"category": "pharmacy", "question": "Do you have a pharmacy on-site?", "answer": "Yes, our pharmacy is open 24/7 and located on the ground floor next to the Emergency entrance. We stock all prescribed medications and offer 10% discount to inpatients.", "keywords": "pharmacy, medicine, drug, tablet, prescription, medical store"},
        # Emergency
        {"category": "emergency", "question": "What should I do in a medical emergency?", "answer": "Call our emergency number 1066 or come directly to our 24/7 Emergency Department. We have dedicated trauma bays, on-call specialists, and ambulance service (call +91 8000 123 456).", "keywords": "emergency, urgent, ambulance, accident, icu, critical, 1066"},
        {"category": "emergency", "question": "Do you have ambulance service?", "answer": "Yes, 24/7 ambulance service with ALS (Advanced Life Support) equipped vehicles. Call +91 8000 123 456. Average response time in Bengaluru: 15-20 minutes.", "keywords": "ambulance, transport, pickup, emergency vehicle"},
        # General
        {"category": "general", "question": "Where is the hospital located?", "answer": "123 Healthcare Avenue, Tech Park District, Bengaluru, Karnataka 560100. Near Manyata Tech Park. 15 minutes from Kempegowda International Airport.", "keywords": "location, where, address, direction, map, how to reach"},
        {"category": "general", "question": "What specialties are available?", "answer": "Orthopedics, Cardiology, Pediatrics, Diagnostics, Dentistry, Ophthalmology, Obstetrics & Gynecology, General Medicine, and Health Checkup programs.", "keywords": "specialty, department, speciality, available, offer, which"},
        {"category": "general", "question": "What are the hospital timings?", "answer": "OPD: 8:00 AM to 8:00 PM (Mon-Sat), 9:00 AM to 2:00 PM (Sun). Emergency & Pharmacy: 24/7. Diagnostic Lab: 7:00 AM to 9:00 PM.", "keywords": "timing, open, close, hours, when open, opd, schedule"},
        {"category": "general", "question": "Do you have international patient services?", "answer": "Yes! Dedicated International Patient Desk with visa assistance, airport pickup, translator services (10+ languages), and special international patient rooms.", "keywords": "international, foreign, nri, abroad, overseas, visa, medical tourism"},
        # Specific services
        {"category": "service", "question": "How long does a knee replacement surgery take?", "answer": "The surgery itself takes 1.5-2 hours. With pre-op and recovery room, plan for about 4-5 hours at the hospital. Hospital stay is 3-5 days.", "keywords": "knee replacement, how long, surgery time, duration, knee"},
        {"category": "service", "question": "What is included in the health checkup packages?", "answer": "We offer 4 packages: Basic (₹1,999), Executive (₹4,999), Cardiac (₹6,999), and Women's Wellness (₹5,999). Each includes blood tests, imaging, and doctor consultations. Ask for details on any specific package.", "keywords": "package, checkup, health check, screening, full body, what included"},
    ]

    for f in faqs_data:
        existing = db.query(FAQ).filter(FAQ.question == f["question"]).first()
        if not existing:
            faq = FAQ(
                category=f["category"],
                question=f["question"],
                answer=f["answer"],
                keywords=f["keywords"],
                specialty_id=None,
            )
            db.add(faq)
    db.commit()
    print(f"  -> {len(faqs_data)} FAQs seeded")

    # ── 6. TESTIMONIALS ──
    print("Seeding testimonials...")
    testimonials_data = [
        {"patient_name": "Ramesh K.", "specialty": "Orthopedics", "service_name": "Knee Replacement", "rating": 5, "review_text": "Dr. Rajesh Menon literally gave me a new life. I was unable to walk for 2 years and now I'm trekking again! The entire team was caring and professional. The robotic surgery made recovery so much faster."},
        {"patient_name": "Anita S.", "specialty": "Cardiology", "service_name": "Angioplasty", "rating": 5, "review_text": "Dr. Sunita Kapoor saved my husband's life. We came in with chest pain at 2 AM and within 90 minutes he had a stent placed. The emergency response was incredible. Forever grateful."},
        {"patient_name": "Pradeep M.", "specialty": "Orthopedics", "service_name": "Hip Replacement", "rating": 4, "review_text": "Very professional surgery and excellent post-op care. Dr. Menon explained everything clearly. Only minor concern was the initial waiting time for the first consultation, but the surgery itself was flawless."},
        {"patient_name": "Lakshmi R.", "specialty": "Obstetrics", "service_name": "Normal Delivery", "rating": 5, "review_text": "Dr. Meera Iyer made my pregnancy journey stress-free. She was available anytime I had concerns. The delivery was smooth, and the nursing staff was exceptional. The lactation support was very helpful."},
        {"patient_name": "Suresh N.", "specialty": "Ophthalmology", "service_name": "Cataract Surgery", "rating": 5, "review_text": "Got cataract surgery done for both eyes. Dr. Vikram Reddy is a magician! The surgery took only 20 minutes per eye and I could see clearly the very next day. Highly recommend."},
        {"patient_name": "Kavitha J.", "specialty": "Dentistry", "service_name": "Dental Implant", "rating": 4, "review_text": "Dr. Priya Sharma placed two implants and they look completely natural. The digital planning she showed me before the procedure was impressive. Healing took about 4 months but the result is perfect."},
        {"patient_name": "Mohammed A.", "specialty": "Cardiology", "service_name": "Cardiac Health Checkup", "rating": 5, "review_text": "The cardiac health package was thorough and well-organized. Everything was done in one morning. Dr. Kapoor's team detected early signs of a block that we caught just in time. This checkup saved my life."},
        {"patient_name": "Deepa V.", "specialty": "Pediatrics", "service_name": "Well-Child Consultation", "rating": 5, "review_text": "Dr. Anil Gupta is the most patient and caring pediatrician we've ever met. My daughter is terrified of doctors but he made her laugh and feel comfortable. We've been coming here for 3 years now."},
    ]

    for t in testimonials_data:
        existing = db.query(Testimonial).filter(
            Testimonial.patient_name == t["patient_name"],
            Testimonial.service_name == t["service_name"],
        ).first()
        if not existing:
            testimonial = Testimonial(
                patient_name=t["patient_name"],
                specialty_id=specialties[t["specialty"]].id,
                service_name=t["service_name"],
                rating=t["rating"],
                review_text=t["review_text"],
                is_verified=True,
            )
            db.add(testimonial)
    db.commit()
    print(f"  -> {len(testimonials_data)} testimonials seeded")

    db.close()
    print("\n✅ Knowledge base seeded successfully!")
    print("   The AI agent can now retrieve real data for:")
    print("   - 22 medical services with pricing")
    print("   - 7 doctor profiles with qualifications")
    print("   - 4 health checkup packages")
    print("   - 6 insurance plans with coverage details")
    print("   - 18 searchable FAQs")
    print("   - 8 patient testimonials")


if __name__ == "__main__":
    seed_knowledge()
