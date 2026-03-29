import json
from pathlib import Path

OUTPUT_PATH = Path("backend/data/catalog.json")

CATEGORY_CONFIG = {
    "sports_tshirts": {
        "brands": [
            "AeroFit", "PulseWear", "StrideCore", "PeakMotion",
            "FlexZone", "CoreAthletica", "SprintLab", "MoveLite",
            "TrainEdge", "ActiveForm", "RapidFit", "GymFlow"
        ],
        "titles": [
            "AeroDry Training Tee",
            "MotionFlex Performance Tee",
            "SprintCool Active Tee",
            "CoreMove Sports Tee",
            "BreathFit Training Tee",
            "Velocity Mesh Tee",
            "PowerLift Workout Tee",
            "EndureRun Performance Tee",
            "StrideDry Sports Tee",
            "GymCore Active Tee",
            "FlexMotion Training Tee",
            "PeakAir Performance Tee"
        ],
        "colors": [
            "black", "blue", "gray", "white", "navy", "red",
            "green", "charcoal", "orange", "maroon", "teal", "olive"
        ],
        "prices": [24.99, 26.99, 22.99, 27.99, 29.99, 25.99, 23.99, 28.99, 24.49, 26.49, 27.49, 29.49],
        "ratings": [4.3, 4.4, 4.2, 4.5, 4.1, 4.4, 4.3, 4.6, 4.2, 4.5, 4.4, 4.6],
        "review_counts": [124, 138, 97, 182, 88, 143, 119, 201, 105, 156, 149, 210],
        "attributes": [
            ["breathable", "lightweight", "moisture_wicking"],
            ["breathable", "quick_dry", "stretch_fabric"],
            ["lightweight", "soft_fabric", "performance_fit"],
            ["moisture_wicking", "athletic_fit", "durable"],
            ["breathable", "odor_resistant", "lightweight"],
            ["quick_dry", "mesh_panels", "stretch_fabric"],
            ["soft_fabric", "gym_ready", "athletic_fit"],
            ["performance_fit", "sweat_control", "lightweight"],
            ["breathable", "durable", "training_ready"],
            ["quick_dry", "soft_fabric", "stretch_fabric"],
            ["athletic_fit", "moisture_wicking", "durable"],
            ["breathable", "lightweight", "performance_fit"]
        ],
        "use_case_tags": [
            ["gym", "training", "sports"],
            ["running", "training", "sports"],
            ["gym", "workout", "daily_training"],
            ["sports", "training", "fitness"],
            ["gym", "cardio", "workout"],
            ["running", "sports", "fitness"],
            ["strength_training", "gym", "workout"],
            ["running", "outdoor_training", "fitness"],
            ["training", "sports", "gym"],
            ["fitness", "daily_training", "sports"],
            ["gym", "cardio", "training"],
            ["sports", "workout", "training"]
        ],
        "description_template": "A performance sports t-shirt designed for active training, breathable comfort, and lightweight movement during workouts."
    },
    "casual_tshirts": {
        "brands": [
            "UrbanTrail", "DailyThread", "NorthLane", "PlainForm",
            "EasyWear", "StreetRoot", "ComfortNest", "MetroCotton",
            "SoftLine", "EverydayCo", "Relaxd", "Weekender"
        ],
        "titles": [
            "Everyday Comfort Tee",
            "CityEase Casual Tee",
            "Weekend Cotton Tee",
            "SoftBlend Daily Tee",
            "RelaxFit Crew Tee",
            "Urban Basic Tee",
            "StreetEase Cotton Tee",
            "CloudSoft Casual Tee",
            "DailyWear Essential Tee",
            "EasyMotion Basic Tee",
            "Classic Comfort Tee",
            "Weekend Relax Tee"
        ],
        "colors": [
            "white", "black", "gray", "navy", "beige", "olive",
            "brown", "blue", "charcoal", "cream", "green", "maroon"
        ],
        "prices": [19.99, 18.99, 20.99, 21.49, 17.99, 22.99, 19.49, 23.49, 18.49, 20.49, 21.99, 22.49],
        "ratings": [4.2, 4.1, 4.3, 4.4, 4.0, 4.5, 4.2, 4.6, 4.1, 4.3, 4.4, 4.5],
        "review_counts": [89, 76, 112, 134, 65, 148, 91, 177, 82, 109, 121, 139],
        "attributes": [
            ["soft_fabric", "relaxed_fit", "everyday_comfort"],
            ["cotton_blend", "lightweight", "casual_style"],
            ["soft_fabric", "daily_wear", "classic_fit"],
            ["breathable", "casual_style", "comfortable"],
            ["relaxed_fit", "soft_fabric", "minimal_design"],
            ["everyday_comfort", "durable", "lightweight"],
            ["cotton_blend", "soft_fabric", "street_style"],
            ["comfortable", "daily_wear", "relaxed_fit"],
            ["classic_fit", "soft_fabric", "easy_care"],
            ["lightweight", "casual_style", "comfortable"],
            ["minimal_design", "soft_fabric", "daily_wear"],
            ["relaxed_fit", "weekend_style", "soft_fabric"]
        ],
        "use_case_tags": [
            ["casual", "daily_wear", "weekend"],
            ["casual", "city_wear", "daily_use"],
            ["weekend", "casual", "relaxed"],
            ["daily_wear", "casual", "office_casual"],
            ["lounging", "casual", "weekend"],
            ["casual", "streetwear", "daily_use"],
            ["streetwear", "casual", "weekend"],
            ["casual", "daily_wear", "travel"],
            ["daily_use", "casual", "comfort"],
            ["casual", "relaxed", "weekend"],
            ["minimal", "casual", "daily_wear"],
            ["weekend", "casual", "lounging"]
        ],
        "description_template": "A casual everyday t-shirt made for comfort, soft feel, and relaxed wear across daily routines and weekends."
    },
    "running_shoes": {
        "brands": [
            "StrideX", "RunNova", "PeakPace", "VelocityLab",
            "RoadForm", "AeroStep", "MotionRush", "PaceCraft",
            "SprintEdge", "TrackFlow", "CoreRun", "MoveTrail"
        ],
        "titles": [
            "RoadFlex 5",
            "PaceRunner Pro",
            "AirStride Daily",
            "Velocity Glide",
            "Endure Road 3",
            "AeroSprint Fit",
            "Motion Cushion Run",
            "PaceFlow Trainer",
            "TrackEdge Lite",
            "RoadLift Active",
            "CoreStride Run",
            "TrailMove Hybrid"
        ],
        "colors": [
            "blue", "black", "white", "gray", "red", "green",
            "orange", "navy", "silver", "yellow", "teal", "charcoal"
        ],
        "prices": [89.99, 94.99, 99.99, 84.99, 109.99, 92.49, 96.99, 88.49, 102.99, 90.99, 97.49, 104.99],
        "ratings": [4.5, 4.4, 4.6, 4.3, 4.7, 4.4, 4.5, 4.2, 4.6, 4.3, 4.5, 4.6],
        "review_counts": [203, 187, 244, 166, 291, 178, 214, 152, 238, 171, 209, 263],
        "attributes": [
            ["cushioned", "breathable", "grip_sole", "lightweight"],
            ["lightweight", "shock_absorption", "road_ready"],
            ["breathable", "cushioned", "durable_outsole"],
            ["flexible", "lightweight", "training_ready"],
            ["high_cushion", "grip_sole", "breathable"],
            ["responsive_midsole", "lightweight", "breathable"],
            ["shock_absorption", "durable_outsole", "comfortable_fit"],
            ["grip_sole", "flexible", "daily_trainer"],
            ["breathable", "race_inspired", "lightweight"],
            ["cushioned", "stable_support", "durable_outsole"],
            ["responsive_midsole", "breathable", "road_ready"],
            ["hybrid_traction", "cushioned", "durable_outsole"]
        ],
        "use_case_tags": [
            ["running", "road_running", "gym"],
            ["running", "training", "daily_use"],
            ["road_running", "fitness", "cardio"],
            ["gym", "running", "workout"],
            ["long_runs", "running", "fitness"],
            ["running", "speed_training", "cardio"],
            ["training", "gym", "running"],
            ["daily_training", "running", "fitness"],
            ["running", "tempo_runs", "workout"],
            ["gym", "cardio", "daily_use"],
            ["road_running", "fitness", "training"],
            ["running", "outdoor_training", "hybrid_use"]
        ],
        "description_template": "A running shoe built for cushioning, breathable support, and reliable traction across daily runs, workouts, and active routines."
    },
    "backpacks": {
        "brands": [
            "PeakForm", "UrbanCarry", "TrailGrid", "PackNest",
            "MoveHaul", "NorthPack", "MetroLoad", "CoreTravel",
            "DailyGear", "LoadCraft", "TransitEdge", "CarryWorks"
        ],
        "titles": [
            "Commute Pack",
            "Urban Laptop Pack",
            "Trail Utility Bag",
            "Daily Carry Backpack",
            "Flex Storage Pack",
            "Campus Move Bag",
            "Metro Travel Pack",
            "Compact Utility Pack",
            "Transit Laptop Backpack",
            "Everyday Gear Pack",
            "Office Commute Pack",
            "AllDay Carry Pack"
        ],
        "colors": [
            "gray", "black", "navy", "olive", "brown", "blue",
            "charcoal", "green", "beige", "red", "silver", "white"
        ],
        "prices": [54.99, 59.99, 49.99, 64.99, 57.49, 52.99, 68.99, 46.99, 61.99, 55.49, 63.49, 58.99],
        "ratings": [4.4, 4.5, 4.2, 4.6, 4.3, 4.3, 4.7, 4.1, 4.5, 4.4, 4.6, 4.5],
        "review_counts": [156, 171, 118, 204, 137, 126, 229, 97, 183, 149, 211, 175],
        "attributes": [
            ["laptop_compartment", "ergonomic_straps", "durable"],
            ["water_resistant", "laptop_compartment", "organized_storage"],
            ["durable", "multiple_pockets", "comfortable_straps"],
            ["lightweight", "organized_storage", "daily_use"],
            ["ergonomic_straps", "durable", "compact_design"],
            ["laptop_compartment", "campus_ready", "lightweight"],
            ["travel_ready", "water_resistant", "durable"],
            ["compact_design", "multiple_pockets", "easy_carry"],
            ["office_ready", "laptop_compartment", "organized_storage"],
            ["daily_use", "durable", "comfortable_straps"],
            ["professional_style", "ergonomic_straps", "water_resistant"],
            ["all_day_comfort", "organized_storage", "durable"]
        ],
        "use_case_tags": [
            ["commute", "college", "office"],
            ["office", "commute", "travel"],
            ["travel", "daily_use", "outdoor"],
            ["college", "daily_use", "commute"],
            ["office", "commute", "daily_use"],
            ["college", "campus", "daily_use"],
            ["travel", "office", "commute"],
            ["daily_use", "city_travel", "commute"],
            ["office", "laptop_carry", "daily_use"],
            ["daily_use", "commute", "travel"],
            ["office", "professional", "commute"],
            ["college", "office", "daily_use"]
        ],
        "description_template": "A practical backpack designed for commuting, daily storage, and comfortable carry with durable construction and organized compartments."
    },
    "headphones": {
        "brands": [
            "PulseSound", "QuietBeat", "AudioCore", "SoundNest",
            "WaveForm", "TunePeak", "BassLine", "EchoSpace",
            "ClearTone", "BeatSphere", "SonicFlow", "NoiseCraft"
        ],
        "titles": [
            "QuietCore",
            "AirBeat Wireless",
            "BassDrive Pro",
            "ClearTune ANC",
            "StudioFlow",
            "TravelSound Max",
            "PulseAudio Lite",
            "ComfortBeat 2",
            "NoiseBlock Fit",
            "SoundWave Focus",
            "EchoQuiet Plus",
            "TuneSphere ANC"
        ],
        "colors": [
            "black", "white", "blue", "gray", "silver", "navy",
            "red", "green", "charcoal", "beige", "purple", "brown"
        ],
        "prices": [129.99, 119.99, 139.99, 149.99, 109.99, 159.99, 99.99, 124.99, 134.99, 144.99, 154.99, 164.99],
        "ratings": [4.6, 4.4, 4.5, 4.7, 4.3, 4.8, 4.2, 4.5, 4.6, 4.7, 4.8, 4.9],
        "review_counts": [312, 248, 286, 331, 201, 359, 174, 267, 295, 322, 348, 387],
        "attributes": [
            ["noise_cancelling", "wireless", "long_battery", "comfortable_fit"],
            ["wireless", "lightweight", "clear_audio"],
            ["deep_bass", "wireless", "long_battery"],
            ["noise_cancelling", "premium_sound", "comfortable_fit"],
            ["studio_sound", "wired_wireless", "comfortable_fit"],
            ["travel_ready", "noise_cancelling", "long_battery"],
            ["lightweight", "wireless", "daily_use"],
            ["comfortable_fit", "clear_audio", "wireless"],
            ["noise_cancelling", "work_ready", "comfortable_fit"],
            ["premium_sound", "wireless", "long_battery"],
            ["clear_audio", "noise_cancelling", "travel_ready"],
            ["premium_sound", "long_battery", "comfortable_fit"]
        ],
        "use_case_tags": [
            ["work", "travel", "music"],
            ["music", "daily_use", "commute"],
            ["music", "workout", "travel"],
            ["work", "focus", "travel"],
            ["music", "editing", "work"],
            ["travel", "work", "music"],
            ["commute", "daily_use", "music"],
            ["work", "calls", "music"],
            ["office", "focus", "travel"],
            ["music", "work", "daily_use"],
            ["travel", "focus", "music"],
            ["work", "music", "premium_use"]
        ],
        "description_template": "A headphone model built for wireless listening, comfortable wear, and strong audio performance across work, music, and travel."
    },
    "smart_watches": {
        "brands": [
            "MotionLab", "FitCore", "PulseTrack", "ActiveGrid",
            "WristSync", "MoveSense", "TrackSphere", "CorePulse",
            "SmartStride", "LifeBeat", "TempoWatch", "VitalSync"
        ],
        "titles": [
            "FitTrack S",
            "PulseMonitor X",
            "ActiveSync Pro",
            "MotionBand 4",
            "RunTrack Lite",
            "WellnessWatch 2",
            "CoreVitals X",
            "DailyPulse Fit",
            "GPS Active Watch",
            "HealthTrack Air",
            "TempoFit Smart",
            "VitalBand Pro"
        ],
        "colors": [
            "black", "blue", "gray", "silver", "white", "navy",
            "green", "red", "charcoal", "beige", "purple", "gold"
        ],
        "prices": [149.99, 159.99, 169.99, 139.99, 179.99, 154.99, 189.99, 144.99, 174.99, 164.99, 184.99, 194.99],
        "ratings": [4.3, 4.4, 4.5, 4.2, 4.6, 4.3, 4.7, 4.2, 4.5, 4.4, 4.6, 4.7],
        "review_counts": [141, 155, 173, 119, 196, 148, 214, 128, 181, 162, 205, 223],
        "attributes": [
            ["heart_rate_tracking", "sleep_tracking", "gps", "water_resistant"],
            ["gps", "fitness_tracking", "long_battery"],
            ["heart_rate_tracking", "step_tracking", "sleep_tracking"],
            ["water_resistant", "daily_notifications", "lightweight"],
            ["gps", "run_tracking", "comfortable_band"],
            ["wellness_tracking", "sleep_tracking", "daily_use"],
            ["advanced_metrics", "gps", "heart_rate_tracking"],
            ["fitness_tracking", "lightweight", "daily_notifications"],
            ["run_tracking", "gps", "water_resistant"],
            ["health_tracking", "sleep_tracking", "comfortable_band"],
            ["fitness_tracking", "heart_rate_tracking", "long_battery"],
            ["advanced_metrics", "wellness_tracking", "premium_build"]
        ],
        "use_case_tags": [
            ["fitness", "running", "daily_use"],
            ["fitness", "gym", "tracking"],
            ["health", "daily_use", "fitness"],
            ["daily_use", "notifications", "fitness"],
            ["running", "gps_tracking", "fitness"],
            ["health", "sleep", "daily_use"],
            ["advanced_fitness", "running", "health"],
            ["gym", "daily_use", "fitness"],
            ["running", "outdoor_training", "fitness"],
            ["health", "wellness", "daily_use"],
            ["fitness", "tracking", "training"],
            ["premium_use", "health", "fitness"]
        ],
        "description_template": "A smart watch designed for fitness tracking, health monitoring, and daily wearable convenience with reliable sensors and battery life."
    },
    "water_bottles": {
        "brands": [
            "CoreHydrate", "HydroPeak", "FlowSteel", "PureCarry",
            "AquaTrail", "ThermaSip", "DailyHydro", "CoolCore",
            "SteelStream", "CarrySip", "HydraMove", "DrinkFlow"
        ],
        "titles": [
            "SteelFlow",
            "HydroMax Flask",
            "DailySip Bottle",
            "TrailCarry Steel",
            "ChillCore Bottle",
            "ThermaGrip Flask",
            "ActiveHydrate Bottle",
            "PureSteel Carry",
            "ColdLock Bottle",
            "GymSip Flask",
            "TravelHydro Steel",
            "EverydayFlow Bottle"
        ],
        "colors": [
            "silver", "black", "blue", "white", "green", "red",
            "gray", "navy", "teal", "orange", "purple", "charcoal"
        ],
        "prices": [21.99, 24.99, 19.99, 26.99, 22.49, 27.49, 20.99, 25.99, 23.99, 18.99, 28.49, 22.99],
        "ratings": [4.5, 4.4, 4.3, 4.6, 4.4, 4.7, 4.2, 4.5, 4.4, 4.1, 4.6, 4.3],
        "review_counts": [98, 114, 87, 136, 101, 149, 79, 121, 108, 72, 157, 93],
        "attributes": [
            ["insulated", "stainless_steel", "leakproof", "easy_carry"],
            ["double_wall", "leakproof", "travel_ready"],
            ["lightweight", "easy_carry", "daily_use"],
            ["stainless_steel", "insulated", "durable"],
            ["cold_retention", "leakproof", "gym_ready"],
            ["double_wall", "easy_grip", "travel_ready"],
            ["lightweight", "gym_ready", "easy_carry"],
            ["stainless_steel", "durable", "daily_use"],
            ["cold_retention", "leakproof", "easy_carry"],
            ["gym_ready", "compact_design", "lightweight"],
            ["travel_ready", "insulated", "stainless_steel"],
            ["daily_use", "easy_carry", "durable"]
        ],
        "use_case_tags": [
            ["gym", "office", "travel"],
            ["travel", "daily_use", "office"],
            ["daily_use", "school", "office"],
            ["travel", "gym", "outdoor"],
            ["gym", "fitness", "daily_use"],
            ["travel", "office", "commute"],
            ["gym", "daily_use", "fitness"],
            ["office", "daily_use", "travel"],
            ["fitness", "travel", "daily_use"],
            ["gym", "commute", "daily_use"],
            ["travel", "outdoor", "office"],
            ["daily_use", "office", "home"]
        ],
        "description_template": "A reusable water bottle designed for everyday hydration with durable build, easy carry, and practical temperature retention."
    },
}

