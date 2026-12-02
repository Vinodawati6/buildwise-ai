from datetime import datetime, date
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="user", nullable=False)  # user, architect, admin
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    phone = Column(String(30), default="")
    preferred_language = Column(String(20), default="en")  # en, kn, hi
    preferred_unit = Column(String(20), default="sqft")  # sqft, sqyd, sqm
    city = Column(String(120), default="Bengaluru")
    state = Column(String(120), default="Karnataka")
    country = Column(String(120), default="India")
    avatar_url = Column(String(500), default="")
    notifications_enabled = Column(Boolean, default=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="profile")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_name = Column(String(255), nullable=False)
    owner_full_name = Column(String(255), nullable=False)
    project_type = Column(String(60), default="Home", nullable=False)  # Home, Apartment, Villa, Commercial, Industrial, Warehouse, Renovation, Comparison
    status = Column(String(40), default="draft", nullable=False)  # draft, planning, in_progress, completed
    country = Column(String(100), default="India")
    state = Column(String(100), default="Karnataka")
    district = Column(String(100), default="Bengaluru Urban")
    city = Column(String(100), default="Bengaluru")
    address = Column(Text, default="")
    occupant_count = Column(Integer, default=4)
    floors = Column(Integer, default=2)
    available_budget = Column(Float, default=3500000.0)
    current_savings = Column(Float, default=1200000.0)
    monthly_income = Column(Float, default=120000.0)
    monthly_savings_capacity = Column(Float, default=45000.0)
    existing_loans = Column(Float, default=0.0)
    expected_start_date = Column(Date, nullable=True)
    expected_completion_date = Column(Date, nullable=True)
    architectural_style = Column(String(80), default="Modern")
    special_requirements = Column(Text, default="")
    is_industrial = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    owner = relationship("User", back_populates="projects")
    family_members = relationship("FamilyMember", back_populates="project", cascade="all, delete-orphan")
    land_property = relationship("LandProperty", back_populates="project", uselist=False, cascade="all, delete-orphan")
    location_data = relationship("LocationData", back_populates="project", uselist=False, cascade="all, delete-orphan")
    building_requirement = relationship("BuildingRequirement", back_populates="project", uselist=False, cascade="all, delete-orphan")
    architectural_designs = relationship("ArchitecturalDesign", back_populates="project", cascade="all, delete-orphan")
    vastu_reports = relationship("VastuReport", back_populates="project", cascade="all, delete-orphan")
    panchanga_reports = relationship("PanchangaReport", back_populates="project", cascade="all, delete-orphan")
    cost_estimates = relationship("CostEstimate", back_populates="project", cascade="all, delete-orphan")
    financial_plans = relationship("FinancialPlan", back_populates="project", cascade="all, delete-orphan")
    property_comparisons = relationship("PropertyComparison", back_populates="project", cascade="all, delete-orphan")
    construction_tasks = relationship("ConstructionTask", back_populates="project", cascade="all, delete-orphan")
    milestones = relationship("ProjectMilestone", back_populates="project", cascade="all, delete-orphan")
    expenses = relationship("Expense", back_populates="project", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="project", cascade="all, delete-orphan")
    ai_conversations = relationship("AIConversation", back_populates="project", cascade="all, delete-orphan")
    generated_reports = relationship("GeneratedReport", back_populates="project", cascade="all, delete-orphan")
    diary_entries = relationship("ConstructionDiaryEntry", back_populates="project", cascade="all, delete-orphan")
    industrial_plans = relationship("IndustrialPlan", back_populates="project", cascade="all, delete-orphan")


class FamilyMember(Base):
    __tablename__ = "family_members"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    relationship_role = Column(String(60), default="Member")  # Self, Spouse, Child, Parent, Senior, Staff
    age = Column(Integer, nullable=True)
    accessibility_needs = Column(String(255), default="")
    room_preference = Column(String(120), default="")

    project = relationship("Project", back_populates="family_members")


