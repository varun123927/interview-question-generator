import os
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="AI Interview Question Generator", page_icon="🎯", layout="centered")

st.title("🎯 AI Interview Question Generator")
st.write("Generate tailored technical, behavioral, and situational interview questions based on job role and skills.")

# Sidebar configuration
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("OpenAI API Key (Optional)", type="password", help="Leave blank to use built-in smart template generator.")
    difficulty = st.selectbox("Difficulty Level", ["Junior / Entry-Level", "Mid-Level", "Senior / Lead"])
    num_questions = st.slider("Number of Questions", min_value=3, max_value=15, value=5)

# Main inputs
role = st.text_input("Target Job Role", placeholder="e.g., AI/ML Engineer, Full-Stack Developer, Data Analyst")
skills = st.text_area("Key Skills & Technologies (comma-separated)", placeholder="e.g., Python, Machine Learning, SQL, NLP, TensorFlow")
question_type = st.multiselect(
    "Question Categories",
    ["Technical / Core Concepts", "Coding / Problem Solving", "System Design / Architecture", "Behavioral / Situational"],
    default=["Technical / Core Concepts", "Behavioral / Situational"]
)

def generate_fallback_questions(role, skills_list, difficulty, count, q_types):
    questions = []
    skill_str = ", ".join(skills_list) if skills_list else "core domain skills"
    templates = [
        f"**[Technical]** For a {difficulty} **{role}**, how do you apply **{skills_list[0] if skills_list else 'your primary tech stack'}** to solve real-world production bottlenecks?",
        f"**[Scenario]** Imagine a pipeline relying on **{skills_list[1] if len(skills_list) > 1 else skill_str}** starts degrading in performance. Walk through your debugging and optimization strategy.",
        f"**[Architecture]** How would you design a scalable solution for a **{role}** project incorporating **{skill_str}**?",
        f"**[Behavioral]** Tell me about a challenging project where you used **{skills_list[0] if skills_list else 'a new technology'}**. What trade-offs did you make?",
        f"**[Deep Dive]** What are the most common pitfalls or edge cases when working with **{skills_list[-1] if skills_list else skill_str}**, and how do you mitigate them?",
    ]
    for i in range(count):
        base_q = templates[i % len(templates)]
        questions.append(f"{i+1}. {base_q}\n   - *What to look for:* Clear structured reasoning, hands-on familiarity with {skill_str}, and awareness of edge cases.")
    return "\n\n".join(questions)

if st.button("Generate Interview Questions", type="primary"):
    if not role.strip():
        st.warning("Please enter a target job role.")
    else:
        skills_list = [s.strip() for s in skills.split(",") if s.strip()]
        with st.spinner("Generating tailored interview questions..."):
            if api_key.strip():
                try:
                    client = OpenAI(api_key=api_key.strip())
                    prompt = (
                        f"Generate {num_questions} {difficulty} interview questions for a {role} role. "
                        f"Focus on these skills: {', '.join(skills_list) if skills_list else 'general role skills'}. "
                        f"Include categories: {', '.join(q_types)}. "
                        f"For each question, provide a brief bullet point on 'What to look for in a strong answer'."
                    )
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "You are an expert technical recruiter and hiring manager."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.7
                    )
                    output = response.choices[0].message.content
                except Exception as e:
                    st.error(f"API Error: {e}. Falling back to built-in generator.")
                    output = generate_fallback_questions(role, skills_list, difficulty, num_questions, question_type)
            else:
                output = generate_fallback_questions(role, skills_list, difficulty, num_questions, question_type)

        st.subheader(f"Generated Questions for {role}")
        st.markdown(output)
        st.download_button("Download Questions (.md)", data=output, file_name=f"{role.lower().replace(' ', '_')}_questions.md")