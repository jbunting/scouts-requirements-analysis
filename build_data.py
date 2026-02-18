"""
build_data.py — Troop 930 Advancement Focus Analysis
Reads the Scoutbook CSV export and produces:
  - group_data.json  (topic-centric, for scoring and topic detail pages)
  - scout_data.json  (scout-centric, for per-scout pages)

Run: python3 build_data.py <path_to_csv>
     python3 build_data.py  (uses default path below)
"""

import json
import sys
import pandas as pd

CSV_PATH       = '/mnt/user-data/uploads/ReportBuilder_Advancement_Requirements_Status_Up_to_1st_Class__20260217.csv'
GROUP_DATA_OUT = '/home/claude/group_data.json'
SCOUT_DATA_OUT = '/home/claude/scout_data.json'

# ── Configuration ──────────────────────────────────────────────────────────────

EXCLUDE_SCOUTS = {'Tommy Troy'}

RANK_ORDER = {'': 0, 'nan': 0, 'Scout': 1, 'Tenderfoot': 2, 'Second Class': 3, 'First Class': 4}
RANK_LEVEL = {'Scout': 1, 'Tenderfoot': 2, 'Second Class': 3, 'First Class': 4}

def is_done(val):
    return str(val).strip() in ['Approved', 'Awarded']

# ── Requirement full text ──────────────────────────────────────────────────────