class LandProperty(Base):
    __tablename__ = "land_properties"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    ownership_status = Column(String(40), default="Owned")  # Owned, Looking to buy, Renting
    dimension_unit = Column(String(15), default="sqft")  # sqft, sqyd, sqm
    width_ft = Column(Float, default=30.0)
    length_ft = Column(Float, default=40.0)
    total_area_sqft = Column(Float, default=1200.0)
    total_area_sqyd = Column(Float, default=133.33)
    total_area_sqm = Column(Float, default=111.48)
    road_access = Column(String(80), default="30 ft Municipal Road")
    plot_orientation = Column(String(30), default="East")  # North, East, South, West, NE, NW, SE, SW
    corner_plot = Column(Boolean, default=False)
    soil_type = Column(String(80), default="Red Loamy (Assumed - Soil Test Required)")
    estimated_land_cost = Column(Float, default=0.0)

    project = relationship("Project", back_populates="land_property")


class LocationData(Base):
    __tablename__ = "location_data"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    latitude = Column(Float, default=12.9716)
    longitude = Column(Float, default=77.5946)
    formatted_address = Column(Text, default="Bengaluru, Karnataka, India")
    place_id = Column(String(255), default="")
    data_source = Column(String(100), default="Indicative / OpenStreetMap Fallback")
    accessibility_score = Column(Float, default=78.0)
    road_connectivity = Column(Text, default="")
    nearby_facilities = Column(JSON, default=dict)
    nearby_suppliers = Column(JSON, default=list)
    infrastructure_notes = Column(Text, default="")
    development_indicators = Column(JSON, default=dict)
    flood_environmental_risk = Column(Text, default="")
    zoning_notes = Column(Text, default="")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("Project", back_populates="location_data")


class BuildingRequirement(Base):
    __tablename__ = "building_requirements"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    bedrooms = Column(Integer, default=3)
    bathrooms = Column(Integer, default=2)
    kitchens = Column(Integer, default=1)
    kitchen_type = Column(String(60), default="Semi-Open Modular")
    living_layout = Column(String(80), default="Open Living + Dining")
    dining_layout = Column(String(80), default="Integrated 6-Seater")
    balconies = Column(Integer, default=1)
    parking_slots = Column(Integer, default=1)
    has_garden = Column(Boolean, default=True)
    has_pooja_room = Column(Boolean, default=True)
    has_utility = Column(Boolean, default=True)
    staircase_type = Column(String(60), default="Internal Dog-Legged")
    lighting_ventilation = Column(String(120), default="Cross-ventilation with central lightwell")
    preferred_orientation = Column(String(40), default="East")
    interior_style = Column(String(80), default="Warm Contemporary")
    built_up_area_sqft = Column(Float, default=1800.0)

    project = relationship("Project", back_populates="building_requirement")


class ArchitecturalDesign(Base):
    __tablename__ = "architectural_designs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    variant_tier = Column(String(60), default="Balanced")  # Compact, Balanced, Spacious
    architectural_style = Column(String(80), default="Modern")
    interior_style = Column(String(80), default="Warm Contemporary")
    plot_width_ft = Column(Float, default=30.0)
    plot_length_ft = Column(Float, default=40.0)
    floors = Column(Integer, default=2)
    built_up_area_sqft = Column(Float, default=1800.0)
    estimated_cost = Column(Float, default=3500000.0)
    concept_summary = Column(Text, default="")
    exterior_concept = Column(JSON, default=dict)
    room_interior_concepts = Column(JSON, default=list)
    kitchen_layout = Column(JSON, default=dict)
    bedroom_layouts = Column(JSON, default=list)
    bathroom_designs = Column(JSON, default=list)
    elevation_design = Column(JSON, default=dict)
    landscaping_concept = Column(JSON, default=dict)
    furniture_suggestions = Column(JSON, default=list)
    generated_image_url = Column(Text, default="")
    generation_mode = Column(String(80), default="Parametric CAD Geometry + Conceptual SVG")
    is_selected = Column(Boolean, default=False)
    disclaimer = Column(
        Text,
        default="CONCEPTUAL DESIGN ONLY: Not an approved construction or structural drawing. Must be verified by a licensed architect and structural engineer.",
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="architectural_designs")
    floor_plans = relationship("FloorPlan", back_populates="design", cascade="all, delete-orphan")


