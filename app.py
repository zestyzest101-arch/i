from __future__ import annotations
import os
from datetime import date, timedelta
import streamlit as st
from database.db import (
    init_db, create_user, verify_user, get_user, update_profile,
    create_request, list_requests, update_request_status,
    list_ngos, add_ngo, review_ngo, list_events, add_event, signup_event,
    my_event_signups, save_volunteer_profile, volunteer_profile,
    list_volunteers, volunteer_signup, list_volunteer_signups, update_volunteer_status,
    notifications_for, mark_notifications_read, submit_feedback, list_feedback,
    impact_stats, ensure_admin, add_support_offer, list_support_offers,
    close_support_offer, my_support_offers
)
from services.chatbot import FAQ_QUESTIONS, get_faq_answer

st.set_page_config(page_title="LifeLink | Community Welfare", page_icon="💚", layout="wide")
init_db()
try:
    admin_email = st.secrets.get("ADMIN_EMAIL", os.getenv("ADMIN_EMAIL", ""))
    admin_password = st.secrets.get("ADMIN_PASSWORD", os.getenv("ADMIN_PASSWORD", ""))
    ensure_admin(admin_email, admin_password)
except Exception:
    pass

STATUS_OPTIONS = ["Submitted", "Under review", "Matched", "In progress", "Completed", "Unable to fulfil"]
CATEGORIES = ["Food Assistance", "Education Support", "Healthcare"]
ROLES = ["Community Member", "Volunteer", "NGO / Organisation"]

if "user" not in st.session_state: st.session_state.user = None
if "language" not in st.session_state: st.session_state.language = "English"

def logout():
    st.session_state.user = None
    st.rerun()

def notify_badge():
    if st.session_state.user:
        try: return len(notifications_for(st.session_state.user["id"], unread_only=True))
        except Exception: return 0
    return 0

def header():
    st.title("💚 LifeLink")
    st.caption("Connecting Needs. Empowering Lives.")
    st.markdown("---")

def login_screen():
    st.markdown("<div style='text-align:center;padding:2rem 0 1rem'><div style='font-size:3.4rem'>💚</div><h1>LifeLink</h1><h3>Connecting Needs. Empowering Lives.</h3><p>One community. Many ways to make a difference.</p></div>", unsafe_allow_html=True)
    left, center, right = st.columns([1,1.5,1])
    with center:
        tab1, tab2 = st.tabs(["Log in", "Create account"])
        with tab1:
            with st.form("login"):
                email=st.text_input("Email address")
                password=st.text_input("Password",type="password")
                go=st.form_submit_button("Log in",type="primary",use_container_width=True)
            if go:
                user=verify_user(email,password)
                if user:
                    st.session_state.user=user
                    st.rerun()
                st.error("Login failed. Please check your email and password.")
        with tab2:
            st.caption("Use a unique password. Do not enter sensitive identity or medical information.")
            with st.form("register"):
                name=st.text_input("Full name")
                email=st.text_input("Email address",key="reg_email")
                password=st.text_input("Password (at least 8 characters)",type="password",key="reg_password")
                role=st.selectbox("I am a",ROLES)
                city=st.text_input("City / town",value="Chennai")
                phone=st.text_input("Contact number (optional)")
                go=st.form_submit_button("Create account",type="primary",use_container_width=True)
            if go:
                if not name.strip() or "@" not in email or len(password)<8 or not city.strip():
                    st.error("Please enter a name, valid email, city and password of at least 8 characters.")
                else:
                    try:
                        create_user(name,email,password,role,city,phone)
                        st.success("Account created. You can now log in.")
                    except ValueError as e: st.error(str(e))
    st.markdown("---")
    st.markdown("**LifeLink brings together:** food support · learning resources · healthcare information · volunteers · community organisations")

if not st.session_state.user:
    login_screen()
    st.stop()

user=get_user(st.session_state.user["id"])
st.session_state.user=user
is_admin=user["role"]=="Administrator"
unread=notify_badge()

with st.sidebar:
    st.markdown("# 💚 LifeLink")
    st.caption(f"Welcome, {user['name']}")
    st.caption(user["role"])
    st.selectbox("Language / மொழி",["English","தமிழ்"],key="language")
    st.markdown("---")
    pages=[
      "Overview","Food Assistance","Education Support","Healthcare","Give Support",
      "Volunteer Hub","NGO Directory","Community Events","My Requests",
      "My Activity","Notifications","Community Impact","FAQ Help","Feedback","My Account"
    ]
    if is_admin: pages += ["Admin Console"]
    page=st.radio("Explore LifeLink",pages,label_visibility="collapsed")
    st.markdown("---")
    st.caption(f"🔔 {unread} unread notification(s)")
    st.button("Log out",on_click=logout,use_container_width=True)

