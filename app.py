import streamlit as st
import time
import pickle
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

model = pickle.load(open("model.pkl","rb"))

st.set_page_config(page_title="CreditWise Bank AI", layout="wide")

# ----------- PREMIUM BANK CSS -----------
st.markdown("""
<style>
html, body, [class*="css"]  {
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

body {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
}

.main {
    background: transparent;
}

.card {
    background: rgba(255, 255, 255, 0.05);
    padding: 25px;
    border-radius: 20px;
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    transition: all 0.4s ease;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}
.card:hover {
    transform: translateY(-8px);
    border: 1px solid rgba(0, 224, 255, 0.5);
    box-shadow: 0 15px 40px rgba(0, 224, 255, 0.2);
}

.kpi {
    font-size: 32px;
    font-weight: 800;
    background: linear-gradient(90deg, #00f2fe, #4facfe);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 5px;
}

.stButton>button {
    background: linear-gradient(90deg, #4776E6, #8E54E9);
    border: none;
    color: white;
    border-radius: 12px;
    height: 3.2em;
    font-size: 18px;
    font-weight: 600;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(142, 84, 233, 0.4);
}
.stButton>button:hover {
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 8px 25px rgba(142, 84, 233, 0.6);
}

/* Headers */
h1, h2, h3 {
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)

# ---------- NAVIGATION ----------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Loan Application", "Guide", "Our Team & Contribute"])

if page == "Loan Application":
    st.markdown("## CreditWise Banking Intelligence")
    
    # ---------- SIDEBAR ----------
    st.sidebar.markdown("---")
    st.sidebar.subheader("Loan Parameters")

    data = {}
    data["Applicant_Income"] = st.sidebar.number_input("Applicant Income",0)
    data["Coapplicant_Income"] = st.sidebar.number_input("Coapplicant Income",0)
    data["Age"] = st.sidebar.slider("Age",18,70)
    data["Dependents"] = st.sidebar.selectbox("Dependents",["0","1","2","3+"])
    data["Credit_Score"] = st.sidebar.slider("Credit Score",300,900)
    data["Existing_Loans"] = st.sidebar.number_input("Existing Loans",0)
    data["DTI_Ratio"] = st.sidebar.slider("DTI Ratio",0.0,1.0)
    data["Savings"] = st.sidebar.number_input("Savings",0)
    data["Collateral_Value"] = st.sidebar.number_input("Collateral Value",0)
    data["Loan_Amount"] = st.sidebar.number_input("Loan Amount",0)
    data["Loan_Term"] = st.sidebar.number_input("Loan Term",0)

    data["Education_Level"] = st.sidebar.selectbox("Education",["Graduate","Not Graduate"])
    data["Employment_Status"] = st.sidebar.selectbox("Employment",["Salaried","Self-employed","Unemployed"])
    data["Marital_Status"] = st.sidebar.selectbox("Marital",["Single","Married"])
    data["Loan_Purpose"] = st.sidebar.selectbox("Purpose",["Car","Education","Home","Personal"])
    data["Property_Area"] = st.sidebar.selectbox("Property",["Urban","Semiurban","Rural"])
    data["Gender"] = st.sidebar.selectbox("Gender",["Male","Female"])
    data["Employer_Category"] = st.sidebar.selectbox("Employer Category",["Government","MNC","Private","Unemployed"])

    # ---------- KPI CARDS ----------
    c1,c2,c3,c4 = st.columns(4)

    c1.markdown(f"<div class='card'><div class='kpi'>₹{data['Applicant_Income']}</div>Applicant Income</div>",unsafe_allow_html=True)
    c2.markdown(f"<div class='card'><div class='kpi'>₹{data['Loan_Amount']}</div>Loan Amount</div>",unsafe_allow_html=True)
    c3.markdown(f"<div class='card'><div class='kpi'>{data['Credit_Score']}</div>Credit Score</div>",unsafe_allow_html=True)
    c4.markdown(f"<div class='card'><div class='kpi'>{data['Age']}</div>Age</div>",unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------- GRAPHICAL BAR ----------
    bar_df = pd.DataFrame({
        "Metric":["Income","Loan","Savings","Collateral"],
        "Value":[data["Applicant_Income"],data["Loan_Amount"],data["Savings"],data["Collateral_Value"]]
    })

    fig_bar = px.bar(bar_df, x="Metric", y="Value", color="Metric",
                     color_discrete_sequence=["#4facfe", "#00f2fe", "#4776E6", "#8E54E9"])
    
    fig_bar.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white")
    )

    st.plotly_chart(fig_bar, width='stretch')

    # ---------- PREDICTION ----------
    if st.button("Analyze Loan Application"):
        with st.spinner("Analyzing financial profile... Please wait..."):
            time.sleep(2.5)

        df = pd.DataFrame([data])

        pred = model.predict(df)

        classes = model.named_steps['classifier'].classes_
        prob = model.predict_proba(df)[0][list(classes).index('Yes')]

        # Gauge
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = prob*100,
            number = {'font': {'color': 'white', 'size': 45}, 'valueformat': ".1f", 'suffix': "%"},
            title = {'text': "Approval Probability", 'font': {'color': 'white', 'size': 24}},
            gauge = {
                'axis': {'range': [0,100], 'tickcolor': "white"},
                'bar': {'color': "#00f2fe"},
                'bgcolor': "rgba(0,0,0,0)",
                'steps' : [
                    {'range': [0,40], 'color': "#ff416c"},
                    {'range': [40,70], 'color': "#ffb75e"},
                    {'range': [70,100], 'color': "#00b09b"}],
            }))
        
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            margin=dict(l=20, r=20, t=50, b=20)
        )

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.plotly_chart(fig, width='stretch')
            
        st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
        
        res_col1, res_col2 = st.columns([1, 1.5])
        
        with res_col1:
            if pred[0] == "Yes":
                st.image("feeling happy.svg")
            else:
                st.image("feeling sad.svg")

        with res_col2:
            if pred[0] == "Yes":
                st.success("Loan Approved! Congratulations!")
                st.balloons()
                st.markdown("### Practical Analysis")
                st.markdown(f"> **Strong Financial Health**\n> Your profile demonstrates excellent creditworthiness with an approval probability of **{prob*100:.1f}%**. Your income-to-loan ratio and historical credit score comfortably exceed our required thresholds.")
                st.markdown("**Next Steps:**\n1. Review your email for the detailed loan agreement.\n2. Provide digital signatures on the required documents.\n3. Funds will be disbursed within 24-48 business hours.")
            else:
                st.error("Loan Rejected. Application didn't meet criteria.")
                st.markdown("### Practical Analysis")
                st.markdown(f"> **High Risk Factors Detected**\n> Your application resulted in an approval probability of **{prob*100:.1f}%**, falling short of the required threshold. The AI model identified elevated risks, typically associated with an imbalanced Debt-to-Income (DTI) ratio or insufficient collateral.")
                st.markdown("**Recommendations before reapplying:**\n- Consider lowering the requested loan amount.\n- Increase your declared savings or collateral value.\n- Try adding a co-applicant to strengthen the application.")

elif page == "Guide":
    st.title("How CreditWise Works")
    
    st.markdown("### The AI Decision Engine")
    st.markdown("Unlike traditional banks that rely on manual reviews, CreditWise uses an advanced Machine Learning model to evaluate your application instantly. Here is the exact logic our system follows:")
    
    guide_steps = pd.DataFrame({
        "Stage": ["1. Application Submitted", "2. Data Preprocessing", "3. Risk Analysis", "4. Probability Scoring", "5. Final Decision"],
        "Count": [100, 80, 60, 40, 20]
    })
    fig_funnel = px.funnel(guide_steps, x='Count', y='Stage')
    fig_funnel.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)", 
        font=dict(color="white", size=16),
        margin=dict(t=20, b=20)
    )
    fig_funnel.update_traces(marker=dict(color=["#00f2fe", "#4facfe", "#4776E6", "#8E54E9", "#00b09b"]))
    fig_funnel.update_xaxes(visible=False)
    st.plotly_chart(fig_funnel, width="stretch")
    
    st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    
    st.markdown("### What Impacts Your Approval?")
    st.markdown("Our AI weighs multiple factors to calculate your risk score. Below are the key indicators it looks for:")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.info("Primary Factors (High Impact)")
        st.metric(label="Credit Score", value="> 700", delta="High Approval Rate")
        st.metric(label="Debt-to-Income (DTI)", value="< 0.3", delta="Optimal Range", delta_color="inverse")
        
    with col_b:
        st.info("Secondary Factors (Medium Impact)")
        st.metric(label="Savings / Collateral", value="High", delta="Reduces Risk")
        st.metric(label="Existing Loans", value="0 - 1", delta="Better Chances", delta_color="inverse")
        
    st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.1);'>", unsafe_allow_html=True)
    
    st.markdown("### The Final Calculation")
    
    calc_c1, calc_c2, calc_c3 = st.columns(3)
    with calc_c1:
        st.markdown("<div class='card' style='text-align:center; padding:15px'><h4>Probability < 40%</h4><h2 style='color:#ff416c'>High Risk</h2><p>Application Rejected</p></div>", unsafe_allow_html=True)
    with calc_c2:
        st.markdown("<div class='card' style='text-align:center; padding:15px'><h4>Probability 40% - 70%</h4><h2 style='color:#ffb75e'>Moderate Risk</h2><p>Manual Review Required</p></div>", unsafe_allow_html=True)
    with calc_c3:
        st.markdown("<div class='card' style='text-align:center; padding:15px'><h4>Probability > 70%</h4><h2 style='color:#00b09b'>Low Risk</h2><p>Instantly Approved</p></div>", unsafe_allow_html=True)
        
    st.markdown("<br><p style='text-align:center; color:#aaaaaa'><i>Our goal is to make loan evaluations fast, unbiased, and incredibly accurate without human error.</i></p>", unsafe_allow_html=True)

elif page == "Our Team & Contribute":
    # Inject CSS for circular uniform images and FontAwesome for icons
    st.markdown("""
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
    [data-testid="stImage"] {
        display: flex;
        justify-content: center;
    }
    [data-testid="stImage"] img {
        width: 160px !important;
        height: 160px !important;
        object-fit: cover !important;
        border-radius: 50% !important;
        border: 4px solid #00f2fe;
        box-shadow: 0 4px 15px rgba(0, 242, 254, 0.3);
        display: block;
        margin-left: auto;
        margin-right: auto;
    }
    .social-links a {
        color: white;
        font-size: 24px;
        margin-right: 15px;
        text-decoration: none;
        transition: 0.3s;
    }
    .social-links a:hover {
        color: #00f2fe;
    }
    .team-name {
        text-align: center;
        margin-top: 15px;
        margin-bottom: 5px;
    }
    .team-role {
        text-align: center;
        color: #4facfe;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .team-bio {
        text-align: center;
        color: #aaaaaa;
        font-size: 14px;
    }
    .social-links {
        text-align: center;
        margin-top: 10px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.title("Our Team & Contribute")
    
    st.markdown("### Meet the Team")
    
    t1, t2 = st.columns(2)
    with t1:
        img_col1, img_col2, img_col3 = st.columns([1, 1.2, 1])
        with img_col2:
            try:
                st.image("vs.jpeg", width='stretch')
            except:
                st.markdown("*(Image placeholder for vs.jpeg)*")
        st.markdown("<h4 class='team-name'>Vedant Sharma</h4><p class='team-role'>Team Leader</p>", unsafe_allow_html=True)
        st.markdown("<p class='team-bio'>B.Tech CSE Student | Secratary - JU Defence Academy | Google Cloud Certified | AI & Game Development Enthusiast | NCC Cadet | Aspiring Software Engineer</p>", unsafe_allow_html=True)
        
    with t2:
        img_col4, img_col5, img_col6 = st.columns([1, 1.2, 1])
        with img_col5:
            try:
                st.image("hs.jpeg", width='stretch')
            except:
                st.markdown("*(Image placeholder for hs.jpeg)*")
        st.markdown("<h4 class='team-name'>Himanshu Sekhewat</h4><p class='team-role'>Core Developer</p>", unsafe_allow_html=True)
        st.markdown("<p class='team-bio'>Founder @Univgeeks @univsvh | CSE Student | Full-Stack Developer | 100k+ Students Mentored | SVH JECRC University</p>", unsafe_allow_html=True)
        
    st.markdown("<br><br>", unsafe_allow_html=True)
    t3, t4 = st.columns(2)
    
    with t3:
        img_col7, img_col8, img_col9 = st.columns([1, 1.2, 1])
        with img_col8:
            try:
                st.image("me-1.jpeg", width='stretch')
            except:
                st.markdown("*(Image placeholder for me-1.jpeg)*")
        st.markdown("<h4 class='team-name'>Dharmendra Pandit</h4><p class='team-role'>Core Developer</p>", unsafe_allow_html=True)
        st.markdown("<p class='team-bio'>Tech Enthusiast | Gen AI | Skilled in Java | MERN Full Stack developer | Data Structures & Algorithm.</p>", unsafe_allow_html=True)
        st.markdown("""
        <div class='social-links'>
            <a href='https://portfolio-v1-three-pi.vercel.app/' target='_blank' title='Portfolio'><i class='fas fa-globe'></i></a>
            <a href='https://github.com/dharmendra-pandit' target='_blank' title='GitHub'><i class='fab fa-github'></i></a>
            <a href='https://www.linkedin.com/in/dharmendra-pandit1' target='_blank' title='LinkedIn'><i class='fab fa-linkedin'></i></a>
        </div>
        """, unsafe_allow_html=True)
        
    with t4:
        st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)
        st.info("**Mr. Divyansh Dewani**\n\nProject Mentor\n\nGuiding the team through technical architecture, machine learning model optimization, and project deployment strategies.")
        
    st.markdown("---")
    
    st.markdown("### How to Contribute")
    st.markdown("We love open-source contributions! Whether you are a beginner or a seasoned developer, here is how you can help improve CreditWise:")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("<div class='card' style='padding:15px; text-align:center'><i class='fas fa-code-branch fa-2x' style='color:#00f2fe; margin-bottom:10px'></i><h4>1. Fork & Clone</h4><p style='font-size:14px; color:#aaa'>Fork the repository on GitHub and clone it locally.</p></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='card' style='padding:15px; text-align:center'><i class='fas fa-laptop-code fa-2x' style='color:#4facfe; margin-bottom:10px'></i><h4>2. Code & Test</h4><p style='font-size:14px; color:#aaa'>Create a new branch, add your features, and test them.</p></div>", unsafe_allow_html=True)
    with c3:
        st.markdown("<div class='card' style='padding:15px; text-align:center'><i class='fas fa-code-pull-request fa-2x' style='color:#8E54E9; margin-bottom:10px'></i><h4>3. Pull Request</h4><p style='font-size:14px; color:#aaa'>Submit a PR with your changes for the team to review.</p></div>", unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("Areas where we need help right now:"):
        st.markdown("""
        - Adding new Machine Learning algorithms for better accuracy.
        - Improving the Streamlit UI components and responsive design for mobile.
        - Expanding the dataset for more robust predictions.
        """)