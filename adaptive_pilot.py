import streamlit as st
import pandas as pd
import random
import time
import re

# Load data
concept_graph_df = pd.read_csv("Concept graph.csv")
question_data_df = pd.read_csv("QuestionData.csv")

# Convert concept graph to dictionary format
concept_graph = {}
for _, row in concept_graph_df.iterrows():
    concept_graph[row["Concept Code"]] = list(map(int, str(row["Pre-req concepts"]).split(","))) if pd.notna(row["Pre-req concepts"]) else []

# Function to replace {frac(a/b)} with a proper fraction display
def format_fraction(text):
    return re.sub(r"{frac\((\d+)/(\d+)\)}", r"\1/\2", text)

# Initialize session state
if "current_concept" not in st.session_state:
    st.session_state.current_concept = random.choice(concept_graph_df["Concept Code"].tolist())
if "current_difficulty" not in st.session_state:
    st.session_state.current_difficulty = 3
if "score" not in st.session_state:
    st.session_state.score = {}
if "question_count" not in st.session_state:
    st.session_state.question_count = 0

# Check if test should end
if st.session_state.question_count >= 15 or len(st.session_state.score.keys()) >= len(concept_graph.keys()):
    st.write("### Test Completed! You've either answered 15 questions or covered all concepts.")
    st.stop()

# Filter available questions for current concept and difficulty
available_questions = question_data_df[
    (question_data_df["Concept Code"] == st.session_state.current_concept) & 
    (question_data_df["Rating"] == st.session_state.current_difficulty)
]

if not available_questions.empty:
    question = available_questions.sample(1).iloc[0]
    st.session_state.question_count += 1
    
    # Display concept name and difficulty level
    concept_name = concept_graph_df[concept_graph_df["Concept Code"] == st.session_state.current_concept]["Concept"].values[0]
    st.write(f"**Concept:** {concept_name}")
    st.write(f"**Difficulty Level:** {st.session_state.current_difficulty}")
    
    # Format fractions in question and options
    formatted_question = format_fraction(question['Question'])
    options = {opt: format_fraction(question[f"Option {opt}"]) for opt in ["A", "B", "C", "D"]}
    
    st.write(f"### {formatted_question}")
    user_answer = st.radio("Choose an answer:", ["A", "B", "C", "D"], format_func=lambda x: options[x])
    
    if st.button("Submit"):
        st.session_state.score[st.session_state.current_concept] = st.session_state.score.get(st.session_state.current_concept, 0) + 1
        if st.session_state.score[st.session_state.current_concept] >= 2:  # Move to next concept if answered correctly twice
            next_concepts = [c for c, prereqs in concept_graph.items() if st.session_state.current_concept in prereqs]
            if next_concepts:
                st.session_state.current_concept = next_concepts[0]
                st.session_state.current_difficulty = 3
        else:
            st.session_state.current_difficulty = max(1, st.session_state.current_difficulty - 1)  # Reduce difficulty if wrong
else:
    st.write("No more questions available!")
