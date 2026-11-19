"""Editorial v37 route helpers.

Only explicitly migrated public pages are routed to dedicated editorial
partials. Everything else keeps the existing ExactPageLayout / Wagtail
renderer under the shared v37 skin, which makes the migration incremental and
reversible.
"""

from django import template
from django.conf import settings

from home.local_search import HELD_PUBLIC_AREA_SLUGS, is_held_public_area_page

register = template.Library()

EDITORIAL_V37_TEMPLATES = {
    "acne-treatment": "home/editorial_v37/treatments/acne-treatment.html",
    "acne-scar-treatment": "home/editorial_v37/treatments/acne-scar-treatment.html",
    "pigmentation-treatment": "home/editorial_v37/treatments/pigmentation-treatment.html",
    "melasma-treatment": "home/editorial_v37/treatments/melasma-treatment.html",
    "fungal-infection-treatment": "home/editorial_v37/treatments/fungal-infection-treatment.html",
    "hair-fall-treatment": "home/editorial_v37/treatments/hair-fall-treatment.html",
    "hair-transplant": "home/editorial_v37/treatments/hair-transplant.html",
    "laser-hair-reduction": "home/editorial_v37/treatments/laser-hair-reduction.html",
    "botulinum-toxin-dermal-fillers": "home/editorial_v37/treatments/botulinum-toxin-dermal-fillers.html",
    "book-appointment": "home/editorial_v37/booking.html",
    "appointment-request-received": "home/editorial_v37/appointment-request-received.html",
    "contact": "home/editorial_v37/contact.html",
    "dr-cheena-langer": "home/editorial_v37/doctor.html",
    "karan-nagar": "home/editorial_v37/clinic.html",
    "paloura": "home/editorial_v37/clinic.html",
}


def _guide(
    *,
    kicker,
    headline,
    emphasis,
    lede,
    fallback_image,
    meta,
    section_title,
    section_intro,
    principles,
    assessment,
    logic_title,
    logic_intro,
    steps,
    faqs,
    related_href="",
    related_label="",
):
    return {
        "kicker": kicker,
        "headline": headline,
        "emphasis": emphasis,
        "lede": lede,
        "fallback_image": fallback_image,
        "meta": [{"label": label, "value": value} for label, value in meta],
        "section_title": section_title,
        "section_intro": section_intro,
        "principles": [
            {"label": label, "title": title, "copy": copy}
            for label, title, copy in principles
        ],
        "assessment": assessment,
        "logic_title": logic_title,
        "logic_intro": logic_intro,
        "steps": [
            {"label": label, "title": title, "copy": copy}
            for label, title, copy in steps
        ],
        "faqs": [{"q": question, "a": answer} for question, answer in faqs],
        "related_href": related_href,
        "related_label": related_label,
    }


