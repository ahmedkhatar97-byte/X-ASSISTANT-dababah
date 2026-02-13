import streamlit as st
import google.generativeai as genai
from PIL import Image
from gtts import gTTS
import os
from streamlit_mic_recorder import mic_recorder

# 1. إعدادات الصفحة والهوية (أحمد الحريف هو المبرمج)
st.set_page_config(page_title="X Assistant V2", page_icon="🤖", layout="wide")

# حفظ بيانات المستخدم في الذاكرة
if 'user_name' not in st.session_state:
    st.session_state.user_name = "أحمد الحريف"
    st.session_state.nickname = "Harreef"

st.title("🤖 X Assistant V2 (النسخة الخارقة)")
st.markdown(f"مبرمج التطبيق: **{st.session_state.user_name}**")

# --- الإعدادات الجانبية ---
st.sidebar.title(f"أهلاً يا {st.session_state.nickname} 😎")
# ⚠️ حط الـ API Key بتاعك هنا
API_KEY = "اكتب_هنا_API_KEY_بتاعك" 
genai.configure(api_key=API_KEY)

# خاصية رفع الصور
uploaded_file = st.sidebar.file_uploader("📸 ابعت صورة للمساعد:", type=["jpg", "png", "jpeg"])

# خاصية محرك البحث
search_trigger = st.sidebar.text_input("🔍 محرك بحث X-Search:")

# --- الوظائف الأساسية ---
def speak_text(text):
    """وظيفة تخلي المساعد ينطق الرد بالمصري"""
    try:
        tts = gTTS(text=text, lang='ar')
        tts.save("response.mp3")
        with open("response.mp3", "rb") as f:
            st.audio(f.read(), format='audio/mp3', autoplay=True)
        os.remove("response.mp3")
    except:
        pass

# --- منطقة الحوار (الشات) ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# عرض الشات القديم
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# إدخال الصوت
st.write("🎤 سجل سؤالك بصوتك:")
audio_data = mic_recorder(start_prompt="ابدأ التسجيل", stop_prompt="ارسل الطلب", key='recorder')

# إدخال النص
prompt = st.chat_input("اسأل X Assistant V2...")

# معالجة الطلب (سواء صوت، نص، أو بحث)
final_prompt = prompt if prompt else search_trigger

if final_prompt or audio_data:
    user_input = final_prompt if final_prompt else "حلل لي هذه الصورة أو استمع لصوتي"
    
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # نظام التعليمات (أنت المبرمج والمساعد بيتكلم مصري)
        sys_instr = f"أنت X Assistant V2. مبرمجك هو أحمد الحريف. رد بالعامية المصرية بطلاقة وناديه بلقبه {st.session_state.nickname}."
        
        if uploaded_file:
            img = Image.open(uploaded_file)
            response = model.generate_content([f"{sys_instr} {user_input}", img])
        else:
            response = model.generate_content(f"{sys_instr} {user_input}")
            
        res_text = response.text
        st.markdown(res_text)
        st.session_state.messages.append({"role": "assistant", "content": res_text})
        
        # نطق الرد فوراً
        speak_text(res_text)
  