REQ_TEXT = {
    "Scout|||1a. Scout Oath & Law": "Repeat from memory the Scout Oath, Scout Law, Scout motto, and Scout slogan. In your own words, explain their meaning.",
    "Scout|||1c. Salute & Sign": "Demonstrate the Scout sign, salute, and handshake. Explain when they should be used.",
    "Scout|||1d. First Class Badge": "Describe the First Class Scout badge and tell what each part stands for. Explain the significance of the First Class Scout badge.",
    "Scout|||1e. Outdoor Code": "Repeat from memory the Outdoor Code. List the Leave No Trace Seven Principles. Explain the difference between the two.",
    "Scout|||1f. Pledge of Allegiance": "Repeat from memory the Pledge of Allegiance. In your own words, explain its meaning.",
    "Scout|||2a. Describe Youth Leadership": "Describe how the Scouts in the troop provide its leadership.",
    "Scout|||2b. Describe Advancement": "Describe the four steps of Scout advancement.",
    "Scout|||2c. Describe Ranks": "Describe what the Scouts BSA ranks are and how they are earned.",
    "Scout|||2d. Describe Merit Badges": "Describe what merit badges are and how they are earned.",
    "Scout|||3a. Patrol Method": "Explain the patrol method. Describe the types of patrols that are used in your troop.",
    "Scout|||3b. Patrol Spirit": "Become familiar with your patrol name, emblem, flag, and yell. Explain how these items create patrol spirit.",
    "Scout|||4a. Knots (3)": "Show how to tie a square knot, two half-hitches, and a taut-line hitch. Explain how each knot is used.",
    "Scout|||4b. Whip and fuse rope": "Show the proper care of a rope by learning how to whip and fuse the ends of different kinds of rope.",
    "Scout|||5. Knife safety": "Tell what you need to know about pocketknife safety and responsibility.",
    "Tenderfoot|||1a. Prepare to camp": "Present yourself to your leader, prepared for an overnight camping trip. Show the personal and camping gear you will use. Show the right way to pack and carry it.",
    "Tenderfoot|||1b. Sleep in tent": "Spend at least one night on a patrol or troop campout. Sleep in a tent you have helped pitch.",
    "Tenderfoot|||1c. Outdoor Code": "Explain how you demonstrated the Outdoor Code and Leave No Trace on campouts or outings.",
    "Tenderfoot|||2a. Help cook a meal": "On the campout, assist in preparing one of the meals. Tell why it is important for each patrol member to share in meal preparation and cleanup.",
    "Tenderfoot|||2b. Show cooking safety": "While on a campout, demonstrate the appropriate method of safely cleaning items used to prepare, serve, and eat a meal.",
    "Tenderfoot|||2c. Explain patrol eating": "Explain the importance of eating together as a patrol.",
    "Tenderfoot|||3a. Square knot": "Demonstrate a practical use of the square knot.",
    "Tenderfoot|||3b. Two half-hitches": "Demonstrate a practical use of two half-hitches.",
    "Tenderfoot|||3c. Taut-line hitch": "Demonstrate a practical use of the taut-line hitch.",
    "Tenderfoot|||3d. Wood tools": "Demonstrate proper care, sharpening, and use of the knife, saw, and ax. Describe when each should be used.",
    "Tenderfoot|||4a. First Aid": "Show first aid for: simple cuts and scrapes, blisters on hand and foot, minor burns (first-degree), bites or stings of insects and ticks, venomous snakebite, nosebleed, frostbite and sunburn, and choking.",
    "Tenderfoot|||4b. Poisonous plants": "Describe common poisonous or hazardous plants; identify any that grow in your local area or campsite location. Tell how to treat for exposure to them.",
    "Tenderfoot|||4c. Injury prevention": "Tell what you can do while on a campout or other outdoor activity to prevent or reduce the occurrence of injuries or exposure listed in Tenderfoot requirements 4a and 4b.",
    "Tenderfoot|||4d. First-aid kit": "Assemble a personal first-aid kit to carry with you on future campouts and hikes. Tell how each item in the kit would be used.",
    "Tenderfoot|||5a. Buddy system": "Explain the importance of the buddy system as it relates to your personal safety on outings and where you live. Use the buddy system while on a troop or patrol outing.",
    "Tenderfoot|||5b. Explain actions if lost": "Describe what to do if you become lost on a hike or campout.",
    "Tenderfoot|||5c. Safe Hiking Rules": "Explain the rules of safe and responsible hiking, both on the highway and cross-country, during the day and at night.",
    "Tenderfoot|||5d. Why it is important to hike on trails": "Explain why it is important to hike on trails or other durable surfaces, and give examples of durable surfaces you saw on your outing.",
    "Tenderfoot|||6a. Fitness benchmark": "Record your best in the following tests: Pushups (60 sec), Situps/curl-ups (60 sec), Back-saver sit-and-reach, 1-mile walk/run.",
    "Tenderfoot|||6b. Improvement plan": "Develop and describe a plan for improvement in each of the activities listed in Tenderfoot requirement 6a. Keep track of your activity for at least 30 days.",
    "Tenderfoot|||6c. Test fitness plan": "Show improvement (of any degree) in each activity listed in Tenderfoot requirement 6a after practicing for 30 days.",
    "Tenderfoot|||7a. Flag basics": "Demonstrate how to display, raise, lower, and fold the U.S. flag.",
    "Tenderfoot|||7b. Service project": "Participate in a total of one hour of service in one or more service projects approved by your Scoutmaster. Explain how your service to others relates to the Scout slogan and Scout motto.",
    "Tenderfoot|||8. EDGE method": "Describe the steps in Scouting's Teaching EDGE method. Use the Teaching EDGE method to teach another person how to tie the square knot.",
    "Second Class|||1b. Leave No Trace Seven Principles": "On one of these activities, explain the Leave No Trace Seven Principles by identifying actions you can take to minimize the impact of your visit.",
    "Second Class|||1c. Select patrol camp site": "Describe the principles of Leave No Trace and how they apply to selecting and using a campsite.",
    "Second Class|||2a. Explain cooking fires": "Explain when it is appropriate to use a cooking fire and a lightweight stove. Discuss the safety procedures for use of each.",
    "Second Class|||2b. Prepare cooking fire": "Use the tools listed in Tenderfoot requirement 3d to prepare tinder, kindling, and fuel wood for a cooking fire.",
    "Second Class|||2c. Build a fire": "At an approved location, use tinder, kindling, and fuel wood to demonstrate how to build different types of fires.",
    "Second Class|||2d. Camp stove": "Demonstrate how to light a stove and to boil water.",
    "Second Class|||2e. Plan & Cook Meal": "Plan and cook one hot breakfast or lunch, selecting foods from MyPlate or the current USDA nutritional model. Explain the importance of good nutrition.",
    "Second Class|||2f. Sheet bend": "Demonstrate tying the sheet bend knot. Describe a situation in which you would use this knot.",
    "Second Class|||2g. Bowline": "Demonstrate tying the bowline knot. Describe a situation in which you would use this knot.",
    "Second Class|||3a. Orient a map": "Demonstrate how a compass works and how to orient a map. Explain what map symbols mean.",
    "Second Class|||3c. Describe hike hazards": "Describe some hazards or injuries that you might encounter on your hike and what you can do to help prevent them.",
    "Second Class|||3d. Demonstrate navigation": "Demonstrate how to find directions during the day and at night without using a compass or an electronic device.",
    "Second Class|||4. Identify wild animals": "Identify or show evidence of at least 10 kinds of wild animals (such as birds, mammals, reptiles, fish, or mollusks) found in your local area or camping location.",
    "Second Class|||5a. Know safe swim": "Tell what precautions must be taken for a safe swim.",
    "Second Class|||5b. Beginner swim test": "Demonstrate your ability to pass the BSA beginner test: Jump feetfirst into water over your head in depth, level off and swim 25 feet on the surface, stop, turn sharply, resume swimming, then return to your starting place.",
    "Second Class|||5c. Water rescues": "Demonstrate water rescue methods by reaching with your arm or leg, by reaching with a suitable object, and by throwing lines and objects.",
    "Second Class|||5d. Swimming rescues": "Explain why swimming rescues should not be attempted when a reaching or throwing rescue is possible. Explain why and how a rescue swimmer should avoid contact with the victim.",
    "Second Class|||6a. First aid": "Demonstrate first aid for: object in the eye, bite of a warm-blooded animal, puncture wounds, serious burns (second-degree), heat exhaustion, shock, heatstroke, dehydration, hypothermia, and hyperventilation.",
    "Second Class|||6b. Hurry case actions": 'Show what to do for "hurry" cases of stopped breathing, stroke, severe bleeding, and ingested poisoning.',
    "Second Class|||6c. Injury prevention": "Tell what you can do while on a campout or hike to prevent or reduce the occurrence of the injuries listed in Second Class requirements 6a and 6b.",
    "Second Class|||6d. Emergency responses": "Explain what to do in case of accidents that require emergency response in the home and backcountry. Explain what constitutes an emergency and what information you will need to provide to a responder.",
    "Second Class|||6e. Car accident response": "Tell how you should respond if you come upon the scene of a vehicular accident.",
    "Second Class|||7a. Be physically active": "After completing Tenderfoot requirement 6c, be physically active at least 30 minutes each day for five days a week for four weeks. Keep track of your activities.",
    "Second Class|||7b. Reflection & Goal Setting": "Share your challenges and successes in completing Second Class requirement 7a. Set a goal for continuing to include physical activity as part of your daily life and develop a plan for doing so.",
    "Second Class|||7c. Substance Abuse Risks": "Participate in a school, community, or troop program on the dangers of using drugs, alcohol, and tobacco. Discuss your participation with your family, and explain the dangers of substance addictions.",
    "Second Class|||8a. Flag ceremony": "Participate in a flag ceremony for your school, religious institution, chartered organization, community, or Scouting activity.",
    "Second Class|||8b. Flag respect": "Explain what respect is due the flag of the United States.",
    "Second Class|||8d. Compare 3 prices": "At a minimum of three locations, compare the cost of the item for which you are saving to determine the best place to purchase it.",
    "Second Class|||8e. 2 Hours of Service": "Participate in two hours of service through one or more service projects approved by your Scoutmaster. Tell how your service to others relates to the Scout Oath.",
    "Second Class|||9a. Personal Safety": "Explain the three R's of personal safety and protection.",
    "Second Class|||9b. Understand bullying": "Describe bullying; tell what the appropriate response is to someone who is bullying you or another person.",
    "First Class|||1b. Tread Lightly!": "Explain the potential impacts of camping, both on the environment and on other outdoor users. Explain why the Outdoor Code and Leave No Trace Seven Principles are important for protecting the outdoors.",
    "First Class|||2a. Plan a campout menu": "Help plan a menu for one of the above campouts that includes at least one breakfast, one lunch, and one dinner, and that requires cooking at least two of the meals.",
    "First Class|||3a. Know lashing uses": "Discuss when you should and should not use lashings.",
    "First Class|||3b. Demonstrate knots": "Demonstrate tying the timber hitch and clove hitch.",
    "First Class|||3c. Demonstrate lashings": "Demonstrate tying the square, shear, and diagonal lashings by joining two or more poles or staves together.",
    "First Class|||3d. Lash camp gadget": "Use lashings to make a useful camp gadget or structure.",
    "First Class|||4a. Orienteering course": "Using a map and compass, complete an orienteering course that covers at least one mile and requires measuring the height and/or width of designated items.",
    "First Class|||4b. GPS use": "Demonstrate how to use a handheld GPS unit, GPS app on a smartphone, or other electronic navigation system while on a campout or hike.",
    "First Class|||5a. Identify native plants": "Identify or show evidence of at least 10 kinds of native plants found in your local area or campsite location.",
    "First Class|||5b. Weather forecasts": "Identify two ways to obtain a weather forecast for an upcoming activity. Explain why weather forecasts are important when planning for an event.",
    "First Class|||5c. Hazardous weather": "Describe at least three natural indicators of impending hazardous weather, the potential dangerous events that might result, and the appropriate actions to take.",
    "First Class|||5d. Local weather": "Describe extreme weather conditions you might encounter in the outdoors in your local geographic area and how you would prepare for and respond to those conditions.",
    "First Class|||6a. BSA swim test": "Successfully complete the BSA swimmer test.",
    "First Class|||6b. Safety Afloat": "Tell what precautions must be taken for a safe trip afloat.",
    "First Class|||6c. Boat parts": "Identify the basic parts of a canoe, kayak, or other boat. Identify the parts of a paddle or an oar.",
    "First Class|||6d. Show boating body position": "Describe proper body positioning in a watercraft, depending on the type and size of the vessel. Explain the importance of proper body position in the boat.",
    "First Class|||6e. Line rescue": "With a helper and a practice victim, show a line rescue both as tender and as rescuer. (The practice victim should be approximately 30 feet from shore in deep water.)",
    "First Class|||7a. Bandages": "Demonstrate bandages for a sprained ankle and for injuries on the head, the upper arm, and the collarbone.",
    "First Class|||7b. Transport others": "By yourself and with a partner, show how to: transport a person from a smoke-filled room, and transport for at least 25 yards a person with a sprained ankle.",
    "First Class|||7c. Heart attack": "Tell the five most common signals of a heart attack. Explain the steps (procedures) in cardiopulmonary resuscitation (CPR).",
    "First Class|||7d. Utility hazards": "Tell what utility services exist in your home or meeting place. Describe potential hazards associated with these utilities and tell how to respond in emergency situations.",
    "First Class|||7e. Emergency plan": "Develop an emergency action plan for your home that includes what to do in case of fire, storm, power outage, and water outage.",
    "First Class|||7f. Potable water": "Explain how to obtain potable water in an emergency.",
    "First Class|||8a. Be physically active": "After completing Second Class requirement 7a, be physically active at least 30 minutes each day for five days a week for four weeks. Keep track of your activities.",
    "First Class|||8b. Reflection & Goal Setting": "Share your challenges and successes in completing First Class requirement 8a. Set a goal for continuing to include physical activity as part of your daily life.",
    "First Class|||9a. Discuss citizenship": "Visit and discuss with a selected individual approved by your leader the constitutional rights and obligations of a U.S. citizen.",
    "First Class|||9b. Study an environmental issue": "Investigate an environmental issue affecting your community. Share what you learned with your patrol or troop.",
    "First Class|||9d. Complete service project(s)": "Participate in three hours of service through one or more service projects approved by your Scoutmaster. The project(s) must not be the same as those used for Tenderfoot 7b and Second Class 8e.",
}

