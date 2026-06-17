import streamlit as st
import speech_recognition as sr
from pptx import Presentation
import io
import tempfile
from datetime import datetime
import re

def create_summary_presentation(transcription, summary_points):
    prs = Presentation()
    
    # Title slide
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "Lecture Summary"
    subtitle.text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"
    
    # Summary slide
    bullet_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(bullet_slide_layout)
    shapes = slide.shapes
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = "Key Points"
    tf = body_shape.text_frame
    tf.clear()
    
    for point in summary_points[:5]:
        p = tf.add_paragraph()
        p.text = point.strip()
        p.level = 0
    
    # Transcription slide
    content_slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(content_slide_layout)
    shapes = slide.shapes
    title_shape = shapes.title
    body_shape = shapes.placeholders[1]
    
    title_shape.text = "Full Transcription"
    body_shape.text = transcription[:800] + ("..." if len(transcription) > 800 else "")
    
    return prs

def extract_key_points(text):
    sentences = re.split(r'[.!?]+', text)
    key_points = []
    
    for sentence in sentences[:10]:
        sentence = sentence.strip()
        if len(sentence) > 30:
            key_points.append(sentence)
    
    return key_points[:5]

st.title("🎓 Lecture Summarizer")

uploaded_file = st.file_uploader("Upload WAV audio file", type=['wav'])

if uploaded_file:
    st.audio(uploaded_file)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Generate Summary", type="primary"):
            with st.spinner("Processing..."):
                try:
                    recognizer = sr.Recognizer()
                    
                    # Save to temp file
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        temp_path = tmp_file.name
                    
                    # Process audio
                    with sr.AudioFile(temp_path) as source:
                        audio_data = recognizer.record(source)
                    
                    text = recognizer.recognize_google(audio_data)
                    
                    if text:
                        st.success("✅ Success!")
                        st.session_state.transcription = text
                        st.session_state.key_points = extract_key_points(text)
                        
                        st.subheader("Transcription:")
                        st.write(text)
                        
                        st.subheader("Key Points:")
                        for i, point in enumerate(st.session_state.key_points, 1):
                            st.write(f"{i}. {point}")
                
                except Exception as e:
                    st.error(f"Error: {e}")
    
    with col2:
        if st.button("Create PowerPoint"):
            if hasattr(st.session_state, 'transcription'):
                try:
                    prs = create_summary_presentation(
                        st.session_state.transcription, 
                        st.session_state.key_points
                    )
                    
                    pptx_io = io.BytesIO()
                    prs.save(pptx_io)
                    pptx_io.seek(0)
                    
                    st.success("✅ PowerPoint ready!")
                    
                    st.download_button(
                        label="Download PowerPoint",
                        data=pptx_io.getvalue(),
                        file_name=f"summary_{datetime.now().strftime('%Y%m%d_%H%M')}.pptx",
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                    )
                
                except Exception as e:
                    st.error(f"PowerPoint error: {e}")
            else:
                st.warning("Generate summary first!")

if hasattr(st.session_state, 'transcription'):
    st.markdown("---")
    with st.expander("View Results"):
        st.write("**Transcription:**")
        st.write(st.session_state.transcription)
        st.write("**Key Points:**")
        for i, point in enumerate(st.session_state.key_points, 1):
            st.write(f"{i}. {point}")

st.info("💡 Convert your MP3 to WAV using: https://cloudconvert.com/mp3-to-wav")