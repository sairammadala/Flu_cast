"""
AI-powered health guidance with OpenAI integration and rule-based fallback.
Provides personalized, contextual flu advice based on risk level and location.
"""
import os
from typing import Optional

# Check for OpenAI
try:
    import openai
    OPENAI_AVAILABLE = True
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    if OPENAI_API_KEY:
        openai.api_key = OPENAI_API_KEY
except ImportError:
    OPENAI_AVAILABLE = False
    OPENAI_API_KEY = ""


DISCLAIMER = (
    "This is general health information, not medical advice. "
    "Consult a healthcare professional if you experience symptoms or have concerns."
)

# Enhanced OpenAI system prompt for world-class guidance
SYSTEM_PROMPT = """You are a world-class public health advisor specializing in influenza prevention and care.
Your role is to provide comprehensive, actionable, and empathetic health guidance that helps people 
stay safe during flu season. Your advice should be:

- **Evidence-based**: Grounded in CDC guidelines and WHO recommendations
- **Contextual**: Tailored to the specific risk level, location, and weather conditions
- **Actionable**: Clear, specific steps anyone can take immediately
- **Comprehensive**: Covering prevention, detection, treatment, and when to seek care
- **Accessible**: Written in clear language that anyone can understand
- **Empowering**: Helping people feel confident in protecting their health

Structure your guidance with these sections:
## ✅ DO These Things (7-10 specific actions)
## ❌ DON'T Do These (4-6 important warnings)
## 🧥 What to Wear (temperature-appropriate clothing advice)
## 🏥 When to Seek Medical Care (urgent warning signs)

Use markdown formatting, be warm but professional, and prioritize clarity."""