# ── Topic groupings ────────────────────────────────────────────────────────────

GROUPINGS = {
    "Citizenship & Scout Values": {
        "Scout":        ["1a. Scout Oath & Law", "1c. Salute & Sign", "1d. First Class Badge",
                         "1f. Pledge of Allegiance", "2a. Describe Youth Leadership",
                         "2b. Describe Advancement", "2c. Describe Ranks", "2d. Describe Merit Badges",
                         "3a. Patrol Method", "3b. Patrol Spirit"],
        "Tenderfoot":   ["7a. Flag basics", "7b. Service project"],
        "Second Class": ["8a. Flag ceremony", "8b. Flag respect", "8e. 2 Hours of Service",
                         "9a. Personal Safety", "9b. Understand bullying\t"],
        "First Class":  ["9a. Discuss citizenship", "9b. Study an environmental issue",
                         "9d. Complete service project(s)"],
    },
    "First Aid & Safety": {
        "Scout":        ["5. Knife safety"],
        "Tenderfoot":   ["4a. First Aid", "4b. Poisonous plants", "4c. Injury prevention\t", "4d. First-aid kit"],
        "Second Class": ["6a. First aid", "6b. Hurry case actions", "6c. Injury prevention\t",
                         "6d. Emergency responses", "6e. Car accident response\t"],
        "First Class":  ["7a. Bandages", "7b. Transport others", "7c. Heart attack",
                         "7d. Utility hazards", "7e. Emergency plan", "7f. Potable water"],
    },
    "Swimming & Water Safety": {
        "Scout": [], "Tenderfoot": [],
        "Second Class": ["5a. Know safe swim", "5b. Beginner swim test",
                         "5c. Water rescues", "5d. Swimming rescues"],
        "First Class":  ["6a. BSA swim test", "6b. Safety Afloat", "6c. Boat parts",
                         "6d. Show boating body position", "6e. Line rescue"],
    },
    "Cooking & Fire": {
        "Scout": [],
        "Tenderfoot":   ["2a. Help cook a meal", "2b. Show cooking safety", "2c. Explain patrol eating"],
        "Second Class": ["2a. Explain cooking fires", "2b. Prepare cooking fire", "2c. Build a fire",
                         "2d. Camp stove", "2e. Plan & Cook Meal"],
        "First Class":  ["2a. Plan a campout menu\t"],
    },
    "Knots & Lashings": {
        "Scout":        ["4a. Knots (3)", "4b. Whip and fuse rope"],
        "Tenderfoot":   ["3a. Square knot", "3b. Two half-hitches", "3c. Taut-line hitch", "3d. Wood tools"],
        "Second Class": ["2f. Sheet bend", "2g. Bowline"],
        "First Class":  ["3a. Know lashing uses", "3b. Demonstrate knots",
                         "3c. Demonstrate lashings", "3d. Lash camp gadget"],
    },
    "Navigation & Hiking": {
        "Scout": [],
        "Tenderfoot":   ["5a. Buddy system\t", "5b. Explain actions if lost",
                         "5c. Safe Hiking Rules", "5d. Why it is important to hike on trails"],
        "Second Class": ["3a. Orient a map\t", "3c. Describe hike hazards", "3d. Demonstrate navigation\t"],
        "First Class":  ["4a. Orienteering course", "4b. GPS use"],
    },
    "Fitness & Health": {
        "Scout": [],
        "Tenderfoot":   ["6a. Fitness benchmark", "6b. Improvement plan", "6c. Test fitness plan"],
        "Second Class": ["7a. Be physically active", "7b. Reflection & Goal Setting",
                         "7c. Substance Abuse Risks"],
        "First Class":  ["8a. Be physically active", "8b. Reflection & Goal Setting"],
    },
    "Nature & Environment": {
        "Scout": [], "Tenderfoot": ["4b. Poisonous plants"],
        "Second Class": ["4. Identify wild animals"],
        "First Class":  ["5a. Identify native plants", "5b. Weather forecasts",
                         "5c. Hazardous weather", "5d. Local weather"],
    },
    "Camping & Outdoor Ethics": {
        "Scout":        ["1e. Outdoor Code"],
        "Tenderfoot":   ["1a. Prepare to camp", "1b. Sleep in tent", "1c. Outdoor Code"],
        "Second Class": ["1b. Leave No Trace Seven Principles", "1c. Select patrol camp site"],
        "First Class":  ["1b. Tread Lightly!"],
    },
    "Financial & Personal Development": {
        "Scout": [], "Tenderfoot": ["8. EDGE method"],
        "Second Class": ["8d. Compare 3 prices\t"],
        "First Class":  [],
    },
}

