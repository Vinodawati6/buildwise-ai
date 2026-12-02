from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


# --- Auth & User ---
class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=6, max_length=72)
    role: str = Field(default="user")
    city: str = Field(default="Bengaluru")
    preferred_language: str = Field(default="en")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: Optional[str] = None
    preferred_unit: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    notifications_enabled: Optional[bool] = None


# --- Project & Onboarding ---
class FamilyMemberIn(BaseModel):
    name: str
    relationship_role: str = "Member"
    age: Optional[int] = None
    accessibility_needs: str = ""
    room_preference: str = ""


class LandPropertyIn(BaseModel):
    ownership_status: str = "Owned"
    dimension_unit: str = "sqft"
    width_ft: float = Field(default=30.0, gt=0)
    length_ft: float = Field(default=40.0, gt=0)
    road_access: str = "30 ft Municipal Road"
    plot_orientation: str = "East"
    corner_plot: bool = False
    soil_type: str = "Red Loamy (Soil Test Recommended)"
    estimated_land_cost: float = 0.0


class BuildingRequirementIn(BaseModel):
    bedrooms: int = Field(default=3, ge=0, le=50)
    bathrooms: int = Field(default=2, ge=1, le=50)
    kitchens: int = Field(default=1, ge=0, le=20)
    kitchen_type: str = "Semi-Open Modular"
    living_layout: str = "Open Living + Dining"
    dining_layout: str = "6-Seater Adjacent to Kitchen"
    balconies: int = Field(default=1, ge=0, le=20)
    parking_slots: int = Field(default=1, ge=0, le=50)
    has_garden: bool = True
    has_pooja_room: bool = True
    has_utility: bool = True
    staircase_type: str = "Internal Dog-Legged"
    lighting_ventilation: str = "Cross-ventilation with central lightwell"
    preferred_orientation: str = "East"
    interior_style: str = "Warm Contemporary"
    built_up_area_sqft: Optional[float] = None


class ProjectCreate(BaseModel):
    project_name: str = Field(min_length=2, max_length=255)
    owner_full_name: str = Field(min_length=2, max_length=255)
    project_type: str = "Home"
    status: str = "planning"
    country: str = "India"
    state: str = "Karnataka"
    district: str = "Bengaluru Urban"
    city: str = "Bengaluru"
    address: str = ""
    latitude: float = 12.9716
    longitude: float = 77.5946
    occupant_count: int = Field(default=4, ge=1)
    floors: int = Field(default=2, ge=1, le=30)
    available_budget: float = Field(default=3500000.0, ge=0)
    current_savings: float = Field(default=1200000.0, ge=0)
    monthly_income: float = Field(default=120000.0, ge=0)
    monthly_savings_capacity: float = Field(default=45000.0, ge=0)
    existing_loans: float = Field(default=0.0, ge=0)
    expected_start_date: Optional[date] = None
    expected_completion_date: Optional[date] = None
    architectural_style: str = "Modern"
    special_requirements: str = ""
    is_industrial: bool = False
    family_members: List[FamilyMemberIn] = []
    land_property: LandPropertyIn = LandPropertyIn()
    building_requirement: BuildingRequirementIn = BuildingRequirementIn()


class ProjectUpdate(BaseModel):
    project_name: Optional[str] = None
    status: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    address: Optional[str] = None
    floors: Optional[int] = None
    available_budget: Optional[float] = None
    current_savings: Optional[float] = None
    monthly_income: Optional[float] = None
    monthly_savings_capacity: Optional[float] = None
    existing_loans: Optional[float] = None
    architectural_style: Optional[str] = None
    special_requirements: Optional[str] = None


# --- Design Studio ---
class DesignGenerateRequest(BaseModel):
    project_id: int
    plot_width_ft: float = Field(default=30.0, gt=10)
    plot_length_ft: float = Field(default=40.0, gt=10)
    floors: int = Field(default=2, ge=1, le=10)
    bedrooms: int = Field(default=3, ge=1, le=15)
    bathrooms: int = Field(default=2, ge=1, le=15)
    kitchen_type: str = "Semi-Open Modular"
    living_layout: str = "Open Living + Dining"
    dining_layout: str = "Integrated 6-Seater"
    balconies: int = 1
    has_garden: bool = True
    parking_slots: int = 1
    staircase_type: str = "Internal Dog-Legged"
    architectural_style: str = "Modern"
    interior_style: str = "Warm Contemporary"
    lighting_ventilation: str = "Cross-ventilation + East skylight"
    preferred_orientation: str = "East"
    budget_inr: float = 3500000.0
    generate_alternatives: bool = True
    use_ai_image: bool = False


# --- Vastu & Panchanga ---
class VastuAnalyzeRequest(BaseModel):
    project_id: int
    plot_direction: str = "East"
    main_entrance: str = "East"
    north_direction: str = "Top (0 deg)"
    kitchen_location: str = "Southeast"
    master_bedroom_location: str = "Southwest"
    other_bedrooms_location: str = "Northwest"
    pooja_room_location: str = "Northeast"
    bathroom_location: str = "Northwest"
    staircase_location: str = "South"
    water_tank_borewell: str = "Northeast"
    septic_tank_location: str = "Northwest"
    living_room_location: str = "Northeast"
    language: str = "en"  # en, kn, hi


class PanchangaRequest(BaseModel):
    project_id: Optional[int] = None
    target_date: date = Field(default_factory=date.today)
    location_name: str = "Bengaluru, India"
    latitude: float = 12.9716
    longitude: float = 77.5946
    regional_calendar: str = "Amanta"  # Amanta, Purnimanta
    language: str = "en"  # en, kn, hi