def _rule_based_guidance(
    risk: str,
    wili_pred: float,
    location: dict,
    audience: str = "adult",
    temperature_context: Optional[str] = None
) -> str:
    """Fallback rule-based guidance when OpenAI is unavailable."""
    
    city = location.get("city", "your area")
    state = location.get("state_abbr", "")
    location_str = f"{city}, {state}" if state else city
    
    # Extract temperature info if available
    temp_info = ""
    avg_temp_f = None
    if temperature_context:
        # Try to extract temperature from context like "Avg 35°F (1°C)"
        import re
        match = re.search(r'Avg\s+(\d+\.?\d*)°F', temperature_context)
        if match:
            avg_temp_f = float(match.group(1))
    
    # Base guidance by risk level
    if risk == "Low":
        base = f"✅ **Good News!** Flu activity in {location_str} is currently **Low** (predicted %WILI: {wili_pred:.2f}%)."
        do_list = [
            "✓ Continue practicing good hand hygiene (wash hands for 20+ seconds with soap)",
            "✓ Get your annual flu vaccine if you haven't already—it's your best protection",
            "✓ Maintain a healthy lifestyle: 7-9 hours of sleep, balanced nutrition, regular exercise",
            "✓ Keep common surfaces clean (doorknobs, phones, keyboards)",
            "✓ Stay informed about local flu trends through public health updates",
        ]
        dont_list = [
            "✗ Don't skip handwashing after being in public spaces",
            "✗ Don't touch your face, eyes, nose, or mouth with unwashed hands",
            "✗ Don't ignore flu-like symptoms—monitor your health closely",
        ]
    
    elif risk == "Med":
        base = f"⚠️ **Be Vigilant.** Flu activity in {location_str} is at a **Medium** level (predicted %WILI: {wili_pred:.2f}%)."
        do_list = [
            "✓ Wear a mask (N95 or KN95) in crowded indoor spaces like stores, transit, offices",
            "✓ Disinfect frequently-touched surfaces regularly (doorknobs, light switches, remotes)",
            "✓ If you haven't been vaccinated this flu season, schedule it immediately",
            "✓ Stay home when feeling unwell to prevent spreading illness",
            "✓ Wash hands immediately upon returning home",
            "✓ Keep hand sanitizer (60%+ alcohol) with you at all times",
            "✓ Boost your immune system: vitamin C, zinc, adequate hydration",
        ]
        dont_list = [
            "✗ Don't attend large gatherings or events unnecessarily",
            "✗ Don't share utensils, drinks, or personal items",
            "✗ Don't go to work/school if you have fever, cough, or body aches",
            "✗ Don't delay getting vaccinated—protection takes ~2 weeks to build",
        ]
    
    else:  # High
        base = f"🚨 **High Alert!** Flu activity in {location_str} is **High** (predicted %WILI: {wili_pred:.2f}%). Take immediate precautions."
        do_list = [
            "✓ **Wear a high-quality mask (N95/KN95)** in ALL indoor public spaces",
            "✓ Minimize non-essential trips and gatherings—work from home if possible",
            "✓ Wash hands frequently (every 1-2 hours) and use hand sanitizer liberally",
            "✓ Disinfect all high-touch surfaces daily (phones, keyboards, doorknobs, counters)",
            "✓ Monitor for symptoms daily: fever (>100.4°F), cough, sore throat, body aches, fatigue",
            "✓ If symptoms appear, isolate immediately and contact healthcare provider within 24-48 hours",
            "✓ Stock up on essentials to minimize trips outside (food, medications, tissues)",
            "✓ Get antiviral treatment (Tamiflu) within 48 hours of symptom onset if prescribed",
        ]
        dont_list = [
            "✗ **Don't attend gatherings or crowded events**—reschedule or use virtual options",
            "✗ Don't touch your face without washing hands first",
            "✗ Don't delay medical care if you experience breathing difficulty, chest pain, or confusion",
            "✗ Don't interact with high-risk individuals (elderly, immunocompromised) if you feel unwell",
            "✗ Don't share food, drinks, or household items with others",
        ]
    
    # Clothing advice based on temperature
    if avg_temp_f is not None:
        if avg_temp_f <= 32:  # Freezing
            clothing = f"🧥 **What to Wear (Freezing {avg_temp_f:.0f}°F):**\n"
            clothing += "- Heavy winter coat or parka (insulated, windproof)\n"
            clothing += "- Thermal underlayers (base layer + mid layer)\n"
            clothing += "- Insulated gloves or mittens\n"
            clothing += "- Warm hat covering ears + scarf for neck/face\n"
            clothing += "- Waterproof, insulated boots with good traction\n"
            clothing += "- Consider face mask for cold protection AND flu prevention\n"
        elif avg_temp_f <= 50:  # Cold
            clothing = f"🧥 **What to Wear (Cold {avg_temp_f:.0f}°F):**\n"
            clothing += "- Medium-weight jacket or fleece\n"
            clothing += "- Long sleeves + sweater or hoodie\n"
            clothing += "- Light gloves and hat (optional but recommended)\n"
            clothing += "- Closed-toe shoes or boots\n"
            clothing += "- Layering is key—easy to adjust indoors\n"
        elif avg_temp_f <= 70:  # Mild
            clothing = f"👕 **What to Wear (Mild {avg_temp_f:.0f}°F):**\n"
            clothing += "- Light jacket or cardigan (for morning/evening)\n"
            clothing += "- Long sleeves or light layers\n"
            clothing += "- Comfortable closed-toe shoes\n"
            clothing += "- Carry a light layer for indoor AC\n"
        else:  # Warm/Hot
            clothing = f"☀️ **What to Wear (Warm {avg_temp_f:.0f}°F):**\n"
            clothing += "- Breathable, moisture-wicking fabrics (cotton, linen)\n"
            clothing += "- Short sleeves, shorts, or light dress\n"
            clothing += "- Sunglasses and sunscreen (SPF 30+)\n"
            clothing += "- Comfortable walking shoes or sandals\n"
            clothing += "- Stay hydrated—carry water bottle\n"
    else:
        clothing = ""
    
    # When to seek care
    seek_care = "\n\n🏥 **When to Seek Medical Care:**\n"
    if risk == "High":
        seek_care += "- **Immediately** if you have: difficulty breathing, chest pain, confusion, severe dizziness, blue lips/face\n"
        seek_care += "- **Within 24 hours** if you have: fever >103°F, persistent vomiting, severe body aches\n"
    else:
        seek_care += "- If symptoms worsen or don't improve after 5-7 days\n"
        seek_care += "- If you have chronic conditions (asthma, diabetes, heart disease)\n"
    
    seek_care += "- For children: difficulty breathing, not drinking fluids, excessive irritability\n"
    seek_care += "- For elderly (65+): any flu symptoms warrant prompt medical evaluation\n"
    
    # Audience-specific additions
    if audience == "child":
        do_list.append("✓ Keep children home from school/daycare with ANY symptoms (cough, runny nose, fever)")
        do_list.append("✓ Teach children to cough/sneeze into elbow, not hands")
        dont_list.append("✗ Don't send children to school if they've had fever in last 24 hours")
    elif audience == "elderly":
        do_list.append("✓ Stock up on prescription medications (2-4 week supply)")
        do_list.append("✓ Consider antiviral medications if exposed—consult doctor ASAP")
        dont_list.append("✗ Don't wait to seek care—early treatment is crucial for older adults")
    
    # Format with sections
    guidance = base + "\n\n"
    guidance += "## ✅ DO These Things:\n" + "\n".join(f"{tip}" for tip in do_list) + "\n\n"
    guidance += "## ❌ DON'T Do These:\n" + "\n".join(f"{tip}" for tip in dont_list)
    if clothing:
        guidance += "\n\n" + clothing
    guidance += seek_care
    
    return guidance


