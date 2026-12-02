from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.models import (
    BuildingRequirement,
    ConstructionTask,
    Contractor,
    FamilyMember,
    LandProperty,
    LocationData,
    MaterialPrice,
    Project,
    ProjectMilestone,
    PropertyListing,
    User,
    UserProfile,
)

INDIAN_CITY_RATES = {
    "Bengaluru": {"state": "Karnataka", "district": "Bengaluru Urban", "base_rate": 2150, "labour_mult": 1.12, "material_mult": 1.05, "lat": 12.9716, "lon": 77.5946},
    "Mysuru": {"state": "Karnataka", "district": "Mysuru", "base_rate": 1850, "labour_mult": 0.96, "material_mult": 0.98, "lat": 12.2958, "lon": 76.6394},
    "Mangaluru": {"state": "Karnataka", "district": "Dakshina Kannada", "base_rate": 1950, "labour_mult": 1.02, "material_mult": 1.01, "lat": 12.9141, "lon": 74.8560},
    "Hubballi-Dharwad": {"state": "Karnataka", "district": "Dharwad", "base_rate": 1750, "labour_mult": 0.90, "material_mult": 0.95, "lat": 15.3647, "lon": 75.1240},
    "Belagavi": {"state": "Karnataka", "district": "Belagavi", "base_rate": 1720, "labour_mult": 0.88, "material_mult": 0.94, "lat": 15.8497, "lon": 74.4977},
    "Mumbai": {"state": "Maharashtra", "district": "Mumbai Suburban", "base_rate": 2850, "labour_mult": 1.35, "material_mult": 1.18, "lat": 19.0760, "lon": 72.8777},
    "Pune": {"state": "Maharashtra", "district": "Pune", "base_rate": 2100, "labour_mult": 1.08, "material_mult": 1.04, "lat": 18.5204, "lon": 73.8567},
    "Hyderabad": {"state": "Telangana", "district": "Hyderabad", "base_rate": 2050, "labour_mult": 1.04, "material_mult": 1.02, "lat": 17.3850, "lon": 78.4867},
    "Chennai": {"state": "Tamil Nadu", "district": "Chennai", "base_rate": 2120, "labour_mult": 1.06, "material_mult": 1.04, "lat": 13.0827, "lon": 80.2707},
    "Delhi NCR": {"state": "Delhi", "district": "New Delhi", "base_rate": 2250, "labour_mult": 1.15, "material_mult": 1.08, "lat": 28.6139, "lon": 77.2090},
    "Ahmedabad": {"state": "Gujarat", "district": "Ahmedabad", "base_rate": 1820, "labour_mult": 0.94, "material_mult": 0.96, "lat": 23.0225, "lon": 72.5714},
    "Jaipur": {"state": "Rajasthan", "district": "Jaipur", "base_rate": 1780, "labour_mult": 0.92, "material_mult": 0.95, "lat": 26.9124, "lon": 75.7873},
    "Kochi": {"state": "Kerala", "district": "Ernakulam", "base_rate": 2100, "labour_mult": 1.18, "material_mult": 1.03, "lat": 9.9312, "lon": 76.2673},
    "Kolkata": {"state": "West Bengal", "district": "Kolkata", "base_rate": 1880, "labour_mult": 0.95, "material_mult": 0.98, "lat": 22.5726, "lon": 88.3639},
}