# --- Location Intelligence ---
class LocationAnalyzeRequest(BaseModel):
    project_id: int
    latitude: float
    longitude: float
    address: str = ""
    city: str = "Bengaluru"
    compare_latitude: Optional[float] = None
    compare_longitude: Optional[float] = None
    compare_label: Optional[str] = None


# --- Cost Estimation ---
class CostEstimateRequest(BaseModel):
    project_id: int
    city: str = "Bengaluru"
    district: str = "Bengaluru Urban"
    locality: str = "Standard Residential Zone"
    plot_size_sqft: float = Field(default=1200.0, gt=100)
    built_up_area_sqft: float = Field(default=1800.0, gt=100)
    floors: int = Field(default=2, ge=1, le=25)
    construction_quality: str = "Standard"  # Economy, Standard, Premium
    material_quality: str = "Standard"
    architectural_complexity: str = "Moderate"  # Simple, Moderate, Complex
    labour_requirement: str = "Standard Crew"
    finishing_standard: str = "Standard"
    include_land_cost: bool = False
    land_cost_inr: float = 0.0


class CustomMaterialPriceIn(BaseModel):
    city: str
    material_name: str
    unit: str
    unit_price_inr: float = Field(gt=0)
    quality_tier: str = "Standard"
    source_type: str = "User Verified Supplier Quotation"


# --- Financial Planner ---
class FinancialPlanRequest(BaseModel):
    project_id: int
    total_savings: float = Field(ge=0)
    current_available_cash: float = Field(ge=0)
    monthly_income: float = Field(ge=0)
    monthly_expenses: float = Field(ge=0)
    existing_loans_emi: float = Field(default=0.0, ge=0)
    expected_land_cost: float = Field(default=0.0, ge=0)
    construction_budget: float = Field(gt=0)
    expected_future_monthly_savings: float = Field(default=25000.0, ge=0)
    months_until_completion: int = Field(default=12, ge=1, le=120)
    loan_amount: Optional[float] = None
    loan_interest_rate: float = Field(default=8.75, gt=1, le=25)
    loan_tenure_years: int = Field(default=20, ge=1, le=35)


# --- Property & Home vs Flat vs Plot Comparison ---
class PropertyCompareRequest(BaseModel):
    project_id: int
    property_ids: List[int]


class HomeVsFlatCompareRequest(BaseModel):
    project_id: int
    city: str = "Bengaluru"
    built_up_area_sqft: float = 1500.0
    plot_area_sqft: float = 1200.0
    plot_cost_per_sqft: float = 5000.0
    construction_cost_per_sqft: float = 2150.0
    ready_flat_price_inr: float = 9500000.0
    existing_house_price_inr: float = 10500000.0
    loan_interest_rate: float = 8.75
    loan_tenure_years: int = 20
    down_payment_inr: float = 2000000.0


# --- Industrial Planner ---
class IndustrialPlanRequest(BaseModel):
    project_id: int
    facility_type: str = "Manufacturing Factory"
    industry_type: str = "Precision Engineering"
    land_width_ft: float = Field(default=100.0, gt=20)
    land_length_ft: float = Field(default=150.0, gt=20)
    production_capacity: str = "2 Shifts / Medium Batch"
    employee_count: int = Field(default=45, ge=1)
    machinery_area_sqft: float = Field(default=4500.0, ge=0)
    storage_area_sqft: float = Field(default=2500.0, ge=0)
    loading_bays: int = Field(default=2, ge=0, le=20)
    power_requirement_kva: float = Field(default=150.0, ge=5)
    water_requirement_kld: float = Field(default=12.0, ge=0.5)
    ventilation_ach: int = Field(default=8, ge=2, le=40)
    fire_safety_level: str = "Hydrant + Automatic Sprinkler + Smoke Exhaust"
    office_area_sqft: float = Field(default=1200.0, ge=0)
    truck_parking_bays: int = Field(default=4, ge=0)


# --- Project Manager ---
class TaskUpdate(BaseModel):
    progress_pct: Optional[int] = Field(default=None, ge=0, le=100)
    status: Optional[str] = None
    delay_days: Optional[int] = Field(default=None, ge=0)
    actual_spent_inr: Optional[float] = Field(default=None, ge=0)
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class ExpenseCreate(BaseModel):
    project_id: int
    task_id: Optional[int] = None
    category: str
    description: str
    vendor_name: str = ""
    planned_amount_inr: float = 0.0
    actual_amount_inr: float = Field(gt=0)
    expense_date: date = Field(default_factory=date.today)
    payment_status: str = "paid"


class DiaryEntryCreate(BaseModel):
    project_id: int
    entry_date: date = Field(default_factory=date.today)
    weather: str = "Clear"
    workers_on_site: int = Field(default=8, ge=0)
    work_completed: str
    materials_received: str = ""
    issues_delays: str = ""


class ContractorCreate(BaseModel):
    project_id: Optional[int] = None
    name: str
    specialty: str
    company_name: str = ""
    phone: str = ""
    email: str = ""
    city: str = "Bengaluru"
    contract_value_inr: float = 0.0
    notes: str = ""


# --- AI Assistant ---
class AssistantChatRequest(BaseModel):
    project_id: Optional[int] = None
    message: str = Field(min_length=1, max_length=4000)
    language: str = "en"  # en, kn, hi