EDITORIAL_V37_GUIDES = {
    "mnrf-treatment": _guide(
        kicker="MNRF · acne scar and texture care · Jammu",
        headline="Microneedling RF works best when the",
        emphasis="indication is clear.",
        lede="MNRF combines controlled microneedling with radiofrequency energy. It may be considered for selected scar and texture concerns after the skin, scar pattern and downtime expectations are assessed.",
        fallback_image="images/visual-cues/acne-care-512.webp",
        meta=[("Use", "selected scars + texture"), ("Plan", "depth depends on indication"), ("Course", "often staged"), ("Review", "response guides next step")],
        section_title="A device is not the diagnosis.",
        section_intro="The same technology can be used differently depending on what is being treated, skin characteristics and whether active inflammation is still present.",
        principles=[
            ("Scar type", "Morphology matters.", "Rolling, boxcar and mixed scars do not necessarily respond in the same way, and deeper tethering may need a different or combined approach."),
            ("Skin context", "Active acne comes first.", "Ongoing inflammatory acne, irritation or infection can change timing and preparation."),
            ("Downtime", "Plan for recovery.", "Redness, swelling and temporary sensitivity can occur, so aftercare and sun protection matter."),
        ],
        assessment=["Scar type and depth", "Active acne or inflammation", "Skin tone and tendency to pigment after procedures", "Previous scar procedures and response", "Downtime tolerance and treatment priorities", "Current medicines and relevant medical history"],
        logic_title="Build the procedure around the scar pattern.",
        logic_intro="MNRF may sit inside a broader scar plan rather than being the only step.",
        steps=[
            ("Assess", "Map the scar pattern", "Identify rolling, boxcar, ice-pick, mixed scars and any tethering before selecting a procedure."),
            ("Prepare", "Control active disease", "Active acne and significant irritation are generally addressed before scar-focused procedures."),
            ("Treat", "Select settings for the indication", "Needle depth and energy are procedure decisions made after examination, not fixed website presets."),
            ("Review", "Reassess before repeating", "Response, healing and pigmentation risk help decide whether to repeat, combine or change the next step."),
        ],
        faqs=[
            ("Is MNRF suitable for every acne scar?", "No. Scar morphology and depth matter, and some scars may need other or combined procedures."),
            ("Is there downtime?", "Temporary redness, swelling or sensitivity can occur. The expected recovery period varies with the treatment plan."),
            ("Can active acne and scars be treated at the same time?", "Active inflammatory acne is commonly controlled before scar-focused procedural work is prioritised."),
        ],
        related_href="/treatments/acne-scar-treatment/",
        related_label="Explore acne scar planning",
    ),
    "fractional-co2-laser": _guide(
        kicker="Fractional CO₂ laser · resurfacing · Jammu",
        headline="Resurfacing needs a",
        emphasis="reason, not a trend.",
        lede="Fractional CO₂ laser may be considered for selected textural scars and resurfacing concerns. Skin type, scar morphology, pigmentation risk and recovery time all influence planning.",
        fallback_image="images/visual-cues/complete-care-512.webp",
        meta=[("Target", "selected texture + scars"), ("Recovery", "downtime matters"), ("Risk", "pigment change can occur"), ("Plan", "settings are individual")],
        section_title="Resurfacing is not one universal setting.",
        section_intro="The decision is shaped by the concern, skin characteristics and how much recovery is acceptable.",
        principles=[
            ("Indication", "Texture first.", "Fractional CO₂ is considered for selected resurfacing indications rather than every pigmentation or acne concern."),
            ("Skin tone", "Pigment risk matters.", "Post-inflammatory pigmentation risk is part of planning, particularly in darker skin tones."),
            ("Aftercare", "Healing is part of treatment.", "Post-procedure care and sun protection are important parts of the treatment course."),
        ],
        assessment=["Scar or texture pattern", "Skin tone and pigmentation history", "Active acne, infection or irritation", "Previous resurfacing procedures", "Expected downtime", "Sun exposure and ability to follow aftercare"],
        logic_title="Match resurfacing intensity to the indication.",
        logic_intro="A more aggressive treatment is not automatically a better treatment.",
        steps=[
            ("Assess", "Confirm the target", "Different scar types and texture concerns may need different or combined techniques."),
            ("Plan", "Balance benefit and recovery", "Treatment intensity is selected around the indication, skin context and acceptable downtime."),
            ("Recover", "Protect healing skin", "Aftercare focuses on barrier recovery, irritation control and sun protection."),
            ("Review", "Judge the response", "Further treatment is planned only after healing and response are assessed."),
        ],
        faqs=[
            ("Is fractional CO₂ the same as laser toning?", "No. They are different laser approaches used for different indications."),
            ("Can it treat every acne scar?", "No. Scar type changes the strategy and combination treatment may be more appropriate for some patterns."),
            ("Does it have downtime?", "Yes, recovery is expected. The degree and duration vary with the treatment plan."),
        ],
        related_href="/treatments/acne-scar-treatment/",
        related_label="Explore acne scar planning",
    ),
    "chemical-peels": _guide(
        kicker="Chemical peels · skin and pigmentation care · Jammu",
        headline="The peel should match the",
        emphasis="problem and the skin.",
        lede="Chemical peels use selected acids or peeling agents to create controlled exfoliation. The agent, strength and timing depend on the indication, skin sensitivity and pigmentation risk.",
        fallback_image="images/visual-cues/personalised-plan-512.webp",
        meta=[("Use", "selected acne + pigment concerns"), ("Choice", "agent varies by indication"), ("Aftercare", "sun protection matters"), ("Course", "often more than one visit")],
        section_title="There is no single 'best peel'.",
        section_intro="Different peeling agents behave differently, and suitability changes with skin type, current irritation and the condition being treated.",
        principles=[
            ("Indication", "Treat the right target.", "Acne, superficial pigmentation and dullness do not automatically use the same peel."),
            ("Barrier", "Irritated skin changes timing.", "A compromised skin barrier may need to settle before a peel is considered."),
            ("Expectation", "One session is not a promise.", "Improvement may be gradual and maintenance can matter depending on the concern."),
        ],
        assessment=["Primary concern and diagnosis", "Skin sensitivity and current irritation", "History of post-inflammatory pigmentation", "Current skincare and prescription products", "Recent procedures or sun exposure", "Pregnancy or relevant medical considerations"],
        logic_title="Choose the agent after the indication.",
        logic_intro="Peel selection is a clinical decision rather than a fixed menu choice.",
        steps=[
            ("Assess", "Identify the concern", "Confirm whether the target is acne, superficial pigmentation, texture or another issue."),
            ("Prepare", "Review the skin barrier", "Current irritation, skincare and recent procedures can affect timing."),
            ("Treat", "Use a selected peel", "The peel type and exposure are chosen for the individual indication and skin context."),
            ("Maintain", "Protect the result", "Sun protection and an appropriate home routine are important after treatment."),
        ],
        faqs=[
            ("Does a peel always make skin visibly peel?", "Not necessarily. Visible flaking varies with the agent, strength and individual response."),
            ("Can the same peel be used for everyone?", "No. Skin type, sensitivity and indication all matter."),
            ("Is sunscreen important after a peel?", "Yes. Photoprotection is an important part of aftercare."),
        ],
        related_href="/treatments/pigmentation-treatment/",
        related_label="Explore pigmentation care",
    ),
    "q-switched-laser-toning": _guide(
        kicker="Q-switched laser · selected pigment care · Jammu",
        headline="Pigment lasers need a",
        emphasis="specific target.",
        lede="Q-switched laser treatment may be considered for selected pigmentation or tattoo-related indications. Diagnosis, pigment depth, skin tone and recurrence risk matter before treatment is planned.",
        fallback_image="images/visual-cues/complete-care-512.webp",
        meta=[("Target", "selected pigment / tattoo ink"), ("Assessment", "diagnosis first"), ("Skin", "tone affects planning"), ("Course", "sessions vary")],
        section_title="Not every dark patch is a laser problem.",
        section_intro="Melasma, freckles, post-inflammatory pigmentation and tattoo pigment behave differently and should not be treated as one category.",
        principles=[
            ("Diagnosis", "Name the pigment pattern first.", "The cause and depth of pigmentation influence whether a laser belongs in the plan."),
            ("Melasma", "Recurrence is part of the conversation.", "Melasma is chronic and can relapse, so laser treatment is selective and maintenance still matters."),
            ("Safety", "Skin tone changes settings.", "Treatment planning accounts for the risk of post-inflammatory pigmentation and unwanted lightening or darkening."),
        ],
        assessment=["Pigmentation diagnosis", "Skin tone and tanning", "Depth and distribution of pigment", "History of melasma or recurrent pigmentation", "Recent sun exposure", "Previous laser response or complications"],
        logic_title="Treat only when the pigment pattern fits.",
        logic_intro="Laser choice follows diagnosis; it does not replace it.",
        steps=[
            ("Identify", "Define the pigment", "Freckles, post-inflammatory marks, melasma and tattoo ink need different thinking."),
            ("Select", "Decide whether laser belongs", "Some pigment concerns are managed primarily with photoprotection and medical treatment rather than laser."),
            ("Treat", "Use selected parameters", "Settings are chosen around skin tone, pigment target and treatment area."),
            ("Review", "Watch response and recurrence", "The plan may need adjustment if pigmentation changes or returns."),
        ],
        faqs=[
            ("Is laser toning a permanent cure for melasma?", "No. Melasma is a chronic relapsing condition and maintenance remains important."),
            ("Can Q-switched laser treat tattoos?", "Q-switched laser technology can be used for selected tattoo pigments, but tattoo colour and depth affect response."),
            ("Does every pigmentation concern need laser?", "No. Many pigmentation problems are managed with photoprotection, topical treatment or other approaches."),
        ],
        related_href="/treatments/pigmentation-treatment/",
        related_label="Explore pigmentation care",
    ),
    "prp-gfc-hair-treatment": _guide(
        kicker="PRP & GFC hair treatment · Jammu",
        headline="Growth-factor procedures make sense after the",
        emphasis="hair-loss pattern is clear.",
        lede="PRP and GFC are supportive procedures used in selected hair-loss plans. They do not replace diagnosis, medical treatment or donor planning when another condition is causing hair loss.",
        fallback_image="images/visual-cues/hair-scalp-care-512.webp",
        meta=[("Use", "selected non-scarring hair loss"), ("Context", "diagnosis first"), ("Course", "response varies"), ("Plan", "often combined with medical care")],
        section_title="A procedure cannot diagnose hair loss.",
        section_intro="Pattern hair loss, alopecia areata, telogen shedding, scarring disease and nutritional or medical causes do not share one treatment pathway.",
        principles=[
            ("Pattern", "Know what type of hair loss it is.", "Clinical history and scalp examination come before deciding whether a growth-factor procedure is useful."),
            ("Cause", "Correct reversible contributors.", "When relevant, nutritional, medical or medication-related factors may need attention."),
            ("Expectation", "Supportive, not magical.", "Response varies and these procedures are commonly used as part of a broader plan rather than as a guaranteed standalone solution."),
        ],
        assessment=["Pattern and duration of hair loss", "Scalp examination", "Family history and age", "Recent illness, stress, weight change or medicines", "Signs suggesting scarring or alopecia areata", "Relevant laboratory evaluation when clinically indicated"],
        logic_title="Treat the cause, then choose supportive procedures.",
        logic_intro="PRP or GFC may fit after the diagnosis and priorities are clear.",
        steps=[
            ("Diagnose", "Identify the hair-loss pattern", "The treatment route differs for pattern loss, diffuse shedding, alopecia areata and scarring disease."),
            ("Correct", "Address contributing factors", "Medical, nutritional or scalp issues are managed when relevant."),
            ("Support", "Add a procedure when appropriate", "PRP or GFC may be considered as an adjunct in selected patients."),
            ("Review", "Track density and shedding", "Follow-up helps decide whether the plan is working or needs adjustment."),
        ],
        faqs=[
            ("Are PRP and GFC the same thing?", "They are related growth-factor-based approaches but are prepared differently. Choice depends on the clinician's treatment plan."),
            ("Do they work for every type of hair loss?", "No. The underlying diagnosis matters."),
            ("Will I need medical treatment too?", "Many hair-loss plans combine medical management, lifestyle or nutritional correction and procedures when appropriate."),
        ],
        related_href="/treatments/hair-fall-treatment/",
        related_label="Explore hair fall assessment",
    ),
    "laser-tattoo-removal": _guide(
        kicker="Laser tattoo removal · Jammu",
        headline="Tattoo removal is shaped by the",
        emphasis="ink, not just the tattoo size.",
        lede="Laser tattoo removal usually requires multiple sessions. Ink colour, depth, density, tattoo age, skin tone and previous treatment all affect the plan and response.",
        fallback_image="images/visual-cues/complete-care-512.webp",
        meta=[("Sessions", "usually multiple"), ("Colour", "ink colour matters"), ("Skin", "tone affects planning"), ("Outcome", "complete clearance is not guaranteed")],
        section_title="Every tattoo behaves differently.",
        section_intro="Professional and amateur tattoos, different colours and layered cover-ups can respond at different rates.",
        principles=[
            ("Ink", "Colour changes response.", "Dark inks often behave differently from green, blue, red or mixed pigments."),
            ("Depth", "Professional ink may be denser.", "Tattoo depth and density influence the number of sessions and the amount of fading possible."),
            ("Safety", "Healing matters between sessions.", "Adequate spacing and aftercare help the skin recover before further treatment."),
        ],
        assessment=["Tattoo colours", "Professional, amateur or cosmetic tattoo", "Tattoo age and density", "Skin tone and tendency to scar or pigment", "Previous laser treatment", "Location and size"],
        logic_title="Remove ink gradually, not aggressively.",
        logic_intro="Treatment is staged because the body needs time to clear fragmented pigment and the skin needs time to recover.",
        steps=[
            ("Assess", "Map the tattoo", "Ink colours, density, depth and skin type are reviewed before treatment."),
            ("Treat", "Target selected pigment", "Laser choice and settings are selected for the ink and skin context."),
            ("Heal", "Allow recovery", "The treated area needs aftercare and adequate time before reassessment."),
            ("Repeat", "Plan the next session from response", "Fading is reassessed and the next session is adjusted accordingly."),
        ],
        faqs=[
            ("Can a tattoo be removed in one session?", "Usually not. Multiple sessions are commonly required."),
            ("Does tattoo colour affect removal?", "Yes. Different pigments absorb laser wavelengths differently."),
            ("Does laser tattoo removal always cause a scar?", "Scarring is not inevitable, but every procedure has risks and individual healing varies."),
        ],
        related_href="/treatments/q-switched-laser-toning/",
        related_label="Explore Q-switched laser",
    ),
    "eczema-atopic-dermatitis-treatment": _guide(
        kicker="Eczema & atopic dermatitis · medical dermatology · Jammu",
        headline="Control the inflammation, protect the",
        emphasis="skin barrier.",
        lede="Eczema is an inflammatory skin condition that can cause itching, dryness, redness and recurrent flares. Management depends on age, body area, severity, triggers and whether infection is present.",
        fallback_image="images/visual-cues/clinical-skin-care-512.webp",
        meta=[("Pattern", "itch + inflammation"), ("Barrier", "dryness matters"), ("Triggers", "vary by patient"), ("Course", "flares may recur")],
        section_title="Eczema care is more than stopping the itch.",
        section_intro="Skin-barrier care, trigger reduction and anti-inflammatory treatment are often coordinated over time.",
        principles=[
            ("Barrier", "Moisturising is foundational.", "Regular barrier support can reduce dryness and improve tolerance of treatment."),
            ("Inflammation", "Flares need appropriate treatment.", "The medication plan depends on severity, body site and age."),
            ("Triggers", "Irritants are individual.", "Heat, sweating, soaps, fragrances, fabrics or allergens may worsen symptoms in some people."),
        ],
        assessment=["Distribution and severity", "Age and duration", "Possible irritants or allergens", "Signs of secondary infection", "Previous medicines and steroid use", "Sleep disturbance or impact on daily life"],
        logic_title="Build a flare plan and a maintenance plan.",
        logic_intro="Good eczema management often changes between active flares and quieter periods.",
        steps=[
            ("Assess", "Confirm the pattern", "Other rashes can mimic eczema, so diagnosis matters."),
            ("Repair", "Support the barrier", "Gentle cleansing and regular moisturising are commonly part of care."),
            ("Control", "Treat active inflammation", "Prescription treatment is selected for severity, age and body site when needed."),
            ("Maintain", "Reduce repeated flares", "Trigger management and maintenance treatment may be discussed for recurrent disease."),
        ],
        faqs=[
            ("Is eczema contagious?", "No. Atopic dermatitis itself is not contagious."),
            ("Can steroid creams be used safely?", "Topical steroids are commonly used when appropriately selected for strength, body site and duration. They should be used as directed by a clinician."),
            ("Why does eczema keep coming back?", "Eczema is often chronic and relapsing. Barrier dysfunction, triggers and inflammation can all contribute to recurrence."),
        ],
        related_href="/treatments/skin-allergy-treatment/",
        related_label="Explore allergy and rash care",
    ),
    "psoriasis-treatment": _guide(
        kicker="Psoriasis · medical dermatology · Jammu",
        headline="Psoriasis needs long-term",
        emphasis="control, not quick fixes.",
        lede="Psoriasis is a chronic inflammatory condition that can affect skin, scalp and nails. Treatment depends on severity, body sites, joint symptoms, medical history and impact on daily life.",
        fallback_image="images/visual-cues/clinical-skin-care-512.webp",
        meta=[("Course", "chronic + relapsing"), ("Sites", "skin, scalp, nails"), ("Joints", "symptoms matter"), ("Plan", "severity guides treatment")],
        section_title="Severity is more than body-surface area.",
        section_intro="Small areas can still be significant when they affect the face, genitals, hands, feet, scalp or nails, or when symptoms strongly affect quality of life.",
        principles=[
            ("Pattern", "Confirm the diagnosis.", "Psoriasis can resemble eczema, fungal disease and other inflammatory conditions."),
            ("Joints", "Ask about pain and stiffness.", "Joint symptoms may need further assessment because psoriatic arthritis can occur in some patients."),
            ("Long term", "Maintenance matters.", "Treatment is selected to control disease while balancing safety and practicality over time."),
        ],
        assessment=["Distribution and body sites", "Severity and symptom burden", "Nail changes", "Joint pain, swelling or morning stiffness", "Current medicines and medical history", "Previous treatment response"],
        logic_title="Match treatment intensity to disease burden.",
        logic_intro="Topical, light-based or systemic treatment decisions depend on the individual clinical picture.",
        steps=[
            ("Confirm", "Establish the diagnosis", "Clinical pattern and examination guide treatment selection."),
            ("Measure", "Assess disease burden", "Body sites, symptoms, nails and quality-of-life impact all matter."),
            ("Treat", "Choose an appropriate level of therapy", "Treatment can range from topical care to broader medical treatment depending on severity."),
            ("Monitor", "Review control and safety", "Long-term treatment is adjusted according to response, tolerability and medical context."),
        ],
        faqs=[
            ("Is psoriasis contagious?", "No. Psoriasis is not contagious."),
            ("Can psoriasis affect the joints?", "Yes. Some people with psoriasis develop inflammatory joint symptoms and should mention pain, swelling or prolonged morning stiffness."),
            ("Can psoriasis be permanently cured?", "Psoriasis is generally considered a chronic condition. Treatment aims to control disease and reduce flares."),
        ],
        related_href="/conditions/",
        related_label="Browse medical skin concerns",
    ),
    "urticaria-hives-treatment": _guide(
        kicker="Urticaria / hives · medical dermatology · Jammu",
        headline="Hives are defined by how the",
        emphasis="rash behaves.",
        lede="Urticaria causes itchy raised wheals that typically move or fade and can recur. The duration, triggers, swelling and associated symptoms help guide evaluation.",
        fallback_image="images/visual-cues/clinical-skin-care-512.webp",
        meta=[("Lesion", "raised itchy wheals"), ("Timing", "individual spots usually fade"), ("Swelling", "angioedema may occur"), ("Course", "acute or chronic")],
        section_title="The timeline is clinically useful.",
        section_intro="Short-lived hives after an identifiable trigger are different from recurrent symptoms lasting weeks without one obvious cause.",
        principles=[
            ("Duration", "Acute and chronic differ.", "The overall duration of symptoms changes how urticaria is evaluated."),
            ("Swelling", "Angioedema matters.", "Lip, eyelid or other swelling can accompany urticaria and should be discussed."),
            ("Triggers", "Not every case is an allergy.", "Foods and medicines can trigger hives, but chronic urticaria often does not have one simple external allergen."),
        ],
        assessment=["How long individual wheals last", "Total duration of the problem", "Angioedema or swelling", "Medication and infection history", "Physical triggers such as pressure, heat or cold", "Any breathing difficulty or systemic symptoms"],
        logic_title="Use the history to separate patterns.",
        logic_intro="The rash timeline often guides whether further investigation is useful.",
        steps=[
            ("Describe", "Confirm the wheal pattern", "Photos can help when the rash is absent during consultation."),
            ("Timeline", "Classify by duration", "Acute and chronic urticaria follow different evaluation pathways."),
            ("Review", "Look for relevant triggers", "Medicines, infections and physical triggers are considered when clinically relevant."),
            ("Control", "Use a symptom-control plan", "Treatment is selected according to severity, recurrence and medical history."),
        ],
        faqs=[
            ("Are chronic hives always caused by food allergy?", "No. Chronic urticaria often does not have one identifiable food trigger."),
            ("Can hives move around the body?", "Yes. Individual wheals can fade in one place and appear elsewhere."),
            ("When is hives an emergency?", "Hives with breathing difficulty, faintness, throat tightness or rapidly progressive swelling needs urgent emergency assessment."),
        ],
        related_href="/treatments/skin-allergy-treatment/",
        related_label="Explore skin allergy care",
    ),
    "alopecia-areata-treatment": _guide(
        kicker="Alopecia areata · hair and scalp · Jammu",
        headline="Smooth patches need the",
        emphasis="right diagnosis.",
        lede="Alopecia areata is an autoimmune form of hair loss that can cause well-defined smooth patches and may affect scalp, beard, eyebrows or other areas.",
        fallback_image="images/visual-cues/hair-scalp-care-512.webp",
        meta=[("Pattern", "smooth patchy loss"), ("Cause", "autoimmune"), ("Sites", "scalp or body hair"), ("Course", "variable")],
        section_title="Patchy hair loss has look-alikes.",
        section_intro="Fungal infection, hair pulling, scarring disease and other causes can resemble patchy loss, so examination matters.",
        principles=[
            ("Scalp", "Surface clues matter.", "Scaling, broken hairs, redness or scarring can point away from classic alopecia areata."),
            ("Extent", "Amount of involvement changes planning.", "A small patch and extensive scalp or eyebrow involvement may need different treatment discussions."),
            ("Course", "Regrowth can be unpredictable.", "The condition can improve, recur or extend, so follow-up is useful."),
        ],
        assessment=["Number and size of patches", "Scalp surface and broken hairs", "Eyebrow, eyelash or beard involvement", "Nail changes", "Personal or family autoimmune history", "Duration and rate of progression"],
        logic_title="Confirm the pattern before treating it.",
        logic_intro="Treatment choice depends on age, site, extent, duration and progression.",
        steps=[
            ("Examine", "Confirm non-scarring patchy loss", "Scalp and hair examination help distinguish alopecia areata from infection or scarring disease."),
            ("Extent", "Assess how much is involved", "The number, size and location of patches guide treatment choices."),
            ("Treat", "Select therapy for the pattern", "Management varies with age, site and extent rather than following one universal protocol."),
            ("Review", "Track regrowth and new patches", "Follow-up helps identify response, recurrence or progression."),
        ],
        faqs=[
            ("Is alopecia areata contagious?", "No. Alopecia areata is not contagious."),
            ("Can hair regrow?", "Regrowth can occur, but the course varies and recurrence is possible."),
            ("Is every round patch alopecia areata?", "No. Fungal infection and other causes can mimic patchy hair loss."),
        ],
        related_href="/treatments/hair-fall-treatment/",
        related_label="Explore hair-loss assessment",
    ),
    "seborrheic-dermatitis-dandruff": _guide(
        kicker="Dandruff & seborrhoeic dermatitis · scalp care · Jammu",
        headline="Recurring flakes usually need a",
        emphasis="maintenance plan.",
        lede="Seborrhoeic dermatitis can cause recurrent scalp flaking, itch and redness and may also affect the eyebrows, sides of the nose, ears or beard area.",
        fallback_image="images/visual-cues/hair-scalp-care-512.webp",
        meta=[("Pattern", "flakes + itch"), ("Course", "often recurrent"), ("Sites", "scalp + oily facial areas"), ("Care", "maintenance matters")],
        section_title="Not every flaky scalp is simple dandruff.",
        section_intro="Psoriasis, fungal infection, contact dermatitis and product irritation can produce similar symptoms.",
        principles=[
            ("Pattern", "Look beyond flakes.", "Redness, thick scale, hair breakage or sharply defined plaques can change the diagnosis."),
            ("Products", "More shampoo is not always better.", "Harsh or frequent product changes can worsen scalp irritation in some people."),
            ("Maintenance", "Recurrence is common.", "A maintenance routine may be needed after symptoms settle."),
        ],
        assessment=["Flake pattern and scalp redness", "Itch severity", "Face, ear or beard involvement", "Hair breakage or patchy loss", "Current shampoos and hair products", "History of psoriasis or eczema"],
        logic_title="Separate flare control from maintenance.",
        logic_intro="Treatment often has an active phase and a simpler maintenance phase.",
        steps=[
            ("Identify", "Confirm the scalp pattern", "Scalp examination helps distinguish seborrhoeic dermatitis from its look-alikes."),
            ("Control", "Reduce scale and inflammation", "Medicated cleansing and anti-inflammatory treatment may be selected depending on severity."),
            ("Simplify", "Avoid unnecessary irritation", "A practical hair-care routine can reduce product-related aggravation."),
            ("Maintain", "Prevent frequent recurrence", "Maintenance frequency is adjusted to how quickly symptoms return."),
        ],
        faqs=[
            ("Is dandruff caused by poor hygiene?", "No. Seborrhoeic dermatitis is not simply a hygiene problem."),
            ("Can dandruff cause hair fall?", "Significant inflammation and scratching can worsen shedding or breakage, but persistent hair loss deserves its own assessment."),
            ("Why does it keep returning?", "Seborrhoeic dermatitis is often recurrent, so maintenance care may be needed."),
        ],
        related_href="/treatments/hair-fall-treatment/",
        related_label="Explore hair and scalp care",
    ),
    "vitiligo-treatment": _guide(
        kicker="Vitiligo · pigment loss · Jammu",
        headline="White patches need the",
        emphasis="right diagnosis first.",
        lede="Vitiligo causes loss of pigment and can appear as well-defined white patches. Other conditions can also cause lighter skin, so examination is important before treatment is planned.",
        fallback_image="images/visual-cues/clinical-skin-care-512.webp",
        meta=[("Change", "loss of pigment"), ("Pattern", "distribution matters"), ("Activity", "new / spreading vs stable"), ("Course", "response varies")],
        section_title="Not every light patch is vitiligo.",
        section_intro="Fungal infection, post-inflammatory colour change and other disorders can create lighter areas that need different treatment.",
        principles=[
            ("Diagnosis", "Confirm true depigmentation.", "Clinical examination and selected tools can help distinguish vitiligo from lighter but still pigmented skin."),
            ("Activity", "New or spreading patches matter.", "Recent progression can influence treatment priorities."),
            ("Sites", "Body area affects response.", "Face, trunk, hands, feet and hair-bearing areas may behave differently."),
        ],
        assessment=["Distribution and symmetry", "Recent spread or new patches", "Hair colour within patches", "Personal or family autoimmune history", "Previous treatment", "Impact on confidence and daily life"],
        logic_title="Separate diagnosis, activity and repigmentation goals.",
        logic_intro="Treatment planning changes when disease is active compared with stable disease.",
        steps=[
            ("Confirm", "Establish the diagnosis", "Other causes of lighter skin are excluded before vitiligo treatment is planned."),
            ("Activity", "Assess whether it is spreading", "Recent new patches or enlargement can influence the first treatment goal."),
            ("Treat", "Choose therapy for site and extent", "Topical, light-based or other approaches may be considered depending on the clinical pattern."),
            ("Review", "Track stability and colour return", "Follow-up helps assess progression and repigmentation over time."),
        ],
        faqs=[
            ("Is vitiligo contagious?", "No. Vitiligo is not contagious."),
            ("Are all white patches vitiligo?", "No. Several conditions can cause lighter or white-looking areas."),
            ("Does every patch respond the same way?", "No. Site, duration, activity and hair involvement can influence response."),
        ],
        related_href="/conditions/",
        related_label="Browse pigmentation concerns",
    ),
    "hifu-treatment": _guide(
        kicker="HIFU · selected skin tightening · Jammu",
        headline="Tightening starts with the",
        emphasis="right anatomy and expectation.",
        lede="HIFU uses focused ultrasound energy at selected tissue depths. Suitability depends on the area being treated, degree of laxity, facial structure and realistic treatment goals.",
        fallback_image="images/visual-cues/personalised-plan-512.webp",
        meta=[("Goal", "selected laxity"), ("Method", "focused ultrasound"), ("Plan", "area-specific"), ("Expectation", "results vary")],
        section_title="HIFU is not a substitute for every lifting concern.",
        section_intro="Skin quality, volume loss and tissue laxity are different problems and may need different approaches.",
        principles=[
            ("Anatomy", "Treat the right layer.", "The treatment area and tissue depth are selected according to anatomy and device indications."),
            ("Goal", "Laxity is not volume loss.", "A face that needs volume support is different from one where tightening is the main concern."),
            ("Expectation", "Non-surgical means limited change.", "Expected improvement should be discussed realistically rather than compared with surgery."),
        ],
        assessment=["Area and degree of laxity", "Skin thickness and facial structure", "Volume loss versus laxity", "Previous fillers, threads or energy procedures", "Medical history and implanted devices when relevant", "Expected degree and timing of improvement"],
        logic_title="Match the technology to the ageing pattern.",
        logic_intro="Aesthetic treatment starts by separating skin quality, laxity, expression lines and volume change.",
        steps=[
            ("Assess", "Define the primary concern", "Determine whether laxity is actually the main issue."),
            ("Map", "Plan treatment zones", "Anatomy and treatment area guide how HIFU is delivered."),
            ("Treat", "Use selected energy settings", "Treatment parameters are chosen for the device, area and individual patient."),
            ("Review", "Allow time before judging", "The treatment response evolves over time and should be reassessed before adding more procedures."),
        ],
        faqs=[
            ("Is HIFU the same as a facelift?", "No. HIFU is a non-surgical energy-based treatment and should not be described as equivalent to surgery."),
            ("Is HIFU suitable for everyone?", "No. Suitability depends on anatomy, laxity, medical history and treatment goals."),
            ("Can HIFU fix volume loss?", "HIFU primarily targets selected laxity concerns; volume loss is a different problem."),
        ],
        related_href="/treatments/botulinum-toxin-dermal-fillers/",
        related_label="Explore aesthetic assessment",
    ),
    "hydrafacial-medifacial": _guide(
        kicker="Hydrafacial & medifacial · skin-quality care · Jammu",
        headline="A facial should support the",
        emphasis="skin, not irritate it.",
        lede="Medifacial-style treatments may be used for hydration, cleansing and skin-quality goals in selected patients. Active acne, sensitive skin and medical skin conditions can change what is appropriate.",
        fallback_image="images/visual-cues/personalised-plan-512.webp",
        meta=[("Goal", "hydration + skin quality"), ("Plan", "skin-type specific"), ("Limit", "not a medical cure"), ("Care", "avoid over-treatment")],
        section_title="Skin quality and skin disease are different jobs.",
        section_intro="A facial can support cosmetic skin-quality goals, but it does not replace medical treatment for acne, rosacea, eczema or pigmentation disorders.",
        principles=[
            ("Barrier", "Sensitive skin needs restraint.", "Irritation, active dermatitis or recent procedures may change timing or product choice."),
            ("Acne", "Do not confuse cleansing with acne treatment.", "Active inflammatory acne may need medical management rather than repeated cosmetic facials."),
            ("Expectation", "Think maintenance, not transformation.", "Hydration and temporary glow are different from treating an underlying dermatological condition."),
        ],
        assessment=["Primary goal", "Skin sensitivity", "Active acne or inflammatory skin disease", "Recent peels, lasers or retinoid use", "Product allergies or irritation history", "Upcoming events and downtime tolerance"],
        logic_title="Keep cosmetic skin care compatible with medical care.",
        logic_intro="The simplest useful treatment is often better than stacking multiple procedures.",
        steps=[
            ("Goal", "Define what you want to improve", "Hydration, congestion and general skin quality are different from treating disease."),
            ("Screen", "Check for active irritation", "Inflammation or barrier damage may mean postponing or simplifying the treatment."),
            ("Treat", "Use a selected protocol", "Products and steps are chosen for the individual skin context."),
            ("Maintain", "Support the result at home", "A consistent routine and sun protection matter more than frequent aggressive procedures."),
        ],
        faqs=[
            ("Can a medifacial cure acne?", "No. Cosmetic facials do not replace diagnosis and medical acne treatment."),
            ("Is stronger exfoliation always better?", "No. Over-exfoliation can irritate the skin barrier."),
            ("Can I combine it with other procedures?", "Timing depends on the other procedure and your skin condition, so combinations should be planned rather than stacked automatically."),
        ],
        related_href="/treatments/chemical-peels/",
        related_label="Explore chemical peels",
    ),
    "wart-mole-skin-tag-removal": _guide(
        kicker="Warts, moles & skin tags · minor procedures · Jammu",
        headline="Identify the lesion before you",
        emphasis="remove it.",
        lede="Warts, skin tags, moles and other growths can look similar to patients but are not the same condition. Examination comes before choosing a removal method.",
        fallback_image="images/visual-cues/dermatologist-diagnosis-512.webp",
        meta=[("First", "identify the lesion"), ("Method", "depends on diagnosis"), ("Reason", "symptoms / irritation / cosmetic"), ("Safety", "changing lesions need assessment")],
        section_title="Removal is not the first diagnostic step.",
        section_intro="A lesion that is changing, bleeding, painful or clinically uncertain should be assessed rather than treated as a routine cosmetic growth.",
        principles=[
            ("Diagnosis", "Wart, tag and mole are different.", "Each has different biology and different removal considerations."),
            ("Change", "New or changing lesions deserve attention.", "Rapid change, bleeding or unusual appearance may change whether removal, biopsy or observation is appropriate."),
            ("Scar", "Every procedure heals.", "Location, lesion size and individual healing tendency affect the expected mark or scar."),
        ],
        assessment=["Clinical diagnosis", "Recent change in size, colour or shape", "Bleeding, pain or recurrent irritation", "Body site", "History of scarring or keloids", "Whether tissue needs histopathology"],
        logic_title="Choose the procedure after the diagnosis.",
        logic_intro="Cautery, cryotherapy, excision or other techniques are selected for the lesion rather than used interchangeably.",
        steps=[
            ("Identify", "Confirm what the growth is", "Clinical assessment comes before removal."),
            ("Safety", "Check for warning features", "Changing or uncertain lesions may require a different pathway, including biopsy."),
            ("Remove", "Select the appropriate technique", "Method depends on diagnosis, size, site and cosmetic considerations."),
            ("Aftercare", "Plan healing and review", "Wound care and follow-up depend on the procedure performed."),
        ],
        faqs=[
            ("Can every mole be removed cosmetically?", "No. Some lesions need diagnostic assessment or biopsy considerations before cosmetic removal is discussed."),
            ("Do all removal methods leave no mark?", "No. Any procedure can leave a temporary or permanent mark, and healing varies by person and body site."),
            ("Are warts and skin tags the same?", "No. Warts are viral growths; skin tags are benign soft growths and follow a different treatment approach."),
        ],
        related_href="/treatments/skin-biopsy/",
        related_label="Explore skin biopsy",
    ),
}