header()

if page=="Overview":
    st.subheader(f"Welcome back, {user['name'].split()[0]} 👋")
    st.write("Find support, connect with local organisations, or contribute your time.")
    stats=impact_stats()
    cards=st.columns(4)
    cards[0].metric("Verified NGOs",stats["ngos"])
    cards[1].metric("Community events",stats["events"])
    cards[2].metric("Volunteer profiles",stats["volunteers"])
    cards[3].metric("Requests completed",stats["completed"])
    st.markdown("### What do you need today?")
    options=st.columns(3)
    for col,title,desc,ico in zip(options,CATEGORIES,["Food and essential supplies","Books, materials and learning support","Community health resources"],["🥗","📚","🩺"]):
        with col:
            with st.container(border=True):
                st.markdown(f"## {ico} {title}")
                st.write(desc)
                if st.button("Open",key=f"open_{title}",use_container_width=True):
                    st.session_state.quick_page=title
                    st.rerun()
    if st.session_state.get("quick_page") in CATEGORIES:
        st.info(f"Select **{st.session_state.quick_page}** from the navigation menu to continue.")
    st.markdown("### Quick links")
    a,b,c=st.columns(3)
    with a: st.info("**Need help?** Submit a request and track its progress under My Requests.")
    with b: st.info("**Want to help?** Register your skills in the Volunteer Hub.")
    with c: st.info("**Find local support.** Search the NGO Directory for verified organisations.")
    st.warning("LifeLink is a community coordination platform, not an emergency service. For urgent medical help, contact local emergency services.")

elif page in CATEGORIES:
    st.subheader(page)
    descriptions={
      "Food Assistance":"Request food support or connect with organisations that coordinate food distribution.",
      "Education Support":"Request books, school supplies, learning materials or tutoring support.",
      "Healthcare":"Request help finding community health resources. LifeLink does not provide diagnosis or treatment."
    }
    st.write(descriptions[page])
    with st.form(f"request_{page}"):
        details=st.text_area("What support do you need?",placeholder="Describe the support needed. Please avoid sensitive personal or medical details.",height=120)
        area=st.text_input("Area / locality",value=user.get("city") or "Chennai")
        urgency=st.select_slider("How soon is support needed?",options=["Flexible","Normal","Time-sensitive"],value="Normal")
        consent=st.checkbox("I confirm that the information provided is accurate and does not include unnecessary sensitive data.")
        submit=st.form_submit_button("Submit request",type="primary")
    if submit:
        if not details.strip() or not area.strip() or not consent:
            st.error("Please complete the details and confirmation.")
        else:
            rid=create_request(user["id"],page,details.strip(),area.strip(),urgency)
            st.success(f"Request #{rid} submitted. You can follow its status under My Requests.")
    st.markdown("### Verified organisations that may offer support")
    ngos=list_ngos(verified_only=True,search=page.split()[0])
    if not ngos: ngos=list_ngos(verified_only=True)
    if ngos:
        for n in ngos[:8]:
            with st.container(border=True):
                st.markdown(f"**{n['name']}** · {n['area']}")
                st.write(n["services"])
                if n.get("contact"): st.caption(f"Contact: {n['contact']}")
    else: st.info("No verified organisations are listed yet. You can still submit a request.")

elif page=="Give Support":
    st.subheader("🎁 Give Support")
    st.write("Offer useful items or skills to people in your community. Share only a public contact method you are comfortable making visible.")
    with st.form("support_offer"):
        category=st.selectbox("What would you like to offer?",["Food / groceries","Books / school supplies","Tutoring / learning support","Clothing / essentials","Other community support"])
        title=st.text_input("Offer title",placeholder="e.g. Grade 8 science textbooks")
        details=st.text_area("Describe the offer",placeholder="Mention condition, quantity or any useful details.")
        area=st.text_input("Pickup / service area",value=user.get("city","Chennai"))
        contact=st.text_input("Public contact method",placeholder="An email address or contact number you are comfortable sharing")
        confirm=st.checkbox("I confirm this offer is genuine and safe to share.")
        submit=st.form_submit_button("Publish offer",type="primary")
    if submit:
        if all(x.strip() for x in [title,details,area,contact]) and confirm:
            add_support_offer(user["id"],category,title.strip(),details.strip(),area.strip(),contact.strip())
            st.success("Your offer is now listed.")
            st.rerun()
        else: st.error("Please complete all fields and confirm the offer.")
    st.markdown("### Available community offers")
    search=st.text_input("Search offers",key="offer_search")
    for offer in list_support_offers(search=search):
        with st.container(border=True):
            st.markdown(f"**{offer['title']}**")
            st.caption(f"{offer['category']} · {offer['area']} · Offered by {offer['provider']}")
            st.write(offer["details"])
            st.write(f"Contact: {offer['contact']}")
            if offer["user_id"]==user["id"]:
                if st.button("Mark my offer as no longer available",key=f"close_offer_{offer['id']}"):
                    close_support_offer(offer["id"],user["id"])
                    st.success("Offer closed.")
                    st.rerun()
    mine=my_support_offers(user["id"])
    if mine:
        st.markdown("### Your offers")
        for offer in mine:
            st.write(f"• {offer['title']} — {offer['status']}")

