import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

df = pd.read_csv("user_segments.csv")

############################################################
# SAYFA AYARI
############################################################

st.set_page_config(
    page_title="ikas Dashboard",
    page_icon="ikas.png",
    layout="wide"
)

############################################################
# CUSTOM CSS
############################################################

st.markdown("""
<style>
[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 2rem !important;
}
[data-testid="stMetricLabel"] {
    color: #AAAAAA !important;
}
[data-testid="stMetricDelta"] {
    color: #4F8EF7 !important;
}
div[data-testid="metric-container"] {
    background-color: #1A1D24;
    border: 1px solid #2D2D2D;
    border-radius: 8px;
    padding: 15px;
}
</style>
""", unsafe_allow_html=True)

############################################################
# HEADER
############################################################

col_logo, col_title = st.columns([1, 8])

with col_logo:
    st.image("ikas.png", width=80)

with col_title:
    st.markdown("## AI User Segmentation Dashboard")
    st.markdown("Kullanıcı davranışlarına göre AI destekli segmentasyon ve strateji önerisi")

st.divider()

############################################################
# SEGMENT ÖZETİ
############################################################

st.markdown("### Segment Özeti")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    label="High Value",
    value=len(df[df['segment_name'] == 'High Value']),
    delta="En değerli kullanıcılar"
)
col2.metric(
    label="Growth Potential",
    value=len(df[df['segment_name'] == 'Growth Potential']),
    delta="Upselling adayları"
)
col3.metric(
    label="Churn Risk",
    value=len(df[df['segment_name'] == 'Churn Risk']),
    delta="Kayıp riski",
    delta_color="inverse"
)
col4.metric(
    label="Medium Value",
    value=len(df[df['segment_name'] == 'Medium Value']),
    delta="Orta değer"
)

st.divider()

############################################################
# GRAFİKLER
############################################################

st.markdown("### Segment Analizi")

col_chart1, col_chart2 = st.columns(2)

colors = {
    'High Value': '#2ECC71',
    'Growth Potential': '#3498DB',
    'Churn Risk': '#E74C3C',
    'Medium Value': '#F39C12'
}

segment_counts = df['segment_name'].value_counts()

with col_chart1:
    st.markdown("**Segment Dağılımı**")

    fig, ax = plt.subplots(figsize=(6, 4))
    fig.patch.set_facecolor('#1A1D24')
    ax.set_facecolor('#1A1D24')

    bars = ax.bar(
        segment_counts.index,
        segment_counts.values,
        color=[colors[s] for s in segment_counts.index]
    )

    ax.set_xlabel("Segment", color='white')
    ax.set_ylabel("Kullanıcı Sayısı", color='white')
    ax.tick_params(colors='white')
    ax.spines['bottom'].set_color('#444')
    ax.spines['left'].set_color('#444')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    for bar, val in zip(bars, segment_counts.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            str(val),
            ha='center',
            color='white',
            fontweight='bold'
        )

    plt.xticks(rotation=15, color='white')
    st.pyplot(fig)

with col_chart2:
    st.markdown("**Segment Yüzdeleri**")

    fig2, ax2 = plt.subplots(figsize=(6, 4))
    fig2.patch.set_facecolor('#1A1D24')

    ax2.pie(
        segment_counts.values,
        labels=segment_counts.index,
        colors=[colors[s] for s in segment_counts.index],
        autopct='%1.1f%%',
        textprops={'color': 'white'}
    )

    st.pyplot(fig2)

st.divider()

############################################################
# KULLANICI DETAYI + OPENAI
############################################################

st.markdown("### Kullanıcı Detayı ve AI Strateji Önerisi")

selected_user = st.selectbox(
    "Kullanıcı ID Seç:",
    df['user_id'].tolist()
)

user_data = df[df['user_id'] == selected_user].iloc[0]

segment_colors = {
    'High Value': 'green',
    'Growth Potential': 'blue',
    'Churn Risk': 'red',
    'Medium Value': 'orange'
}

st.markdown(
    f"**Segment:** :{segment_colors[user_data['segment_name']]}[{user_data['segment_name']}]"
)

col1, col2, col3 = st.columns(3)
col1.metric("Engagement Score", user_data['engagement_score'])
col2.metric("Payment Ratio", round(user_data['payment_ratio'], 3))
col3.metric("Days Since Last Activity", user_data['days_since_last_activity'])

col4, col5, col6 = st.columns(3)
col4.metric("High Value", user_data['high_value'])
col5.metric("Churn Risk", user_data['churn_risk'])
col6.metric("Growth Potential", user_data['growth_potential'])

st.markdown("")

if st.button("AI Strateji Önerisi Al", type="primary"):
    with st.spinner("GPT analiz ediyor..."):

        prompt = f"""
        Bir SaaS platformu kullanıcısının profili:
        - Segment: {user_data['segment_name']}
        - Engagement Score: {user_data['engagement_score']}
        - Payment Ratio: {round(user_data['payment_ratio'], 3)}
        - Days Since Last Activity: {user_data['days_since_last_activity']}
        - High Value: {user_data['high_value']}
        - Churn Risk: {user_data['churn_risk']}
        - Growth Potential: {user_data['growth_potential']}

        Bu kullanıcı için satış ve pazarlama stratejisi öner.
        Kısa, net ve uygulanabilir 3 öneri yaz. Türkçe yaz.
        Her öneri ayrı satırda olsun.
        """

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300
        )

        st.success("AI Strateji Önerisi:")
        st.write(response.choices[0].message.content)

st.divider()

############################################################
# TÜM KULLANICILAR
############################################################

st.markdown("### Tüm Kullanıcılar")

segment_filter = st.multiselect(
    "Segmente Göre Filtrele:",
    options=df['segment_name'].unique(),
    default=df['segment_name'].unique()
)

filtered_df = df[df['segment_name'].isin(segment_filter)]

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

st.divider()
st.caption("ikas AI Growth Engineer Case Study — Mustafa Murat Hazneci")