class FloorPlan(Base):
    __tablename__ = "floor_plans"

    id = Column(Integer, primary_key=True, index=True)
    design_id = Column(Integer, ForeignKey("architectural_designs.id", ondelete="CASCADE"), nullable=False, index=True)
    floor_number = Column(Integer, default=0)  # 0 = Ground, 1 = First, etc.
    floor_label = Column(String(80), default="Ground Floor")
    total_area_sqft = Column(Float, default=900.0)
    setbacks_ft = Column(JSON, default=dict)  # front, rear, left, right
    circulation_pct = Column(Float, default=14.0)
    svg_markup = Column(Text, default="")
    layout_metadata = Column(JSON, default=dict)

    design = relationship("ArchitecturalDesign", back_populates="floor_plans")
    rooms = relationship("Room", back_populates="floor_plan", cascade="all, delete-orphan")


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    floor_plan_id = Column(Integer, ForeignKey("floor_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    room_type = Column(String(60), nullable=False)
    x_ft = Column(Float, default=0.0)
    y_ft = Column(Float, default=0.0)
    width_ft = Column(Float, default=10.0)
    length_ft = Column(Float, default=12.0)
    area_sqft = Column(Float, default=120.0)
    vastu_zone = Column(String(20), default="Center")
    ventilation_notes = Column(String(255), default="")
    furniture_items = Column(JSON, default=list)

    floor_plan = relationship("FloorPlan", back_populates="rooms")


class VastuReport(Base):
    __tablename__ = "vastu_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    inputs = Column(JSON, default=dict)
    overall_score = Column(Float, default=75.0)
    kitchen_analysis = Column(JSON, default=dict)
    zone_assessments = Column(JSON, default=list)
    remedies = Column(JSON, default=list)
    engineering_safety_notes = Column(JSON, default=list)
    language = Column(String(20), default="en")
    disclaimer = Column(
        Text,
        default="Traditional cultural guidance only. Never compromise structural safety, sanitation, ventilation, fire safety, or building codes to satisfy Vastu preferences.",
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="vastu_reports")


class PanchangaReport(Base):
    __tablename__ = "panchanga_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    target_date = Column(Date, default=date.today)
    location_name = Column(String(150), default="Bengaluru, India")
    latitude = Column(Float, default=12.9716)
    longitude = Column(Float, default=77.5946)
    regional_calendar = Column(String(40), default="Amanta (South India)")
    language = Column(String(20), default="en")
    panchanga_data = Column(JSON, default=dict)
    auspicious_dates = Column(JSON, default=list)
    calculation_source = Column(String(255), default="Astronomical Solar/Lunar Ephemeris + Lahiri Chitrapaksha Ayanamsa")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="panchanga_reports")


class CostEstimate(Base):
    __tablename__ = "cost_estimates"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    city = Column(String(120), default="Bengaluru")
    district = Column(String(120), default="Bengaluru Urban")
    locality = Column(String(150), default="Standard Residential Zone")
    plot_size_sqft = Column(Float, default=1200.0)
    built_up_area_sqft = Column(Float, default=1800.0)
    floors = Column(Integer, default=2)
    construction_quality = Column(String(40), default="Standard")
    material_quality = Column(String(40), default="Standard")
    architectural_complexity = Column(String(40), default="Moderate")
    finishing_standard = Column(String(40), default="Standard")
    cost_per_sqft = Column(Float, default=2150.0)
    total_construction_cost = Column(Float, default=3870000.0)
    total_with_land = Column(Float, default=3870000.0)
    minimum_budget = Column(Float, default=3250000.0)
    standard_budget = Column(Float, default=3870000.0)
    premium_budget = Column(Float, default=4950000.0)
    contingency_reserve = Column(Float, default=387000.0)
    line_items = Column(JSON, default=list)  # Items A through T
    stage_expenses = Column(JSON, default=list)
    scenarios = Column(JSON, default=dict)  # low, medium, high
    data_source_note = Column(Text, default="")
    price_reference_date = Column(String(40), default="2026-12-01")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="cost_estimates")
    material_quantities = relationship("MaterialQuantity", back_populates="cost_estimate", cascade="all, delete-orphan")


