MANUAL_SECTIONS = [
    {"id":"section_1","title":"Product Identification","icon":"🏷️","subsections":[
        {"id":"1_1","title":"1.1 General Identification","fields":[
            {"name":"commercial_name","label":"Commercial name","required":True},
            {"name":"internal_code","label":"Internal code (SKU)","required":True},
            {"name":"product_family","label":"Product family","required":True},
            {"name":"hardware_version","label":"Hardware generation / version","required":True},
            {"name":"firmware_version","label":"Minimum compatible firmware version","required":True},
            {"name":"launch_date","label":"Launch date","required":True},
        ]},
        {"id":"1_2","title":"1.2 Responsible Team","fields":[
            {"name":"maintenance_lead","label":"Maintenance lead","required":True},
            {"name":"technical_support","label":"Technical support","required":True},
            {"name":"design_engineer","label":"Design engineer","required":False},
            {"name":"manufacturer_contact","label":"Manufacturer / supplier contact","required":False},
        ]}
    ]},
    {"id":"section_2","title":"Technical Specifications","icon":"⚙️","subsections":[
        {"id":"2_1","title":"2.1 Dimensions and Weight","fields":[
            {"name":"dimensions","label":"Length × width × height (cm)","required":True},
            {"name":"weight","label":"Weight empty (kg)","required":True},
        ]},
        {"id":"2_2","title":"2.2 Mobile Mechanical Systems","fields":[
            {"name":"locomotion_type","label":"Type of locomotion","required":False},
            {"name":"wheel_material","label":"Material of wheels / legs","required":False},
            {"name":"end_effector","label":"End effector (if applicable)","required":False},
        ]},
        {"id":"2_3","title":"2.3 Critical Sensors","fields":[
            {"name":"lidar","label":"LiDAR (model, range)","required":True},
            {"name":"cameras","label":"Cameras (quantity, type)","required":True},
            {"name":"other_sensors","label":"Other sensors with replaceable components","required":False},
        ]},
        {"id":"2_4","title":"2.4 Computing and Electronics","fields":[
            {"name":"computing_unit","label":"Main computing unit","required":False},
            {"name":"power_supply","label":"Internal power supply (model, power)","required":False},
        ]},
        {"id":"2_5","title":"2.5 Environmental Conditions","fields":[
            {"name":"op_temp_range","label":"Operating temperature range (°C)","required":True},
            {"name":"ip_classification","label":"Protection classification (IP)","required":False},
            {"name":"storage_temp","label":"Storage temperature range (°C)","required":True},
            {"name":"humidity_behavior","label":"Behavior under extreme humidity","required":False},
        ]}
    ]},
    {"id":"section_3","title":"Power System and Battery","icon":"🔋","subsections":[
        {"id":"3_1","title":"3.1 Main Battery Specifications","fields":[
            {"name":"battery_type","label":"Battery type","required":True},
            {"name":"battery_capacity","label":"Nominal capacity (Wh)","required":True},
            {"name":"battery_voltage","label":"Nominal voltage / operating range (V)","required":True},
            {"name":"max_discharge","label":"Maximum discharge current (A)","required":True},
            {"name":"battery_temp","label":"Battery operating temperature (°C)","required":True},
            {"name":"bms","label":"Battery Management System (BMS)","required":False},
        ]},
        {"id":"3_2","title":"3.2 Chargers and Infrastructure","fields":[
            {"name":"charger_type","label":"Standard charger type","required":True},
            {"name":"charge_time","label":"Charge time 0–100% (h)","required":True},
            {"name":"fast_charge","label":"Fast charge time (if applicable)","required":False},
            {"name":"alt_charging","label":"Alternative charging method","required":False},
            {"name":"charger_protocol","label":"Charger communication protocol","required":False},
        ]}
    ]},
    {"id":"section_4","title":"Preventive Maintenance","icon":"🔧","subsections":[
        {"id":"4_1","title":"4.1 Maintenance Schedule","fields":[
            {"name":"daily_checks","label":"Daily inspection checklist","required":True},
            {"name":"weekly_tasks","label":"Weekly maintenance tasks","required":True},
            {"name":"monthly_tasks","label":"Monthly maintenance tasks","required":True},
            {"name":"periodic_tasks","label":"Periodic tasks (hours/cycles)","required":True},
        ]},
        {"id":"4_2","title":"4.2 Lubrication Plan","fields":[
            {"name":"lubrication_points","label":"Lubrication points","required":False},
            {"name":"lubricant_spec","label":"Lubricant specification","required":False},
            {"name":"lubrication_frequency","label":"Lubrication frequency","required":False},
        ]},
        {"id":"4_3","title":"4.3 Wear Components","fields":[
            {"name":"wear_components","label":"List of fast-wear components","required":True},
            {"name":"replacement_criteria","label":"Replacement criteria","required":True},
            {"name":"service_life","label":"Expected service life per component","required":True},
        ]}
    ]},
    {"id":"section_5","title":"Corrective Maintenance","icon":"🛠️","subsections":[
        {"id":"5_1","title":"5.1 Fault Diagnosis","fields":[
            {"name":"fault_codes","label":"Common fault codes and meanings","required":True},
            {"name":"diagnostic_procedure","label":"Diagnostic procedure","required":True},
            {"name":"diagnostic_tools","label":"Required diagnostic tools","required":False},
        ]},
        {"id":"5_2","title":"5.2 Replacement Procedures","fields":[
            {"name":"critical_replacements","label":"Critical component replacement procedures","required":True},
            {"name":"tools_required","label":"Tools required for maintenance","required":True},
            {"name":"safety_warnings","label":"Safety warnings during maintenance","required":True},
        ]}
    ]},
    {"id":"section_6","title":"Safety","icon":"⚠️","subsections":[
        {"id":"6_1","title":"6.1 Safety Guidelines","fields":[
            {"name":"safety_precautions","label":"General safety precautions","required":True},
            {"name":"ppe_required","label":"Required PPE","required":True},
            {"name":"emergency_procedures","label":"Emergency stop procedures","required":True},
            {"name":"electrical_safety","label":"Electrical safety guidelines","required":True},
        ]}
    ]},
    {"id":"section_7","title":"Assembly & BOM Reference","icon":"📦","subsections":[
        {"id":"7_1","title":"7.1 Bill of Materials Summary","fields":[
            {"name":"bom_critical_parts","label":"Critical parts list (from BOM)","required":True},
            {"name":"bom_consumables","label":"Consumables and spare parts","required":True},
            {"name":"supplier_info","label":"Key supplier information","required":False},
        ]},
        {"id":"7_2","title":"7.2 Assembly Notes","fields":[
            {"name":"assembly_sequence","label":"Critical assembly sequence notes","required":False},
            {"name":"torque_specs","label":"Torque specifications for critical fasteners","required":False},
            {"name":"special_tools","label":"Special tools for assembly/disassembly","required":False},
        ]}
    ]},
    {"id":"section_8","title":"Electronics & Firmware","icon":"🔌","subsections":[
        {"id":"8_1","title":"8.1 Electronic Systems","fields":[
            {"name":"main_boards","label":"Main electronic boards description","required":True},
            {"name":"wiring_diagram","label":"Wiring diagram reference","required":True},
            {"name":"connector_pinout","label":"Key connector pinouts","required":False},
        ]},
        {"id":"8_2","title":"8.2 Firmware and Calibration","fields":[
            {"name":"flash_procedure","label":"Flashing / update procedure","required":True},
            {"name":"calibration_procedure","label":"Calibration procedure","required":True},
            {"name":"calibration_frequency","label":"Calibration frequency","required":True},
        ]}
    ]}
]

FILE_TYPE_KEYWORDS = {
    "datasheet":          ["datasheet","specs","specifications","product_specs","ficha"],
    "bom":                ["bom","bill_of_materials","parts_list","master_bom"],
    "assembly":           ["assembly","assembly_sequence","ensamble"],
    "electronic_diagram": ["electronic_diagram","schematic","wiring","diagram"],
    "safety":             ["safety","seguridad","sds"],
    "calibration":        ["calibration","calibracion","test","flash"],
    "manual":             ["manual","instructions","guide"],
    "off_shelf":          ["off_shelf","offshelf","vendor_manual"],
}

FILE_TYPE_TO_SECTIONS = {
    "datasheet":          ["section_1","section_2","section_3"],
    "bom":                ["section_7"],
    "assembly":           ["section_7","section_4"],
    "electronic_diagram": ["section_8"],
    "safety":             ["section_6"],
    "calibration":        ["section_8"],
    "manual":             ["section_4","section_5"],
    "off_shelf":          ["section_7","section_4"],
}
