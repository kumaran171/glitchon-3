"""Knowledge Retriever — queries the DB for relevant facts and builds dynamic AI context."""

import json
from sqlalchemy.orm import Session
from models.hospital import Specialty, Doctor, AppointmentSlot
from models.knowledge import Service, DoctorProfile, Package, InsurancePlan, FAQ, Testimonial


class KnowledgeRetriever:
    """Retrieves structured knowledge from the DB and compiles it into AI context."""

    def __init__(self, db: Session):
        self.db = db

    def get_services_by_specialty(self, specialty_name: str) -> list[dict]:
        """Get all services for a given specialty."""
        results = (
            self.db.query(Service)
            .join(Specialty)
            .filter(Specialty.name.ilike(f"%{specialty_name}%"))
            .filter(Service.is_available == True)
            .all()
        )
        return [
            {
                "name": s.name,
                "description": s.description,
                "consultation_fee": s.consultation_fee,
                "procedure_cost": f"₹{s.procedure_cost_min:,} - ₹{s.procedure_cost_max:,}"
                if s.procedure_cost_min and s.procedure_cost_max
                else None,
                "duration": f"{s.duration_minutes} minutes" if s.duration_minutes else None,
                "preparation": s.preparation,
                "recovery": s.recovery_info,
            }
            for s in results
        ]

    def get_services_by_keyword(self, keyword: str) -> list[dict]:
        """Search services by keyword in name or description."""
        results = (
            self.db.query(Service)
            .filter(
                Service.is_available == True,
                (Service.name.ilike(f"%{keyword}%"))
                | (Service.description.ilike(f"%{keyword}%")),
            )
            .all()
        )
        return [
            {
                "name": s.name,
                "description": s.description,
                "specialty": s.specialty.name if s.specialty else None,
                "consultation_fee": s.consultation_fee,
                "procedure_cost": f"₹{s.procedure_cost_min:,} - ₹{s.procedure_cost_max:,}"
                if s.procedure_cost_min and s.procedure_cost_max
                else None,
                "preparation": s.preparation,
            }
            for s in results
        ]

    def get_doctor_profiles(self, specialty_name: str = None) -> list[dict]:
        """Get doctor profiles, optionally filtered by specialty."""
        query = self.db.query(DoctorProfile).join(Doctor)
        if specialty_name:
            query = query.join(Specialty).filter(
                Specialty.name.ilike(f"%{specialty_name}%")
            )
        results = query.all()
        return [
            {
                "name": dp.doctor.name,
                "specialty": dp.doctor.specialty.name if dp.doctor.specialty else None,
                "qualification": dp.qualification,
                "experience": f"{dp.experience_years} years" if dp.experience_years else None,
                "bio": dp.bio,
                "languages": dp.languages,
                "consultation_fee": f"₹{dp.consultation_fee}" if dp.consultation_fee else None,
                "rating": f"{dp.rating}/5" if dp.rating else None,
            }
            for dp in results
        ]

    def get_insurance_info(self, provider_name: str = None) -> list[dict]:
        """Get insurance plan details, optionally filtered by provider."""
        query = self.db.query(InsurancePlan)
        if provider_name:
            query = query.filter(
                InsurancePlan.provider_name.ilike(f"%{provider_name}%")
            )
        results = query.all()
        return [
            {
                "provider": ip.provider_name,
                "plan_types": ip.plan_types,
                "covered_services": ip.covered_services,
                "network_tier": ip.network_tier,
                "tpa": ip.tpa_name,
                "helpdesk": ip.helpdesk_number,
                "notes": ip.notes,
            }
            for ip in results
        ]

    def get_packages(self) -> list[dict]:
        """Get all active health packages."""
        results = (
            self.db.query(Package).filter(Package.is_active == True).all()
        )
        return [
            {
                "name": p.name,
                "description": p.description,
                "includes": json.loads(p.includes) if p.includes else [],
                "price": f"₹{p.price:,}",
                "duration": f"{p.duration_hours} hours" if p.duration_hours else None,
            }
            for p in results
        ]

    def get_relevant_faqs(self, message: str) -> list[dict]:
        """Find FAQs matching keywords in the user message."""
        msg_lower = message.lower()
        all_faqs = self.db.query(FAQ).all()
        matched = []
        for faq in all_faqs:
            kw_list = [k.strip().lower() for k in (faq.keywords or "").split(",") if k.strip()]
            if any(kw in msg_lower for kw in kw_list):
                matched.append({"question": faq.question, "answer": faq.answer})
        # Also match by category
        if not matched:
            category_keywords = {
                "visiting": ["visit", "hour", "timing", "when"],
                "billing": ["cost", "price", "fee", "charge", "pay", "billing"],
                "parking": ["park", "car", "vehicle"],
                "insurance": ["insurance", "cashless", "cover", "claim"],
                "telemedicine": ["online", "video", "tele", "virtual"],
                "pharmacy": ["pharmacy", "medicine", "drug", "tablet"],
                "emergency": ["emergency", "urgent", "icu"],
                "general": ["about", "facility", "hospital"],
            }
            for cat, keywords in category_keywords.items():
                if any(kw in msg_lower for kw in keywords):
                    cat_faqs = self.db.query(FAQ).filter(FAQ.category == cat).all()
                    matched.extend(
                        [{"question": f.question, "answer": f.answer} for f in cat_faqs]
                    )
                    break
        return matched[:5]  # Limit to top 5 to keep context concise

    def get_testimonials(self, specialty_name: str = None) -> list[dict]:
        """Get verified testimonials, optionally by specialty."""
        query = self.db.query(Testimonial).filter(Testimonial.is_verified == True)
        if specialty_name:
            query = query.join(Specialty).filter(
                Specialty.name.ilike(f"%{specialty_name}%")
            )
        results = query.limit(3).all()
        return [
            {
                "patient": t.patient_name,
                "service": t.service_name,
                "rating": f"{t.rating}/5",
                "review": t.review_text,
            }
            for t in results
        ]

    def get_available_slots(self, specialty_name: str) -> list[dict]:
        """Get available appointment slots for a specialty."""
        results = (
            self.db.query(AppointmentSlot)
            .join(Doctor)
            .join(Specialty)
            .filter(
                Specialty.name.ilike(f"%{specialty_name}%"),
                AppointmentSlot.is_available == True,
            )
            .limit(5)
            .all()
        )
        return [
            {
                "slot_id": slot.id,
                "doctor": slot.doctor.name,
                "date": slot.date,
                "time": slot.time,
            }
            for slot in results
        ]

    def build_context(self, user_message: str, lead_context: dict = None) -> str:
        """
        Build a dynamic knowledge context string based on the user's message.
        This is appended to the static hospital info in the system prompt.
        """
        sections = []
        msg_lower = user_message.lower()

        # Determine specialty from lead context or message
        specialty = None
        if lead_context:
            specialty = lead_context.get("service_interest", "")
        specialty_name = self._detect_specialty(specialty or user_message)

        # 1. Relevant services
        services = []
        if specialty_name:
            services = self.get_services_by_specialty(specialty_name)
        # Also search by keywords from the message
        for keyword in self._extract_service_keywords(msg_lower):
            services.extend(self.get_services_by_keyword(keyword))
        # Deduplicate by name
        seen = set()
        unique_services = []
        for s in services:
            if s["name"] not in seen:
                seen.add(s["name"])
                unique_services.append(s)
        if unique_services:
            lines = ["AVAILABLE SERVICES:"]
            for s in unique_services[:6]:
                line = f"- {s['name']}"
                if s.get("procedure_cost"):
                    line += f" | Cost: {s['procedure_cost']}"
                if s.get("consultation_fee"):
                    line += f" | Consultation: ₹{s['consultation_fee']}"
                if s.get("description"):
                    line += f" | {s['description'][:100]}"
                lines.append(line)
            sections.append("\n".join(lines))

        # 2. Doctor profiles
        if specialty_name or any(w in msg_lower for w in ["doctor", "dr.", "specialist", "who"]):
            doctors = self.get_doctor_profiles(specialty_name)
            if doctors:
                lines = ["OUR DOCTORS:"]
                for d in doctors[:4]:
                    line = f"- {d['name']}"
                    if d.get("qualification"):
                        line += f" | {d['qualification']}"
                    if d.get("experience"):
                        line += f" | {d['experience']} experience"
                    if d.get("consultation_fee"):
                        line += f" | Fee: {d['consultation_fee']}"
                    if d.get("rating"):
                        line += f" | Rating: {d['rating']}"
                    lines.append(line)
                sections.append("\n".join(lines))

        # 3. Insurance info
        if any(w in msg_lower for w in ["insurance", "cashless", "cover", "claim", "star health", "hdfc", "icici", "niva", "cghs", "aditya birla"]):
            # Try to find specific provider mentioned
            provider = None
            provider_map = {
                "star": "Star Health", "hdfc": "HDFC ERGO", "icici": "ICICI Lombard",
                "niva": "Niva Bupa", "cghs": "CGHS", "aditya": "Aditya Birla",
            }
            for key, name in provider_map.items():
                if key in msg_lower:
                    provider = name
                    break
            insurance = self.get_insurance_info(provider)
            if insurance:
                lines = ["INSURANCE INFORMATION:"]
                for ip in insurance:
                    line = f"- {ip['provider']}: {ip['plan_types']}"
                    if ip.get("covered_services"):
                        line += f" | Covers: {ip['covered_services'][:80]}"
                    if ip.get("notes"):
                        line += f" | Note: {ip['notes'][:80]}"
                    lines.append(line)
                sections.append("\n".join(lines))

        # 4. Packages
        if any(w in msg_lower for w in ["package", "checkup", "check-up", "health check", "screening", "full body"]):
            packages = self.get_packages()
            if packages:
                lines = ["HEALTH PACKAGES:"]
                for p in packages:
                    includes_str = ", ".join(p["includes"][:5]) if p["includes"] else ""
                    line = f"- {p['name']} | {p['price']}"
                    if includes_str:
                        line += f" | Includes: {includes_str}"
                    if p.get("duration"):
                        line += f" | Duration: {p['duration']}"
                    lines.append(line)
                sections.append("\n".join(lines))

        # 5. FAQs
        faqs = self.get_relevant_faqs(user_message)
        if faqs:
            lines = ["RELEVANT FAQs:"]
            for f in faqs:
                lines.append(f"Q: {f['question']}\nA: {f['answer']}")
            sections.append("\n".join(lines))

        # 6. Available slots (if user asks about booking/appointment)
        if specialty_name and any(w in msg_lower for w in ["book", "appointment", "slot", "available", "schedule", "when"]):
            slots = self.get_available_slots(specialty_name)
            if slots:
                lines = ["AVAILABLE APPOINTMENT SLOTS:"]
                for s in slots:
                    lines.append(f"- {s['doctor']} | {s['date']} at {s['time']} (ID: {s['slot_id']})")
                sections.append("\n".join(lines))

        if not sections:
            return ""

        return "\n\n[RETRIEVED KNOWLEDGE]\n" + "\n\n".join(sections) + "\n[/RETRIEVED KNOWLEDGE]"

    def _detect_specialty(self, text: str) -> str | None:
        """Detect specialty from text."""
        if not text:
            return None
        lower = text.lower()
        mapping = {
            "orthop": "Orthopedics", "knee": "Orthopedics", "hip": "Orthopedics",
            "joint": "Orthopedics", "bone": "Orthopedics", "fracture": "Orthopedics",
            "cardio": "Cardiology", "heart": "Cardiology", "chest": "Cardiology",
            "pediatr": "Pediatrics", "child": "Pediatrics", "baby": "Pediatrics",
            "kid": "Pediatrics",
            "diagnos": "Diagnostics", "mri": "Diagnostics", "scan": "Diagnostics",
            "x-ray": "Diagnostics", "blood test": "Diagnostics",
            "dental": "Dentistry", "tooth": "Dentistry", "teeth": "Dentistry",
            "eye": "Ophthalmology", "vision": "Ophthalmology", "cataract": "Ophthalmology",
            "ophthal": "Ophthalmology",
            "pregnan": "Obstetrics", "matern": "Obstetrics", "obstet": "Obstetrics",
            "delivery": "Obstetrics",
            "checkup": "Health Checkup", "check-up": "Health Checkup",
            "full body": "Health Checkup",
        }
        for keyword, spec in mapping.items():
            if keyword in lower:
                return spec
        return None

    def _extract_service_keywords(self, msg_lower: str) -> list[str]:
        """Extract medical keywords from a message for service search."""
        keywords = []
        medical_terms = [
            "replacement", "surgery", "consultation", "therapy", "treatment",
            "transplant", "checkup", "screening", "imaging", "biopsy",
            "vaccination", "implant", "filling", "cleaning", "lasik",
        ]
        for term in medical_terms:
            if term in msg_lower:
                keywords.append(term)
        return keywords
