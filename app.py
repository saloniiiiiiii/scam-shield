import html
from urllib.parse import quote
import streamlit as st
from detector import check_message
from features import highlight, detect_scam_type

st.set_page_config(page_title="Scam Shield", page_icon="🛡️", layout="centered")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&display=swap');

    .stApp, .stApp button, .stApp textarea, .stApp p, .stApp h1, .stApp h2, .stApp h3 {
        font-family: 'Space Grotesk', sans-serif;
    }
    #MainMenu, footer, header {visibility: hidden;}
    .block-container {padding-top: 1.5rem; max-width: 680px;}

    .tape {
        height: 14px; border-radius: 8px; margin-bottom: 22px;
        background: repeating-linear-gradient(45deg, #FF8A3D 0 14px, #15121E 14px 28px);
    }
    .hero h1 {font-size: 3rem; font-weight: 700; margin: 0; letter-spacing: -1px; color: #F5F0E6;}
    .hero h1 span {color: #FF8A3D;}
    .hero p {color: #A9A0C0; font-size: 1.1rem; margin: 6px 0 26px 0;}

    .stButton > button {
        border-radius: 14px; border: 1px solid #3A3052; background: #221C33; color: #F5F0E6;
    }
    .stButton > button:hover {border-color: #FF8A3D; color: #FF8A3D;}
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"] {
        background: #FF8A3D; color: #15121E; font-weight: 700; border: none; padding: 0.7rem 1rem;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover {
        background: #FFA566; color: #15121E;
    }
    .stTextArea textarea {border-radius: 14px; border: 1px solid #3A3052;}

    .result {
        border-radius: 20px; padding: 22px 24px; margin-top: 18px;
        background: #221C33; border: 2px solid var(--c);
        box-shadow: 0 0 36px -10px var(--c);
    }
    .result .emoji {font-size: 2.6rem; line-height: 1;}
    .result .title {font-size: 1.7rem; font-weight: 700; color: var(--c); margin: 6px 0 2px 0;}
    .result .sub {color: #D8D2E8; margin: 0 0 16px 0;}
    .result .score {display: flex; justify-content: space-between; color: #A9A0C0; font-size: 0.9rem; margin-bottom: 6px;}
    .result .bar {height: 10px; border-radius: 6px; background: #15121E; overflow: hidden;}
    .result .fill {height: 100%; border-radius: 6px; background: var(--c);}
    .result h4 {margin: 18px 0 6px 0; color: #F5F0E6;}
    .result ul {margin: 0; padding-left: 1.2rem; color: #D8D2E8;}

    .card {
        margin-top: 14px; padding: 16px 18px; border-radius: 16px;
        background: #1B1628; border: 1px solid #3A3052; color: #D8D2E8;
    }
    .card .label {font-size: 0.75rem; letter-spacing: 1px; text-transform: uppercase; color: #A9A0C0;}
    .card h3 {margin: 4px 0 6px 0; color: #F5F0E6; font-size: 1.25rem;}
    .card p {margin: 0; line-height: 1.5;}
    .msgbox {margin-top: 10px; line-height: 1.8; word-break: break-word;}
    .legend {margin-top: 12px; font-size: 0.85rem; color: #A9A0C0;}

    mark {padding: 1px 5px; border-radius: 6px; color: #15121E; font-weight: 500;}
    .hl-link {background: #FF5C7A;}
    .hl-secret {background: #FF8A3D;}
    .hl-urgent {background: #FFD166;}
    .hl-money {background: #B69CFF;}

    .tip {
        margin-top: 14px; padding: 14px 16px; border-radius: 14px;
        background: #1B1628; border: 1px dashed #3A3052; color: #A9A0C0; font-size: 0.95rem;
    }
    </style>

    <div class="tape"></div>
    <div class="hero">
        <h1>Scam <span>Shield</span></h1>
        <p>Got a weird message? Paste it here and let's sniff it out.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

EXAMPLES = {
    "Fake KYC": "Dear customer your KYC has expired. Update now at sbi-kyc-update.xyz or your account will be blocked",
    "Job scam": "Earn Rs 3000 daily from home, just 2 hours work. Message on Telegram to join. Registration fee Rs 500",
    "Real bank alert": "Rs 1500 debited from your SBI account ending 3302 on 18 Nov via UPI. If not you, call the number on your card",
}

VERDICTS = {
    "SCAM": {"color": "#FF5C7A", "emoji": "🚨", "title": "Yep, that's a scam.",
             "sub": "Don't click, don't reply and don't share anything."},
    "SUSPICIOUS": {"color": "#FF8A3D", "emoji": "👀", "title": "Hmm, this looks fishy.",
                   "sub": "Don't click anything. Check using the official app or website."},
    "SAFE": {"color": "#5EEAD4", "emoji": "✅", "title": "Looks okay to me.",
             "sub": "No obvious scam signs. Still, never share your OTP or PIN."},
}


def load_example(text):
    st.session_state["msg"] = text


st.caption("Not sure what to try? Tap an example:")
cols = st.columns(len(EXAMPLES))
for col, (name, text) in zip(cols, EXAMPLES.items()):
    col.button(name, on_click=load_example, args=(text,), use_container_width=True)

message = st.text_area("Message to check", key="msg", height=150,
                       placeholder="Paste the message here...")

if st.button("Check message", type="primary", use_container_width=True):
    if not message.strip():
        st.info("Paste a message first, then I'll take a look.")
    else:
        result = check_message(message)
        verdict = result["verdict"]
        v = VERDICTS[verdict]
        pct = round(min(result["score"], 1.0) * 100)

        reasons_html = ""
        if result["link_reasons"]:
            items = "".join(f"<li>{html.escape(r)}</li>" for r in result["link_reasons"])
            reasons_html = f"<h4>Why the links look wrong</h4><ul>{items}</ul>"

        # Main verdict card
        st.markdown(
            f"""
            <div class="result" style="--c: {v['color']};">
                <div class="emoji">{v['emoji']}</div>
                <div class="title">{v['title']}</div>
                <p class="sub">{v['sub']}</p>
                <div class="score"><span>Risk score</span><span>{pct}%</span></div>
                <div class="bar"><div class="fill" style="width: {pct}%;"></div></div>
                {reasons_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if verdict != "SAFE":
            # Feature 2: scam type
            scam_type = detect_scam_type(message)
            if scam_type:
                st.markdown(
                    f"""
                    <div class="card">
                        <div class="label">Looks like this kind of scam</div>
                        <h3>{html.escape(scam_type['name'])}</h3>
                        <p>{html.escape(scam_type['how'])}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Feature 1: highlighter
            st.markdown(
                f"""
                <div class="card">
                    <div class="label">Where the red flags are</div>
                    <div class="msgbox">{highlight(message)}</div>
                    <div class="legend">
                        <mark class="hl-link">link</mark>
                        <mark class="hl-secret">asks for secret info</mark>
                        <mark class="hl-urgent">pressure / urgency</mark>
                        <mark class="hl-money">money</mark>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Feature 4: WhatsApp share
            kind = f" ({scam_type['name']})" if scam_type else ""
            share_text = (f"⚠️ Scam alert! I checked a message on Scam Shield and it looks like a scam{kind}. "
                          "Don't click any links or share your OTP/PIN.")
            st.link_button("📲 Warn family on WhatsApp",
                           "https://wa.me/?text=" + quote(share_text),
                           use_container_width=True)

        st.markdown(
            """
            <div class="tip">
                💡 Banks never ask for your OTP, PIN or password. When unsure, open the
                official app yourself instead of tapping links in messages.
            </div>
            """,
            unsafe_allow_html=True,
        )

# Feature 3: emergency guide (always visible)
st.write("")
with st.expander("🆘 I already clicked a link or paid money. What now?"):
    st.markdown(
        """
**Act fast. The first hour matters most.**

1. **Call 1930**, India's National Cyber Crime Helpline, and report the fraud.
2. **File a complaint** at **cybercrime.gov.in** with screenshots of the message, the number, and your payment details.
3. **Call your bank right away** (use the number on your card, not one from the message). Ask them to block your card, UPI or net banking.
4. **Change your passwords** for banking, email and UPI apps, and log out of all devices.
5. **If you shared an OTP or card details,** tell the bank clearly, so they can stop pending transactions.
6. **Keep the evidence.** Don't delete the message or chat. Take screenshots.
7. **Don't pay anyone** who offers to "recover" your money. That is usually a second scam.
        """
    )

st.divider()
st.caption("This tool gives an estimate, not a guarantee. When in doubt, call your bank "
           "using the number on your card.")