elif page=="Volunteer Hub":
    st.subheader("🤝 Volunteer Hub")
    st.write("Share your skills and availability so community initiatives can find suitable volunteers.")
    existing=volunteer_profile(user["id"])
    with st.form("volunteer_profile"):
        skills=st.text_input("Skills / strengths",value=existing["skills"] if existing else "",placeholder="e.g. tutoring, translation, event support")
        availability=st.selectbox("Availability",["Weekends","Weekday evenings","Weekday mornings","Flexible"],index=["Weekends","Weekday evenings","Weekday mornings","Flexible"].index(existing["availability"]) if existing and existing["availability"] in ["Weekends","Weekday evenings","Weekday mornings","Flexible"] else 0)
        area=st.text_input("Preferred area",value=existing["area"] if existing else user.get("city","Chennai"))
        interests=st.text_input("Areas you want to support",value=existing["interests"] if existing else "Food, education, community events")
        save=st.form_submit_button("Save volunteer profile",type="primary")
    if save:
        if skills.strip() and area.strip():
            save_volunteer_profile(user["id"],skills.strip(),availability,area.strip(),interests.strip())
            st.success("Your volunteer profile has been saved.")
        else: st.error("Please add your skills and preferred area.")
    st.markdown("### Volunteer opportunities")
    opportunities=[
      ("Food distribution support","Help community groups organise and distribute food packages."),
      ("Learning buddy","Support children with reading, homework or basic digital skills."),
      ("Community event helper","Assist with registration, setup and participant guidance."),
      ("Translation and outreach","Help make community information accessible in local languages.")
    ]
    for title,desc in opportunities:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.write(desc)
            with st.form(f"vol_{title}"):
                message=st.text_input("Optional note",key=f"note_{title}")
                if st.form_submit_button("Express interest"):
                    volunteer_signup(user["id"],title,message.strip())
                    st.success("Your interest has been recorded.")
    st.markdown("### My volunteer interests")
    mine=[x for x in list_volunteer_signups() if x["user_id"]==user["id"]]
    if mine:
        for x in mine: st.write(f"• {x['opportunity']} — **{x['status']}**")
    else: st.caption("You have not expressed interest in an opportunity yet.")

elif page=="NGO Directory":
    st.subheader("🏢 Community Organisation Directory")
    st.write("Search organisations and check their verification status before contacting them.")
    search=st.text_input("Search by organisation, service or area")
    ngos=list_ngos(search=search)
    for n in ngos:
        with st.container(border=True):
            st.markdown(f"**{n['name']}**")
            st.write(n["services"])
            st.caption(f"📍 {n['area']} · Status: {n['verification']}")
            if n.get("contact"): st.write(f"Contact: {n['contact']}")
            if n.get("website"): st.write(f"Website: {n['website']}")
    if not ngos: st.info("No matching organisations found.")
    st.markdown("### List your organisation")
    if user["role"]=="NGO / Organisation":
        with st.form("ngo_submit"):
            name=st.text_input("Organisation name")
            services=st.text_area("Services offered")
            area=st.text_input("Operating area",value=user.get("city","Chennai"))
            contact=st.text_input("Public email / phone")
            website=st.text_input("Website (optional)")
            submit=st.form_submit_button("Submit for verification",type="primary")
        if submit:
            if all(x.strip() for x in [name,services,area,contact]):
                add_ngo(name.strip(),services.strip(),area.strip(),contact.strip(),user["id"],website.strip())
                st.success("Submitted for administrator review. It will not be marked verified automatically.")
            else: st.error("Please complete all required fields.")
    else: st.info("Create an NGO / Organisation account to submit an organisation listing.")