DEFAULT_25_STAGES = [
    (1, "Requirements & Feasibility", "Pre-Construction", 7, None, 0.01),
    (2, "Land Verification & Legal Due Diligence", "Pre-Construction", 10, 1, 0.01),
    (3, "Topographical Site Survey", "Pre-Construction", 5, 2, 0.005),
    (4, "Soil Investigation & Geotechnical Test", "Pre-Construction", 10, 3, 0.01),
    (5, "Architectural Planning & Concept Design", "Design & Approvals", 18, 1, 0.025),
    (6, "Structural Engineering & Drawings", "Design & Approvals", 14, 5, 0.02),
    (7, "Vastu & Cultural Consultation", "Design & Approvals", 4, 5, 0.002),
    (8, "Municipal / Statutory Regulatory Approvals", "Design & Approvals", 25, 6, 0.028),
    (9, "Contractor Selection & BOQ Finalization", "Procurement", 10, 8, 0.01),
    (10, "Site Preparation & Clearing", "Substructure", 6, 9, 0.015),
    (11, "Excavation & Earthwork", "Substructure", 10, 10, 0.03),
    (12, "Foundation & Footings", "Substructure", 18, 11, 0.08),
    (13, "Plinth Beam & Ground Floor Slab Prep", "Substructure", 12, 12, 0.05),
    (14, "RCC Structural Framework (Columns/Beams)", "Superstructure", 30, 13, 0.14),
    (15, "Roofing / Terrace Slab Casting & Curing", "Superstructure", 18, 14, 0.08),
    (16, "Brickwork / AAC Block Masonry", "Masonry & MEP", 22, 15, 0.07),
    (17, "Electrical Conduiting & Plumbing Rough-in", "Masonry & MEP", 16, 16, 0.065),
    (18, "Internal & External Plastering", "Finishes", 18, 17, 0.055),
    (19, "Waterproofing (Terrace & Wet Areas)", "Finishes", 8, 18, 0.02),
    (20, "Flooring, Skirting & Wall Tiling", "Finishes", 20, 19, 0.075),
    (21, "Doors, Windows & Grills Installation", "Finishes", 14, 18, 0.055),
    (22, "Primer & Interior/Exterior Painting", "Finishes", 14, 20, 0.045),
    (23, "Modular Kitchen & Interior Woodwork", "Interiors", 21, 22, 0.07),
    (24, "Final Snagging & Quality Inspection", "Handover", 7, 23, 0.015),
    (25, "Occupancy Checks & Project Handover", "Handover", 5, 24, 0.015),
]


