import os
import random
import pandas as pd
from datetime import datetime, timedelta

def generate_dataset(num_records=3000):
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    
    locations = [
        "Main Block - Room 101", "Main Block - Room 204", "Main Block - Room 302", "Main Block - Staff Room 2",
        "Science Block - Physics Lab 1", "Science Block - Chemistry Lab 2", "Science Block - Zoology Lab",
        "IT Block - MCA Computer Center", "IT Block - Lab 3", "IT Block - Server Room", "IT Block - Room 405",
        "MBA Block - Seminar Hall 1", "MBA Block - Room 102", "MBA Block - Faculty Cabin 4",
        "Kamarajar Hostel - Block A Room 12", "Kamarajar Hostel - Block B Washroom 2", "Kamarajar Hostel - Dining Hall",
        "Girls Hostel - Block C Room 24", "Girls Hostel - Common Study Room", "Girls Hostel - Water Cooler Area",
        "Central Library - 1st Floor Reading Room", "Central Library - Digital Resource Center",
        "Kamarajar Auditorium - Main Stage", "College Canteen - Kitchen Area", "College Canteen - Dining Lounge",
        "Sports Complex - Indoor Gymnasium", "Sports Complex - Ground Floodlights", "Administrative Office - Principal Office",
        "Administrative Office - Accounts Counter 3", "Exam Cell - Control Room"
    ]
    
    templates = {
        "Electrical": [
            ("Projector not powering on in {loc}", "The overhead projector fails to turn on during lectures. Status light flashes red.", "Critical", "Inspect projector power module and replace lamp/fuse immediately."),
            ("Ceiling fan making screeching noise in {loc}", "Fan runs very slow and makes loud metallic grinding noise.", "Medium", "Lubricate fan motor bearings or replace capacitor."),
            ("Tube light flickering constantly in {loc}", "Light blinks rapidly causing eye strain for students.", "Low", "Replace fluorescent tube starter or LED driver."),
            ("Power outlet socket burnt out in {loc}", "Smoke smell observed from wall socket. Sparking when plugging in laptop charger.", "Critical", "Isolate circuit breaker, isolate switchboard, and replace damaged socket."),
            ("AC unit not cooling in {loc}", "Air conditioner blows warm air only. Display shows error code E4.", "High", "Clean air filter, check refrigerant pressure and compressor capacitor."),
            ("UPS backup beep sounding continuously in {loc}", "UPS system is tripping to battery mode even when main supply is available.", "High", "Inspect input voltage circuit and test battery bank health."),
            ("Corridor lights not working in {loc}", "All ceiling lights in the hallway are dark, causing safety hazard at night.", "Medium", "Check main switch distribution board fuse and replace blown bulbs.")
        ],
        "Plumbing": [
            ("Water leakage from pipe in {loc}", "Constant water stream leaking onto floor from sink drain pipe.", "High", "Replace leaking PVC joint and apply pipe sealing tape."),
            ("Washbasin tap continuously dripping in {loc}", "Water tap does not close fully. Wastage of water.", "Low", "Replace tap washer or cartridge valve."),
            ("Flush tank malfunction in {loc}", "Toilet flush valve stuck open, causing water overflow.", "Medium", "Repair flush mechanism float valve and clean intake assembly."),
            ("Restroom drain clogged in {loc}", "Water standing 2 inches deep in washroom due to blocked floor drain.", "High", "Unblock drain line using plumbing auger/snake and clear debris."),
            ("Water cooler dispenser cold water tap broken in {loc}", "Tap handle snapped off, water gushing out continuously.", "Critical", "Shut main inlet valve immediately and install replacement stainless tap."),
            ("Low water pressure in overhead tank line at {loc}", "Taps in washrooms have extremely weak flow.", "Medium", "Inspect booster pump pressure switch and check for air lock in supply pipe.")
        ],
        "Civil/Furniture": [
            ("Wooden bench broken in {loc}", "Support leg of front row bench snapped under weight.", "Medium", "Re-weld metal frame or replace wooden bench slat."),
            ("Door lock jammed in {loc}", "Key turns loosely but door latch refuses to retract.", "High", "Disassemble door handle assembly, lubricate or replace mortise lock cylinder."),
            ("Window glass panel cracked in {loc}", "Vandalism/wind caused diagonal crack on window pane.", "Medium", "Remove broken glass pieces safely and fit new clear window pane."),
            ("Ceiling plaster peeling off in {loc}", "Small concrete chunks falling from ceiling onto student desks.", "Critical", "Inspect roof slab moisture level, remove loose plaster, and apply repair mortar."),
            ("Podium wooden desk unstable in {loc}", "Teacher's lecture desk wobbles severely due to missing screw.", "Low", "Level desk legs and tighten all structural screws."),
            ("Whiteboard frame detached from wall in {loc}", "Heavy marker board hanging loosely on one side.", "High", "Re-anchor wall brackets with heavy-duty rawl plugs.")
        ],
        "Network/IT": [
            ("Wi-Fi access point offline in {loc}", "No SSID signal visible. Students unable to connect to campus network.", "High", "Reboot AP unit, check PoE Ethernet cable connection to switch."),
            ("LAN port inactive at computer desk in {loc}", "PC shows 'Network Cable Unplugged' despite cable connected.", "Medium", "Test wall jack with RJ45 cable tester and re-terminate port on patch panel."),
            ("Desktop computer blue screen error in {loc}", "PC reboots randomly with BSOD error MEMORY_MANAGEMENT.", "Medium", "Run RAM diagnostics, reseat memory modules, clean dust from motherboard."),
            ("Lab Printer paper jam and error code in {loc}", "Central network printer stuck in error state.", "Low", "Clear jammed paper from roller path and reset print queue."),
            ("Smart Class Interactive Display touch unresponsive in {loc}", "Screen displays video correctly but touch input does not register.", "High", "Calibrate IR touch frame, update USB device drivers."),
            ("Campus Firewall blocking educational portal in {loc}", "Unable to load NPTEL and Swayam academic websites.", "Medium", "Update web filter white-list policy on core firewall.")
        ],
        "Housekeeping": [
            ("Dust and trash accumulation in {loc}", "Classroom floor and bin not cleaned since morning.", "Low", "Sweep floor, mop surface, and empty waste bins."),
            ("Spilled chemical liquid on floor in {loc}", "Corrosive solvent spilled near laboratory bench.", "Critical", "Evacuate immediate area, apply neutralizing absorbent, and deep clean floor."),
            ("Restroom foul odor and unsanitary state in {loc}", "Restroom requires immediate sanitization and disinfectant spray.", "High", "Scrub tiles with antibacterial cleaner and restock soap dispenser."),
            ("Whiteboard heavily stained with permanent marker in {loc}", "Board surface cannot be erased with standard eraser.", "Low", "Apply whiteboard cleaning solution and restore smooth surface coating."),
            ("Cobwebs and dust on high ceiling fixtures in {loc}", "Dust falling on computer monitors in lab.", "Low", "Perform high-reach vacuum cleaning of ceiling corners.")
        ],
        "Lab Equipment": [
            ("Digital Oscilloscope channel 2 malfunctioning in {loc}", "Signal input on Ch2 shows noise waveform only.", "High", "Calibrate scope channel circuitry or replace BNC probe cable."),
            ("Microscope illumination LED burnt out in {loc}", "Light source unresponsive, preventing slide observation.", "Medium", "Replace LED bulb module and check power adapter fuse."),
            ("Centrifuge machine vibration in {loc}", "Rotor wobbles violently when speed exceeds 2000 RPM.", "Critical", "Check rotor balance, tighten shaft nut, and inspect rubber mounts."),
            ("Fume hood exhaust fan silent in {loc}", "Chemical fumes lingering in lab due to non-functioning exhaust.", "Critical", "Inspect motor capacitor and exhaust duct airflow damper."),
            ("Spectrophotometer reading drift in {loc}", "Absorbance values fluctuate without sample.", "Medium", "Clean optical cuvette chamber and re-align tungsten lamp source.")
        ],
        "Other": [
            ("Stray dog roaming inside {loc}", "Dog entered hallway causing panic among students.", "Medium", "Dispatch security team to safely escort animal off campus premises."),
            ("Noise disturbance near {loc}", "Construction work sound disrupting ongoing semester exam.", "High", "Direct construction crew to pause heavy machinery during examination hours."),
            ("Notice board glass lock key missing for {loc}", "Unable to update official circular notices.", "Low", "Provide duplicate key or replace cabinet lock mechanism."),
            ("Public address speaker distorted in {loc}", "Announcement voice audio heavily crackling.", "Low", "Adjust amplifier gain level and check speaker wire connection.")
        ]
    }

    records = []
    base_time = datetime.now() - timedelta(days=90)

    for i in range(1, num_records + 1):
        cat = random.choice(list(templates.keys()))
        tmpl = random.choice(templates[cat])
        loc = random.choice(locations)
        
        title_fmt, desc_fmt, base_prio, action = tmpl
        title = title_fmt.format(loc=loc)
        desc = desc_fmt
        
        variations = [
            " Urgent attention required before next session.",
            " Reported by department coordinator.",
            " Issue has been persistent for the last two days.",
            " Please send maintenance team at the earliest.",
            " Affecting daily academic activities.",
            ""
        ]
        desc += random.choice(variations)

        priority = base_prio
        if random.random() < 0.1:
            prios = ["Critical", "High", "Medium", "Low"]
            priority = random.choice(prios)

        sla_map = {"Critical": 0.5, "High": 2.0, "Medium": 8.0, "Low": 24.0}
        target_hours = sla_map[priority]

        created_dt = base_time + timedelta(minutes=random.randint(0, 90 * 24 * 60))

        records.append({
            "id": i,
            "title": title,
            "description": desc,
            "location": loc,
            "category": cat,
            "priority": priority,
            "target_resolution_hours": target_hours,
            "suggested_action": action,
            "created_at": created_dt.strftime("%Y-%m-%d %H:%M:%S")
        })

    df = pd.DataFrame(records)
    csv_path = os.path.join(output_dir, "dataset.csv")
    df.to_csv(csv_path, index=False)
    print(f"Generated {len(df)} synthetic complaint records at: {csv_path}")

if __name__ == "__main__":
    generate_dataset(3000)