@register.simple_tag
def editorial_v37_template_for(page):
    """Return a v37 include path for an explicitly migrated or data-driven page."""
    slug = getattr(page, "slug", "") or ""
    if slug in EDITORIAL_V37_TEMPLATES:
        return EDITORIAL_V37_TEMPLATES[slug]
    if slug in EDITORIAL_V37_GUIDES:
        return "home/editorial_v37/treatments/clinical-guide.html"
    return ""


@register.simple_tag
def editorial_v37_guide_for(page):
    """Return structured copy for a data-driven clinical guide page."""
    slug = getattr(page, "slug", "") or ""
    return EDITORIAL_V37_GUIDES.get(slug, {})



@register.simple_tag
def verified_local_area_pages(limit=8):
    """Return only locality pages explicitly activated for indexing."""
    from home.models import ContentIndexPage, StandardPage

    areas = ContentIndexPage.objects.live().public().filter(slug="areas").first()
    if areas is None:
        return []
    links = StandardPage.objects.live().public().child_of(areas).filter(noindex=False)
    if getattr(settings, "HOLD_PUBLIC_AREA_ROUTES", False) and is_held_public_area_page(areas):
        links = links.exclude(slug__in=HELD_PUBLIC_AREA_SLUGS)
    return list(links.order_by("title")[:limit])