INVENTORY_SEQUENCE = [
    "in_stock", "in_stock", "in_stock", "low_stock",
    "in_stock", "low_stock", "in_stock", "in_stock",
    "out_of_stock", "in_stock", "low_stock", "in_stock"
]


def build_catalog():
    catalog = []

    for category, config in CATEGORY_CONFIG.items():
        for idx in range(12):
            number = idx + 1
            product_id = f"{category}_{number:03d}"

            title = config["titles"][idx]
            brand = config["brands"][idx]
            color = config["colors"][idx]
            price = config["prices"][idx]
            rating = config["ratings"][idx]
            review_count = config["review_counts"][idx]
            attributes = config["attributes"][idx]
            use_case_tags = config["use_case_tags"][idx]
            inventory_status = INVENTORY_SEQUENCE[idx]

            catalog.append(
                {
                    "id": product_id,
                    "title": f"{brand} {title}",
                    "brand": brand,
                    "category": category,
                    "price": price,
                    "currency": "USD",
                    "description": config["description_template"],
                    "attributes": attributes,
                    "use_case_tags": use_case_tags,
                    "color": color,
                    "rating": rating,
                    "review_count": review_count,
                    "inventory_status": inventory_status,
                    "image_path": f"product_images/{product_id}.jpg",
                }
            )

    return catalog


def main():
    catalog = build_catalog()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)

    print(f"Wrote {len(catalog)} products to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()