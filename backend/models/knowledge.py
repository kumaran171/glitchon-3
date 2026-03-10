"""Knowledge Base models — structured data the AI agent retrieves to avoid hallucination."""

from sqlalchemy import Column, Integer, String, Boolean, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base


class Service(Base):
    """Medical services/treatments offered by the hospital."""
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    specialty_id = Column(Integer, ForeignKey("specialties.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    consultation_fee = Column(Integer, nullable=True)
    procedure_cost_min = Column(Integer, nullable=True)
    procedure_cost_max = Column(Integer, nullable=True)
    is_available = Column(Boolean, default=True, nullable=False)
    preparation = Column(Text, nullable=True)
    recovery_info = Column(Text, nullable=True)

    specialty = relationship("Specialty")


class DoctorProfile(Base):
    """Extended profile for doctors — qualifications, experience, bio."""
    __tablename__ = "doctor_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), unique=True, nullable=False)
    qualification = Column(String(300), nullable=True)
    experience_years = Column(Integer, nullable=True)
    bio = Column(Text, nullable=True)
    languages = Column(String(200), nullable=True)
    consultation_fee = Column(Integer, nullable=True)
    rating = Column(Float, nullable=True)

    doctor = relationship("Doctor")


class Package(Base):
    """Health checkup and bundled service packages."""
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    includes = Column(Text, nullable=True)  # JSON string: ["CBC", "Lipid Profile", ...]
    price = Column(Integer, nullable=False)
    duration_hours = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)


class InsurancePlan(Base):
    """Detailed insurance provider information."""
    __tablename__ = "insurance_plans"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    provider_name = Column(String(200), nullable=False, unique=True)
    plan_types = Column(String(200), nullable=True)
    covered_services = Column(Text, nullable=True)
    network_tier = Column(String(50), nullable=True)
    tpa_name = Column(String(200), nullable=True)
    helpdesk_number = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)


class FAQ(Base):
    """Searchable FAQ entries — replaces hardcoded FAQs."""
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    category = Column(String(50), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    keywords = Column(String(500), nullable=True)
    specialty_id = Column(Integer, ForeignKey("specialties.id"), nullable=True)

    specialty = relationship("Specialty")


class Testimonial(Base):
    """Patient testimonials for social proof."""
    __tablename__ = "testimonials"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_name = Column(String(100), nullable=False)
    specialty_id = Column(Integer, ForeignKey("specialties.id"), nullable=True)
    service_name = Column(String(200), nullable=True)
    rating = Column(Integer, nullable=False)
    review_text = Column(Text, nullable=False)
    is_verified = Column(Boolean, default=True, nullable=False)

    specialty = relationship("Specialty")