elif page=="Community Events":
    st.subheader("📅 Community Events")
    search=st.text_input("Search events by title, description or area")
    events=list_events(search)
    if events:
        for e in events:
            with st.container(border=True):
                st.markdown(f"### {e['title']}")
                st.write(e["description"])
                st.caption(f"📍 {e['area']} · 🗓️ {e['event_date']} · {e['attendees']} registered")
                if e["capacity"]: st.caption(f"Capacity: {e['attendees']} / {e['capacity']}")
                if st.button("Register",key=f"event_{e['id']}"):
                    try: signup_event(e["id"],user["id"]); st.success("You're registered.")
                    except ValueError as ex: st.warning(str(ex))
    else: st.info("No events match your search. Organisations can publish community events.")
    mine=my_event_signups(user["id"])
    if mine:
        st.markdown("### Your registrations")
        for e in mine: st.write(f"• {e['title']} — {e['event_date']}")
    if user["role"] in ["NGO / Organisation","Administrator"]:
        st.markdown("### Publish an event")
        with st.form("event_publish"):
            title=st.text_input("Event title")
            description=st.text_area("Description")
            area=st.text_input("Location / area",value=user.get("city","Chennai"))
            event_date=st.date_input("Date",value=date.today()+timedelta(days=7),min_value=date.today())
            capacity=st.number_input("Participant limit (0 = no limit)",min_value=0,value=0,step=1)
            publish=st.form_submit_button("Publish event",type="primary")
        if publish:
            if title.strip() and description.strip() and area.strip():
                add_event(title.strip(),description.strip(),area.strip(),str(event_date),user["id"],capacity)
                st.success("Event published.")
                st.rerun()
            else: st.error("Please complete the event details.")

elif page=="My Requests":
    st.subheader("📋 My Assistance Requests")
    rows=list_requests(user_id=user["id"])
    if not rows: st.info("You have not submitted any requests yet.")
    for r in rows:
        with st.container(border=True):
            st.markdown(f"**Request #{r['id']} · {r['category']}**")
            st.write(r["details"])
            st.caption(f"📍 {r['area']} · Urgency: {r['urgency']} · Submitted: {r['created_at']}")
            st.progress(1 if r["status"]=="Completed" else 0.65 if r["status"] in ["Matched","In progress"] else 0.3)
            st.write(f"**Status: {r['status']}**")
            if r.get("ngo_name"): st.write(f"Organisation: {r['ngo_name']}")
            if r.get("admin_note"): st.info(f"Update: {r['admin_note']}")

elif page=="My Activity":
    st.subheader("📌 My Community Activity")
    reqs=list_requests(user_id=user["id"])
    signups=my_event_signups(user["id"])
    volunteers=[x for x in list_volunteer_signups() if x["user_id"]==user["id"]]
    a,b,c=st.columns(3)
    a.metric("Assistance requests",len(reqs)); b.metric("Event registrations",len(signups)); c.metric("Volunteer interests",len(volunteers))
    st.markdown("### Recent activity")
    for r in reqs[:5]: st.write(f"Request #{r['id']} — {r['category']} — {r['status']}")
    for e in signups[:5]: st.write(f"Registered for {e['title']} — {e['event_date']}")
    for v in volunteers[:5]: st.write(f"Volunteer interest: {v['opportunity']} — {v['status']}")

elif page=="Notifications":
    st.subheader("🔔 Notifications")
    rows=notifications_for(user["id"])
    if rows:
        if st.button("Mark all as read"): mark_notifications_read(user["id"]); st.rerun()
        for n in rows:
            icon="🔵" if not n["is_read"] else "⚪"
            st.write(f"{icon} {n['message']}")
            st.caption(n["created_at"])
    else: st.info("You're all caught up.")

elif page=="Community Impact":
    st.subheader("🌱 Community Impact Dashboard")
    s=impact_stats()
    cols=st.columns(3)
    cols[0].metric("Registered members",s["users"])
    cols[1].metric("Requests submitted",s["requests"])
    cols[2].metric("Requests completed",s["completed"])
    cols2=st.columns(3)
    cols2[0].metric("Verified organisations",s["ngos"])
    cols2[1].metric("Community events",s["events"])
    cols2[2].metric("Volunteer profiles",s["volunteers"])
    st.caption("Counts reflect activity recorded in this prototype. They are not independently audited impact claims.")

elif page=="FAQ Help":
    st.subheader("💬 LifeLink Help Centre")
    st.write("Choose a question to see a predefined answer. No AI service or API key is used.")
    q=st.selectbox("Select a question",FAQ_QUESTIONS)
    if st.button("Show answer",type="primary"): st.session_state.faq_answer=get_faq_answer(q,st.session_state.language); st.session_state.faq_question=q
    if st.session_state.get("faq_answer"):
        st.markdown(f"**{st.session_state.faq_question}**")
        st.success(st.session_state.faq_answer)
    with st.expander("More about using LifeLink"):
        st.write("Use the sidebar to submit requests, browse organisations, register for events, save a volunteer profile and track your activity.")