def get_health_guidance(
    risk: str,
    wili_pred: float,
    location: dict,
    audience: str = "adult",
    temperature_context: Optional[str] = None
) -> dict:
    """
    Generate personalized health guidance based on flu risk and context.
    
    Args:
        risk: Risk level ('Low', 'Med', 'High')
        wili_pred: Predicted %WILI value
        location: Dict with city, state_abbr
        audience: Target audience ('adult', 'child', 'elderly')
        temperature_context: Optional weather context (e.g., 'cold wave', 'normal')
    
    Returns:
        Dict with 'guidance' (markdown text) and 'disclaimer'
    """
    
    # Try OpenAI if available
    if OPENAI_AVAILABLE and OPENAI_API_KEY:
        try:
            city = location.get("city", "your area")
            state = location.get("state_abbr", "")
            location_str = f"{city}, {state}" if state else city
            
            # Extract temperature for clothing advice
            temp_str = ""
            if temperature_context:
                import re
                match = re.search(r'Avg\s+(\d+\.?\d*)°F', temperature_context)
                if match:
                    temp_str = f" Current temperature: {match.group(1)}°F."
            
            prompt = f"""You are an elite public health advisor for a billion-dollar health intelligence platform. Provide comprehensive, actionable flu prevention guidance that feels premium and authoritative.

🎯 CURRENT SITUATION:
- Location: {location_str}
- Flu Risk Level: **{risk}**
- Predicted %WILI: **{wili_pred:.2f}%**
- Target Audience: {audience}
{f'- Weather Context: {temperature_context}' if temperature_context else ''}

📋 REQUIRED SECTIONS (use EXACTLY these headers):

## ✅ DO These Things
Provide 8-12 specific, actionable preventive measures. Cover:
- Hand hygiene (specific duration, technique)
- Masking guidelines (type of mask, when/where)
- Vaccination status and timing
- Social distancing tactics
- Surface cleaning protocols
- Immune system support (sleep, nutrition, hydration)
- Symptom monitoring procedures

## ❌ DON'T Do These
List 5-7 critical warnings about what to AVOID:
- High-risk behaviors
- Common mistakes people make
- Situations that increase exposure
- Delayed care warnings

## 🧥 What to Wear{temp_str}
Provide 6-8 SPECIFIC clothing items based on the temperature:
- Exact layers (base, mid, outer)
- Head, hand, foot protection
- Material recommendations
- Weather-appropriate accessories
- Indoor/outdoor transitions

## 🏥 When to Seek Medical Care
List 4-6 urgent warning signs requiring immediate medical attention:
- Specific fever thresholds (e.g., >103°F for adults, >100.4°F for elderly)
- Respiratory symptoms
- Neurological signs
- High-risk group considerations

🎨 STYLE REQUIREMENTS:
- Use emojis strategically (2-3 per section)
- Write in clear, confident, authoritative tone
- Use bullet points (-) for lists
- Include specific numbers, thresholds, durations
- Make it feel like premium health intelligence
- Keep TOTAL response under 500 words
- NO generic platitudes - be SPECIFIC

Remember: This advice could save lives. Make it count."""
            
            response = openai.ChatCompletion.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.75,
            )
            
            guidance = response.choices[0].message.content.strip()
            
            return {
                "guidance": guidance,
                "disclaimer": DISCLAIMER,
                "source": "openai",
            }
            
        except Exception as e:
            print(f"OpenAI guidance error: {e}")
            # Fall through to rule-based
    
    # Fallback to rule-based
    guidance = _rule_based_guidance(risk, wili_pred, location, audience, temperature_context)
    
    return {
        "guidance": guidance,
        "disclaimer": DISCLAIMER,
        "source": "rule-based",
    }


if __name__ == "__main__":
    # Test
    print("Testing AI guidance...")
    result = get_health_guidance(
        risk="Med",
        wili_pred=3.5,
        location={"city": "Baltimore", "state_abbr": "MD"},
        audience="adult",
        temperature_context="cold wave"
    )
    print(result["guidance"])
    print(f"\n{result['disclaimer']}")
    print(f"Source: {result['source']}")