# ── Other requirements (excluded from scoring, shown per-scout) ───────────────
# (csv_column, min_rank_level_to_unlock, display_label, full_text)
OTHER_REQS = {
    "Scout|||1b. Scout Spirit": (
        "1b. Scout Spirit", 1, "1b. Scout Spirit",
        "Explain what Scout spirit is. Describe some ways you have shown Scout spirit by practicing the Scout Oath, Scout Law, Scout motto, and Scout slogan."),
    "Tenderfoot|||9. Scout spirit": (
        "9. Scout spirit", 2, "9. Scout spirit",
        "Demonstrate Scout spirit by living the Scout Oath and Scout Law. Tell how you have done your duty to God and how you have lived four different points of the Scout Law in your everyday life."),
    "Second Class|||10. Scout spirit": (
        "10. Scout spirit", 3, "10. Scout spirit",
        "Demonstrate Scout spirit by living the Scout Oath and Scout Law. Tell how you have done your duty to God and how you have lived four different points of the Scout Law in your everyday life."),
    "Second Class|||1a. Participation": (
        "1a. Participation", 3, "1a. Participation",
        "Since joining, participate in five separate troop/patrol activities, at least three of which must be held outdoors."),
    "First Class|||1a. Participate in 10 events": (
        "1a. Participate in 10 events", 4, "1a. Participate in 10 events",
        "Since joining Scouts BSA, participate in 10 separate troop/patrol activities, at least six of which must be held outdoors. Of the outdoor activities, at least three must include overnight camping."),
    "First Class|||10. Invite a friend to Scouts": (
        "10. Invite a friend to Scouts", 4, "10. Invite a friend to Scouts",
        "Tell someone who is eligible to join Scouts BSA, or an inactive Scout, about your Scouting activities. Invite this person to an outing, activity, service project, or meeting."),
    "Scout|||6a. Protection from Child Abuse": (
        "6a. Protection from Child Abuse", 1, "6a. Protection from Child Abuse",
        "With your parent or guardian, complete the exercises in the pamphlet How to Protect Your Children From Child Abuse: A Parent's Guide and view the Personal Safety Awareness videos."),
    "Scout|||6b. Personal Safety Awareness": (
        "6b. Personal Safety Awareness", 1, "6b. Personal Safety Awareness",
        "With your parent or guardian, complete the exercises in the pamphlet How to Protect Your Children From Child Abuse: A Parent's Guide and view the Personal Safety Awareness videos."),
    "Second Class|||8c. Plan an earning goal": (
        "8c. Plan an earning goal", 3, "8c. Plan an earning goal",
        "With your parents or guardian, decide on an amount of money that you would like to earn, based on the cost of a specific item you would like to purchase. Develop a written plan to earn the amount agreed upon and follow that plan."),
    "Second Class|||3b. Hike 5 miles": (
        "3b. Hike 5 miles\t", 3, "3b. Hike 5 miles",
        "Using a compass and a map, take a 5-mile hike (or 10-mile bike ride) approved by your adult leader and your parent or guardian."),
}