elif page=="Feedback":
    st.subheader("📝 Feedback and Report an Issue")
    with st.form("feedback"):
        category=st.selectbox("Feedback type",["Suggestion","Incorrect information","Technical issue","Accessibility","Other"])
        message=st.text_area("Tell us more",placeholder="Please do not include passwords or sensitive personal information.")
        send=st.form_submit_button("Send feedback",type="primary")
    if send:
        if message.strip():
            submit_feedback(user["id"],category,message.strip())
            st.success("Thank you. Your feedback has been recorded.")
        else: st.error("Please enter a message.")

elif page=="My Account":
    st.subheader("👤 My Account")
    with st.form("profile"):
        name=st.text_input("Name",value=user["name"])
        email=st.text_input("Email",value=user["email"],disabled=True)
        city=st.text_input("City / town",value=user.get("city") or "")
        phone=st.text_input("Contact number",value=user.get("phone") or "")
        save=st.form_submit_button("Save profile",type="primary")
    if save:
        if name.strip() and city.strip():
            update_profile(user["id"],name,city,phone)
            st.session_state.user=get_user(user["id"])
            st.success("Profile updated.")
            st.rerun()
        else: st.error("Name and city are required.")
    st.caption(f"Account type: {user['role']} · Member since {user['created_at']}")

elif page=="Admin Console" and is_admin:
    st.subheader("🛡️ Administrator Console")
    st.warning("Only trusted project administrators should have access to this page.")
    tab1,tab2,tab3,tab4=st.tabs(["Assistance requests","NGO verification","Volunteers","Feedback"])
    with tab1:
        rows=list_requests(limit=500)
        if not rows: st.info("No requests submitted.")
        for r in rows:
            with st.container(border=True):
                st.markdown(f"**#{r['id']} · {r['category']} · {r['requester']}**")
                st.write(r["details"])
                st.caption(f"{r['area']} · {r['urgency']} · {r['requester_email']}")
                with st.form(f"admin_req_{r['id']}"):
                    status=st.selectbox("Status",STATUS_OPTIONS,index=STATUS_OPTIONS.index(r["status"]) if r["status"] in STATUS_OPTIONS else 0)
                    note=st.text_input("Private/internal update shown to requester",value=r.get("admin_note") or "")
                    ngo_options=list_ngos(verified_only=True)
                    ngo_labels=["No organisation"]+[f"{n['id']} · {n['name']}" for n in ngo_options]
                    ngo_choice=st.selectbox("Assign verified organisation",ngo_labels)
                    save=st.form_submit_button("Update request")
                if save:
                    ngo_id=int(ngo_choice.split(" · ")[0]) if ngo_choice!="No organisation" else None
                    update_request_status(r["id"],status,note,ngo_id)
                    st.success("Request updated and user notified.")
                    st.rerun()
    with tab2:
        ngos=list_ngos()
        for n in ngos:
            with st.container(border=True):
                st.markdown(f"**{n['name']}** · {n['area']}")
                st.write(n["services"]); st.caption(n["contact"])
                current=n["verification"]
                choice=st.selectbox("Verification",["Pending review","Verified","Rejected"],index=["Pending review","Verified","Rejected"].index(current),key=f"ngo_review_{n['id']}")
                if st.button("Save verification",key=f"ngo_save_{n['id']}"):
                    review_ngo(n["id"],choice); st.success("Verification updated."); st.rerun()
    with tab3:
        for v in list_volunteer_signups():
            with st.container(border=True):
                st.write(f"**{v['name']}** — {v['opportunity']}")
                st.caption(v["email"]); st.write(v["message"])
                status=st.selectbox("Status",["Pending","Contacted","Accepted","Declined"],index=["Pending","Contacted","Accepted","Declined"].index(v["status"]),key=f"volstatus_{v['id']}")
                if st.button("Update volunteer",key=f"volupdate_{v['id']}"):
                    update_volunteer_status(v["id"],status); st.success("Volunteer updated."); st.rerun()
        st.markdown("### Volunteer profiles")
        for v in list_volunteers(): st.write(f"**{v['name']}** · {v['skills']} · {v['availability']} · {v['area']}")
    with tab4:
        for f in list_feedback():
            with st.container(border=True):
                st.write(f"**{f['category']} · {f['name'] or 'Member'}**")
                st.write(f["message"]); st.caption(f["created_at"])