class MaterialPrice(Base):
    __tablename__ = "material_prices"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(120), index=True, nullable=False)
    material_name = Column(String(120), nullable=False)
    unit = Column(String(40), nullable=False)
    unit_price_inr = Column(Float, nullable=False)
    quality_tier = Column(String(40), default="Standard")
    source_type = Column(String(80), default="Indicative Market Benchmark (KPWD/CPWD Reference)")
    reference_date = Column(String(40), default="2026-12-01")
    is_verified_quote = Column(Boolean, default=False)


class MaterialQuantity(Base):
    __tablename__ = "material_quantities"

    id = Column(Integer, primary_key=True, index=True)
    cost_estimate_id = Column(Integer, ForeignKey("cost_estimates.id", ondelete="CASCADE"), nullable=False, index=True)
    material_name = Column(String(120), nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(String(40), nullable=False)
    unit_rate_inr = Column(Float, nullable=False)
    total_cost_inr = Column(Float, nullable=False)
    notes = Column(String(255), default="")

    cost_estimate = relationship("CostEstimate", back_populates="material_quantities")


class FinancialPlan(Base):
    __tablename__ = "financial_plans"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    inputs = Column(JSON, default=dict)
    total_project_cost = Column(Float, default=0.0)
    available_resources = Column(Float, default=0.0)
    funding_gap = Column(Float, default=0.0)
    recommended_emergency_reserve = Column(Float, default=0.0)
    monthly_savings_target = Column(Float, default=0.0)
    estimated_loan_required = Column(Float, default=0.0)
    monthly_emi = Column(Float, default=0.0)
    affordability_score = Column(Float, default=70.0)
    risk_assessment = Column(String(40), default="Moderate")
    plans = Column(JSON, default=list)  # Budget-friendly, Balanced, Premium
    loan_comparison = Column(JSON, default=list)
    shortfall_recommendations = Column(JSON, default=list)
    disclaimer = Column(
        Text,
        default="Planning estimate only. Loan approval, interest rates, and financial returns depend on bank underwriting and market conditions.",
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="financial_plans")


class PropertyListing(Base):
    __tablename__ = "property_listings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    property_type = Column(String(60), index=True, nullable=False)  # Residential Plot, Ready-to-Move Flat, Under-Construction Apartment, Independent House, Villa, Commercial, Industrial Land
    city = Column(String(100), index=True, nullable=False)
    locality = Column(String(120), index=True, nullable=False)
    price_inr = Column(Float, nullable=False)
    price_per_sqft = Column(Float, nullable=False)
    area_sqft = Column(Float, nullable=False)
    bedrooms = Column(Integer, default=0)
    bathrooms = Column(Integer, default=0)
    ready_to_move = Column(Boolean, default=True)
    latitude = Column(Float, default=12.9716)
    longitude = Column(Float, default=77.5946)
    distance_school_km = Column(Float, default=1.5)
    distance_hospital_km = Column(Float, default=2.2)
    distance_workplace_km = Column(Float, default=8.0)
    builder_name = Column(String(150), default="Sample Developer")
    rera_id = Column(String(120), default="PRM/KA/RERA/SAMPLE-DEMO")
    listing_source = Column(String(120), default="BuildWise Demo Sample Dataset (Not Live MLS)")
    listing_date = Column(String(40), default="2026-11-25")
    image_url = Column(String(500), default="")
    amenities = Column(JSON, default=list)
    estimated_additional_cost_inr = Column(Float, default=0.0)
    is_sample_data = Column(Boolean, default=True)


class PropertyComparison(Base):
    __tablename__ = "property_comparisons"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    comparison_mode = Column(String(60), default="listing_vs_listing")  # listing_vs_listing, home_vs_flat_vs_plot
    property_ids = Column(JSON, default=list)
    comparison_matrix = Column(JSON, default=dict)
    recommendation_summary = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="property_comparisons")