def seed_initial_data(db: Session) -> None:
    # 1. Seed Material Prices (Indicative benchmarks referencing KPWD/CPWD)
    if db.query(MaterialPrice).count() == 0:
        base_materials = [
            ("OPC/PPC Cement (50 kg bag)", "bag", 395.0),
            ("TMT Steel Fe550D", "MT", 64500.0),
            ("Manufactured Sand (M-Sand)", "cft", 58.0),
            ("20mm Crushed Aggregate", "cft", 48.0),
            ("AAC Blocks (600x200x150mm)", "piece", 62.0),
            ("Wire-Cut Clay Bricks", "piece", 9.5),
            ("Vitrified Flooring Tiles (2x2 ft)", "sqft", 68.0),
            ("Exterior Emulsion Paint", "litre", 340.0),
            ("CPVC Plumbing Pipe (1 inch)", "metre", 165.0),
            ("FR-LSH Copper Wiring (1.5 sqmm)", "coil (90m)", 1850.0),
        ]
        for city, meta in INDIAN_CITY_RATES.items():
            mult = meta["material_mult"]
            for name, unit, price in base_materials:
                db.add(
                    MaterialPrice(
                        city=city,
                        material_name=name,
                        unit=unit,
                        unit_price_inr=round(price * mult, 2),
                        quality_tier="Standard",
                        source_type=f"Indicative Schedule Benchmark ({meta['state']} PWD / Market Reference)",
                        reference_date="2026-12-01",
                        is_verified_quote=False,
                    )
                )

    # 2. Seed Sample Property Listings (clearly tagged as Demo Sample Dataset)
    if db.query(PropertyListing).count() == 0:
        sample_listings = [
            {
                "title": "Aarav Greens 30x40 East-Facing Residential Plot",
                "property_type": "Residential Plot",
                "city": "Bengaluru",
                "locality": "Sarjapur Road",
                "price_inr": 6600000,
                "price_per_sqft": 5500,
                "area_sqft": 1200,
                "bedrooms": 0,
                "bathrooms": 0,
                "ready_to_move": True,
                "latitude": 12.9081,
                "longitude": 77.6974,
                "distance_school_km": 1.2,
                "distance_hospital_km": 2.4,
                "distance_workplace_km": 7.5,
                "builder_name": "Sample Horizon Developers",
                "rera_id": "PRM/KA/RERA/1251/446/SAMPLE-01",
                "amenities": ["30ft Concrete Road", "Underground Power", "Borewell Water", "Gated Security"],
                "estimated_additional_cost_inr": 460000,
            },
            {
                "title": "Skyline Crest 3 BHK Ready-to-Move Apartment",
                "property_type": "Ready-to-Move Flat",
                "city": "Bengaluru",
                "locality": "Whitefield",
                "price_inr": 10800000,
                "price_per_sqft": 7200,
                "area_sqft": 1500,
                "bedrooms": 3,
                "bathrooms": 3,
                "ready_to_move": True,
                "latitude": 12.9698,
                "longitude": 77.7499,
                "distance_school_km": 0.8,
                "distance_hospital_km": 1.6,
                "distance_workplace_km": 4.2,
                "builder_name": "Sample Skyline Estates",
                "rera_id": "PRM/KA/RERA/1251/446/SAMPLE-02",
                "amenities": ["Clubhouse", "Solar Water Heating", "EV Charging", "STP & Rainwater Harvesting"],
                "estimated_additional_cost_inr": 750000,
            },
            {
                "title": "Nandi Courtyard 3 BHK Duplex Independent House",
                "property_type": "Independent House",
                "city": "Bengaluru",
                "locality": "Yelahanka",
                "price_inr": 11500000,
                "price_per_sqft": 6388,
                "area_sqft": 1800,
                "bedrooms": 3,
                "bathrooms": 3,
                "ready_to_move": True,
                "latitude": 13.1007,
                "longitude": 77.5963,
                "distance_school_km": 1.4,
                "distance_hospital_km": 2.1,
                "distance_workplace_km": 12.0,
                "builder_name": "Sample CraftHomes Builders",
                "rera_id": "Not Applicable (Individual Resale Sample)",
                "amenities": ["Covered Car Parking", "Private Terrace", "Sump 8000L", "Granite Staircase"],
                "estimated_additional_cost_inr": 690000,
            },
            {
                "title": "Deccan Meadows 2 BHK Under-Construction Flat",
                "property_type": "Under-Construction Apartment",
                "city": "Bengaluru",
                "locality": "Electronic City Phase 2",
                "price_inr": 6400000,
                "price_per_sqft": 5333,
                "area_sqft": 1200,
                "bedrooms": 2,
                "bathrooms": 2,
                "ready_to_move": False,
                "latitude": 12.8452,
                "longitude": 77.6602,
                "distance_school_km": 1.5,
                "distance_hospital_km": 2.0,
                "distance_workplace_km": 3.0,
                "builder_name": "Sample MetroBuild Corp",
                "rera_id": "PRM/KA/RERA/1251/310/SAMPLE-04",
                "amenities": ["Gym", "24/7 Backup", "Children Play Area", "Metro Feeder Access"],
                "estimated_additional_cost_inr": 520000,
            },
            {
                "title": "Chamundi Vista 4 BHK Luxury Villa",
                "property_type": "Villa",
                "city": "Mysuru",
                "locality": "Vijayanagar 4th Stage",
                "price_inr": 13200000,
                "price_per_sqft": 5500,
                "area_sqft": 2400,
                "bedrooms": 4,
                "bathrooms": 4,
                "ready_to_move": True,
                "latitude": 12.3186,
                "longitude": 76.6025,
                "distance_school_km": 1.1,
                "distance_hospital_km": 2.5,
                "distance_workplace_km": 6.0,
                "builder_name": "Sample Heritage Villas",
                "rera_id": "PRM/KA/RERA/1258/320/SAMPLE-05",
                "amenities": ["Private Lawn", "2-Car Garage", "Home Automation", "Solar Rooftop"],
                "estimated_additional_cost_inr": 780000,
            },
            {
                "title": "Peenya Logistics & Industrial Plot (KIADB Zone)",
                "property_type": "Industrial Land",
                "city": "Bengaluru",
                "locality": "Peenya Industrial Area",
                "price_inr": 24000000,
                "price_per_sqft": 4800,
                "area_sqft": 5000,
                "bedrooms": 0,
                "bathrooms": 2,
                "ready_to_move": True,
                "latitude": 13.0285,
                "longitude": 77.5197,
                "distance_school_km": 2.8,
                "distance_hospital_km": 2.0,
                "distance_workplace_km": 0.5,
                "builder_name": "Sample Industrial Estates",
                "rera_id": "KIADB Industrial Allotment Sample",
                "amenities": ["60ft Heavy Truck Road", "3-Phase HT Line Nearby", "Effluent Connection"],
                "estimated_additional_cost_inr": 1450000,
            },
            {
                "title": "Hinjewadi Corner Commercial Retail & Office Floor",
                "property_type": "Commercial",
                "city": "Pune",
                "locality": "Hinjewadi Phase 1",
                "price_inr": 16500000,
                "price_per_sqft": 8250,
                "area_sqft": 2000,
                "bedrooms": 0,
                "bathrooms": 2,
                "ready_to_move": True,
                "latitude": 18.5913,
                "longitude": 73.7389,
                "distance_school_km": 1.9,
                "distance_hospital_km": 2.3,
                "distance_workplace_km": 1.0,
                "builder_name": "Sample Sahyadri Commercial",
                "rera_id": "P521000SAMPLE07",
                "amenities": ["100% DG Backup", "Basement Parking", "Fire NOC Compliant", "High-Speed Lifts"],
                "estimated_additional_cost_inr": 1100000,
            },
        ]
        for item in sample_listings:
            db.add(
                PropertyListing(
                    **item,
                    listing_source="BuildWise Demo Sample Dataset (Illustrative Only - Not Live MLS)",
                    listing_date="2026-11-28",
                    is_sample_data=True,
                )
            )

    # 3. Seed Sample Contractors
    if db.query(Contractor).count() == 0:
        contractors = [
            Contractor(name="Raghavendra Civil Works", specialty="Turnkey Civil Construction", company_name="Raghavendra Infra Pvt Ltd", phone="+91-98450-11223", email="contact@raghavendrainfra.example", city="Bengaluru", rating=4.7, contract_value_inr=2400000),
            Contractor(name="Kavya MEP Solutions", specialty="Electrical & Plumbing", company_name="Kavya MEP Engineers", phone="+91-98801-44556", email="mep@kavyasolutions.example", city="Bengaluru", rating=4.6, contract_value_inr=420000),
            Contractor(name="Shilpa Interiors & Modular", specialty="Interior Design & Woodwork", company_name="Shilpa Studio", phone="+91-99002-77889", email="studio@shilpainteriors.example", city="Mysuru", rating=4.8, contract_value_inr=580000),
            Contractor(name="Prakash Structural Consultants", specialty="Structural Engineering", company_name="Prakash Associates", phone="+91-97410-33221", email="eng@prakashstruct.example", city="Bengaluru", rating=4.9, contract_value_inr=95000),
        ]
        db.add_all(contractors)

    # 4. Seed Demo User + Complete Demo Project so every module works immediately
    demo_user = db.query(User).filter(User.email == "demo@buildwise.ai").first()
    if not demo_user:
        demo_user = User(
            email="demo@buildwise.ai",
            full_name="Aarav Sharma",
            password_hash=hash_password("BuildWise@2026"),
            role="user",
            is_active=True,
        )
        db.add(demo_user)
        db.flush()

        db.add(
            UserProfile(
                user_id=demo_user.id,
                phone="+91-98450-00100",
                preferred_language="en",
                preferred_unit="sqft",
                city="Bengaluru",
                state="Karnataka",
                country="India",
            )
        )

        start = date.today() + timedelta(days=14)
        project = Project(
            user_id=demo_user.id,
            project_name="Sharma Residence 30x40 Duplex",
            owner_full_name="Aarav Sharma",
            project_type="Home",
            status="planning",
            country="India",
            state="Karnataka",
            district="Bengaluru Urban",
            city="Bengaluru",
            address="Sector 2, HSR Layout, Bengaluru, Karnataka",
            occupant_count=4,
            floors=2,
            available_budget=4200000.0,
            current_savings=1500000.0,
            monthly_income=145000.0,
            monthly_savings_capacity=55000.0,
            existing_loans=12000.0,
            expected_start_date=start,
            expected_completion_date=start + timedelta(days=340),
            architectural_style="Modern",
            special_requirements="Home office nook, rainwater harvesting sump, solar water heater provision, senior-friendly ground floor bedroom",
        )
        db.add(project)
        db.flush()

        db.add_all([
            FamilyMember(project_id=project.id, name="Aarav Sharma", relationship_role="Self", age=36, room_preference="Master Bedroom"),
            FamilyMember(project_id=project.id, name="Meera Sharma", relationship_role="Spouse", age=34, room_preference="Master Bedroom + Study"),
            FamilyMember(project_id=project.id, name="Rohan Sharma", relationship_role="Child", age=8, room_preference="Kids Bedroom"),
            FamilyMember(project_id=project.id, name="Suresh Sharma", relationship_role="Parent", age=66, accessibility_needs="Ground floor bedroom & anti-skid bath", room_preference="Ground Guest/Senior Bedroom"),
        ])

        db.add(
            LandProperty(
                project_id=project.id,
                ownership_status="Owned",
                dimension_unit="sqft",
                width_ft=30.0,
                length_ft=40.0,
                total_area_sqft=1200.0,
                total_area_sqyd=133.33,
                total_area_sqm=111.48,
                road_access="30 ft Municipal Road",
                plot_orientation="East",
                corner_plot=False,
                soil_type="Red Loamy (Soil Test Recommended)",
                estimated_land_cost=0.0,
            )
        )

        db.add(
            LocationData(
                project_id=project.id,
                latitude=12.9121,
                longitude=77.6446,
                formatted_address="HSR Layout, Bengaluru, Karnataka 560102",
                data_source="Indicative Reference (Configure Google Maps API key for live Places/Geocoding)",
                accessibility_score=84.0,
                road_connectivity="30 ft residential street connecting to 80 ft Outer Ring Road corridor (~1.1 km).",
                nearby_facilities={
                    "schools": ["National Public School HSR (1.1 km)", "Freedom International School (1.8 km)"],
                    "hospitals": ["Narayana Multispeciality Clinic (1.4 km)", "Manipal Hospital Sarjapur (3.2 km)"],
                    "transit": ["Silk Board Metro Interchange (2.6 km)", "BMTC HSR Depot (0.9 km)"],
                    "markets": ["HSR BDA Complex (1.0 km)", "Agara Lake Park (1.3 km)"],
                },
                nearby_suppliers=[
                    {"name": "Indicative Building Materials Yard - Agara", "distance_km": 1.6, "category": "Cement, Steel & Sand"},
                    {"name": "Bommasandra RMC & Block Hub", "distance_km": 7.4, "category": "Ready-Mix Concrete & AAC Blocks"},
                ],
                infrastructure_notes="Municipal water line & BESCOM LT supply available in street frontage; verify sewerage connection.",
                development_indicators={"urban_tier": "Established Residential", "growth_outlook": "High IT-corridor demand"},
                flood_environmental_risk="Verify local storm-water drain gradient near Agara catchment before excavation.",
                zoning_notes="Residential Main Zone (Verify BBMP/BDA setback & FAR bylaws for 30x40 plot).",
            )
        )

        db.add(
            BuildingRequirement(
                project_id=project.id,
                bedrooms=3,
                bathrooms=3,
                kitchens=1,
                kitchen_type="Semi-Open Modular",
                living_layout="Open Living + Dining",
                dining_layout="6-Seater Adjacent to Kitchen",
                balconies=2,
                parking_slots=1,
                has_garden=True,
                has_pooja_room=True,
                has_utility=True,
                staircase_type="Internal Dog-Legged",
                lighting_ventilation="East morning light + central staircase skylight",
                preferred_orientation="East",
                interior_style="Warm Contemporary",
                built_up_area_sqft=1780.0,
            )
        )

        # Create 25-stage construction schedule
        cursor = start
        total_budget = 4200000.0
        for idx, title, group, days, dep, share in DEFAULT_25_STAGES:
            end_d = cursor + timedelta(days=days)
            db.add(
                ConstructionTask(
                    project_id=project.id,
                    stage_number=idx,
                    title=title,
                    phase_group=group,
                    assigned_to="Turnkey Contractor" if idx >= 10 else "Architect / Consultant",
                    start_date=cursor,
                    end_date=end_d,
                    duration_days=days,
                    depends_on_stage=dep,
                    budget_allocated_inr=round(total_budget * share, 0),
                    actual_spent_inr=round(total_budget * share, 0) if idx <= 2 else 0.0,
                    progress_pct=100 if idx <= 2 else (40 if idx == 3 else 0),
                    status="completed" if idx <= 2 else ("in_progress" if idx == 3 else "pending"),
                )
            )
            cursor = end_d

        db.add_all([
            ProjectMilestone(project_id=project.id, title="Approvals & Bhoomi Pooja Complete", target_date=start + timedelta(days=80), completion_pct_required=20, payment_tranche_inr=420000),
            ProjectMilestone(project_id=project.id, title="Foundation & Plinth Complete", target_date=start + timedelta(days=130), completion_pct_required=35, payment_tranche_inr=840000),
            ProjectMilestone(project_id=project.id, title="Roof Slab & Masonry Complete", target_date=start + timedelta(days=200), completion_pct_required=60, payment_tranche_inr=1260000),
            ProjectMilestone(project_id=project.id, title="MEP, Flooring & Handover", target_date=start + timedelta(days=340), completion_pct_required=100, payment_tranche_inr=1680000),
        ])

    db.commit()
