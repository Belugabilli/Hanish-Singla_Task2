from flask import Flask, render_template, request, session, redirect, url_for
import json
import random
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure secret key

# Load questions from JSON file
def load_questions():
    try:
        with open('questions.json', 'r') as f:
            questions = json.load(f)
        return questions
    except FileNotFoundError:
        print("Error: questions.json not found!")
        return []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_quiz', methods=['POST'])
def start_quiz():
    # Clear previous session data
    session.clear()
    
    # Load and randomize questions
    questions = load_questions()
    if not questions:
        return "Error: No questions found!"
    
    # Randomize the order of questions
    randomized_questions = random.sample(questions, len(questions))
    
    # Store questions and initialize quiz state in session
    session['questions'] = randomized_questions
    session['current_question'] = 0
    session['score'] = 0
    session['total_questions'] = len(randomized_questions)
    session['answers'] = []
    
    return redirect(url_for('quiz'))

@app.route('/quiz')
def quiz():
    # Check if quiz has started
    if 'questions' not in session:
        return redirect(url_for('index'))
    
    current_index = session['current_question']
    questions = session['questions']
    
    # Check if quiz is completed
    if current_index >= len(questions):
        return redirect(url_for('results'))
    
    # Get current question
    question = questions[current_index]
    
    return render_template('quiz.html', 
                         question=question,
                         question_number=current_index + 1,
                         total_questions=session['total_questions'])

@app.route('/submit_answer', methods=['POST'])
def submit_answer():
    if 'questions' not in session:
        return redirect(url_for('index'))
    
    current_index = session['current_question']
    questions = session['questions']
    
    # Get user's answer
    user_answer = request.form.get('answer')
    
    # Get current question and correct answer
    current_question = questions[current_index]
    correct_answer = current_question['correct_answer']
    
    # Check if answer is correct
    is_correct = (user_answer == correct_answer)
    
    # Update score if correct
    if is_correct:
        session['score'] += 1
    
    # Store answer information
    answer_data = {
        'question_id': current_question['id'],
        'question': current_question['question'],
        'user_answer': user_answer,
        'correct_answer': correct_answer,
        'is_correct': is_correct,
        'explanation': current_question.get('explanation', '')
    }
    
    session['answers'].append(answer_data)
    
    # Move to next question
    session['current_question'] += 1
    
    # Check if quiz is completed
    if session['current_question'] >= len(questions):
        return redirect(url_for('results'))
    
    return redirect(url_for('quiz'))

@app.route('/results')
def results():
    # Check if quiz was completed
    if 'score' not in session:
        return redirect(url_for('index'))
    
    # Calculate score percentage
    score = session['score']
    total = session['total_questions']
    percentage = (score / total) * 100 if total > 0 else 0
    
    # Get answers for review
    answers = session.get('answers', [])
    
    return render_template('results.html',
                         score=score,
                         total=total,
                         percentage=round(percentage, 2),
                         answers=answers)

@app.route('/restart')
def restart():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)