class Contractor(Base):
    __tablename__ = "contractors"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    name = Column(String(150), nullable=False)
    specialty = Column(String(120), nullable=False)  # Civil, Electrical, Plumbing, Interior, Structural, Turnkey
    company_name = Column(String(150), default="")
    phone = Column(String(40), default="")
    email = Column(String(150), default="")
    city = Column(String(100), default="Bengaluru")
    rating = Column(Float, default=4.5)
    contract_value_inr = Column(Float, default=0.0)
    notes = Column(Text, default="")


class ConstructionTask(Base):
    __tablename__ = "construction_tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    stage_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    phase_group = Column(String(80), default="Execution")
    assigned_to = Column(String(120), default="Site Engineer")
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    duration_days = Column(Integer, default=14)
    depends_on_stage = Column(Integer, nullable=True)
    budget_allocated_inr = Column(Float, default=0.0)
    actual_spent_inr = Column(Float, default=0.0)
    progress_pct = Column(Integer, default=0)
    status = Column(String(40), default="pending")  # pending, in_progress, delayed, completed
    delay_days = Column(Integer, default=0)
    notes = Column(Text, default="")

    project = relationship("Project", back_populates="construction_tasks")


class ProjectMilestone(Base):
    __tablename__ = "project_milestones"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    target_date = Column(Date, nullable=False)
    completion_pct_required = Column(Integer, default=25)
    is_achieved = Column(Boolean, default=False)
    payment_tranche_inr = Column(Float, default=0.0)

    project = relationship("Project", back_populates="milestones")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("construction_tasks.id", ondelete="SET NULL"), nullable=True)
    category = Column(String(100), nullable=False)
    description = Column(String(255), nullable=False)
    vendor_name = Column(String(150), default="")
    planned_amount_inr = Column(Float, default=0.0)
    actual_amount_inr = Column(Float, nullable=False)
    expense_date = Column(Date, default=date.today)
    payment_status = Column(String(40), default="paid")

    project = relationship("Project", back_populates="expenses")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    category = Column(String(80), default="Drawing")  # Land Deed, Soil Report, Drawing, Approval, Invoice, Contract
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    content_type = Column(String(120), default="application/octet-stream")
    file_size_bytes = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="documents")


class AIConversation(Base):
    __tablename__ = "ai_conversations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    language = Column(String(20), default="en")
    role = Column(String(30), nullable=False)  # user, assistant
    message = Column(Text, nullable=False)
    sources = Column(JSON, default=list)
    provider_mode = Column(String(80), default="Local Construction RAG")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="ai_conversations")


class GeneratedReport(Base):
    __tablename__ = "generated_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    report_format = Column(String(20), nullable=False)  # pdf, xlsx, csv
    file_name = Column(String(255), nullable=False)
    sections_included = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="generated_reports")


class ConstructionDiaryEntry(Base):
    __tablename__ = "construction_diary_entries"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    entry_date = Column(Date, default=date.today)
    weather = Column(String(80), default="Clear")
    workers_on_site = Column(Integer, default=8)
    work_completed = Column(Text, nullable=False)
    materials_received = Column(Text, default="")
    issues_delays = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="diary_entries")


class IndustrialPlan(Base):
    __tablename__ = "industrial_plans"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    facility_type = Column(String(80), default="Manufacturing Factory")
    industry_type = Column(String(120), default="Precision Engineering")
    inputs = Column(JSON, default=dict)
    zones = Column(JSON, default=list)
    space_utilization = Column(JSON, default=dict)
    machinery_layout = Column(JSON, default=list)
    utility_checklist = Column(JSON, default=list)
    estimated_cost_inr = Column(Float, default=0.0)
    preliminary_schedule = Column(JSON, default=list)
    engineering_review_flags = Column(JSON, default=list)
    svg_layout = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="industrial_plans")