def main():
    csv_path       = sys.argv[1] if len(sys.argv) > 1 else CSV_PATH
    group_data_out = sys.argv[2] if len(sys.argv) > 2 else GROUP_DATA_OUT
    scout_data_out = sys.argv[3] if len(sys.argv) > 3 else SCOUT_DATA_OUT
    df = pd.read_csv(csv_path)
    df = df.rename(columns={df.columns[0]: 'Name'})

    # ── group_data ────────────────────────────────────────────────────────────
    req_scouts = {}

    for _, row in df.iterrows():
        name = row['Name']
        if name in EXCLUDE_SCOUTS:
            continue
        patrol = row['Sub Unit']
        current_rank = str(row['Current Rank']).strip()
        scout_rank_level = RANK_ORDER.get(current_rank, 0)

        for group_name, rank_reqs in GROUPINGS.items():
            for req_rank, req_list in rank_reqs.items():
                if RANK_LEVEL[req_rank] <= scout_rank_level:
                    continue
                for req_col in req_list:
                    if req_col not in df.columns:
                        continue
                    key = f"{req_rank}|||{req_col.strip()}"
                    if key not in req_scouts:
                        req_scouts[key] = {"needs": [], "done": []}
                    entry = {"name": name, "patrol": patrol,
                             "rank": current_rank if current_rank not in ['nan',''] else '—'}
                    if not is_done(row[req_col]):
                        if entry not in req_scouts[key]["needs"]:
                            req_scouts[key]["needs"].append(entry)
                    else:
                        if entry not in req_scouts[key]["done"]:
                            req_scouts[key]["done"].append(entry)

    group_data = {}
    for group_name, rank_reqs in GROUPINGS.items():
        reqs = []
        for req_rank, req_list in rank_reqs.items():
            for req_col in req_list:
                key = f"{req_rank}|||{req_col.strip()}"
                reqs.append({
                    "key": key, "rank": req_rank, "label": req_col.strip(),
                    "text": REQ_TEXT.get(key, ""),
                    "needs": req_scouts.get(key, {}).get("needs", []),
                    "done":  req_scouts.get(key, {}).get("done",  []),
                })
        group_data[group_name] = reqs

    with open(group_data_out, 'w') as f:
        json.dump(group_data, f, indent=2)

    # ── scout_data ────────────────────────────────────────────────────────────
    scout_data = {}

    for _, row in df.iterrows():
        name = row['Name']
        if name in EXCLUDE_SCOUTS:
            continue
        patrol = row['Sub Unit']
        current_rank = str(row['Current Rank']).strip()
        scout_rank_level = RANK_ORDER.get(current_rank, 0)
        display_rank = current_rank if current_rank not in ['nan', ''] else '—'

        scout_data[name] = {"name": name, "patrol": patrol, "rank": display_rank,
                            "topics": {}, "other": []}

        for group_name, rank_reqs in GROUPINGS.items():
            topic_reqs = []
            for req_rank, req_list in rank_reqs.items():
                if RANK_LEVEL[req_rank] <= scout_rank_level:
                    continue
                for req_col in req_list:
                    if req_col not in df.columns:
                        continue
                    key = f"{req_rank}|||{req_col.strip()}"
                    if not is_done(row[req_col]):
                        topic_reqs.append({"rank": req_rank, "label": req_col.strip(),
                                           "text": REQ_TEXT.get(key, "")})
            if topic_reqs:
                scout_data[name]["topics"][group_name] = topic_reqs

        for key, (col, min_level, label, text) in OTHER_REQS.items():
            if min_level <= scout_rank_level:
                continue
            if col not in df.columns:
                continue
            if not is_done(row[col]):
                scout_data[name]["other"].append({"key": key, "label": label, "text": text})

        scout_data[name]['total_outstanding'] = sum(len(v) for v in scout_data[name]['topics'].values())
        scout_data[name]['total_other'] = len(scout_data[name]['other'])

    with open(scout_data_out, 'w') as f:
        json.dump(scout_data, f, indent=2)

    print(f"Scouts: {len(scout_data)}  |  group_data -> {group_data_out}  |  scout_data -> {scout_data_out}")
    print()
    for name, sd in scout_data.items():
        print(f"  {name:<22} {sd['patrol']:<10} {sd['rank']:<14} "
              f"{sd['total_outstanding']:>3} topic   {sd['total_other']:>2} other")


if __name__ == '__main__':
    main()
