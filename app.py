from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, make_response, current_app
from config import Config
from models import db, User, Subject, Exam, StudyTask, Quiz, QuizHistory, DailyAnalyticsLog
from flask_login import LoginManager, login_required, current_user, login_user, logout_user
import os
import bcrypt
import json
import io
from datetime import datetime, timedelta
from utils.analytics import AnalyticsEngine
from utils.ai_engine import AIEngine
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth_login'
    login_manager.init_app(app)
    
    @login_manager.user_loader
    def load_user(user_id):
        # Fixed legacy API warning by using session.get() instead of query.get()
        return db.session.get(User, int(user_id))
        
    with app.app_context():
        db.create_all()
        # Automatically instantiate secure upload directory trees on server boots
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
    # --- ROOT REDIRECT GATEWAY ---
    @app.route('/')
    def root_index():
        """Automatically forwards index visitors straight to the login authentication node."""
        return redirect(url_for('auth_login'))

    # --- AUTHENTICATION ROUTES ---
    @app.route('/register', methods=['GET', 'POST'])
    def auth_register():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            password = request.form.get('password')
            
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                flash('Email account mapping already exists.', 'error')
                return redirect(url_for('auth_register'))
            
            hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            new_user = User(name=name, email=email, password_hash=hashed_pw)
            db.session.add(new_user)
            db.session.commit()
            
            flash('Account configured successfully. Proceeding to login.', 'success')
            return redirect(url_for('auth_login'))
            
        return render_template('register.html')

    @app.route('/login', methods=['GET', 'POST'])
    def auth_login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            user = User.query.filter_by(email=email).first()
            if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
                login_user(user)
                flash('Welcome back to the portal.', 'success')
                return redirect(url_for('dashboard_home'))
            
            flash('Invalid access verification metrics.', 'error')
            return redirect(url_for('auth_login'))
            
        return render_template('login.html')

    @app.route('/logout')
    @login_required
    def auth_logout():
        logout_user()
        flash('Session context cleared securely.', 'success')
        return redirect(url_for('auth_login'))

    # --- PORTAL DASHBOARD MATRIX ---
    @app.route('/dashboard')
    @login_required
    def dashboard_home():
        user_subjects = Subject.query.filter_by(user_id=current_user.id).all()
        upcoming_exams = Exam.query.filter_by(user_id=current_user.id).order_by(Exam.date.asc()).limit(5).all()
        pending_tasks = StudyTask.query.filter_by(user_id=current_user.id, status='Pending').all()
        completed_tasks_count = StudyTask.query.filter_by(user_id=current_user.id, status='Completed').count()
        
        total_tasks = len(pending_tasks) + completed_tasks_count
        completion_rate = int((completed_tasks_count / total_tasks) * 100) if total_tasks > 0 else 0
        
        base_productivity = min(100, (completed_tasks_count * 15) + (current_user.current_streak * 5))
        productivity_score = base_productivity if base_productivity > 0 else 72
        
        week_days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        weekly_study_hours = [4.5, 5.2, 3.0, 6.5, 4.0, 7.2, 5.0]
        
        weekly_chart_base64 = AnalyticsEngine.generate_weekly_performance_chart(week_days, weekly_study_hours)
        
        subject_names = [sub.name for sub in user_subjects]
        subject_ratios = [sub.topic_count if sub.topic_count > 0 else 1 for sub in user_subjects]
        
        distribution_chart_base64 = AnalyticsEngine.generate_subject_distribution_pie(subject_names, subject_ratios)
        
        quotes = [
            "Consistency outweighs temporary bursts of effort. Keep up the streak.",
            "Your focus determines your reality. Dive deep into the core concepts today.",
            "Small steps logged consistently convert complex targets into manageable benchmarks."
        ]
        motivational_quote = quotes[datetime.now().day % len(quotes)]

        return render_template(
            'dashboard.html',
            upcoming_exams=upcoming_exams,
            pending_tasks=pending_tasks,
            completed_tasks_count=completed_tasks_count,
            completion_rate=completion_rate,
            productivity_score=productivity_score,
            weekly_chart=weekly_chart_base64,
            distribution_chart=distribution_chart_base64,
            quote=motivational_quote
        )

    # --- SUBJECT CRUD GATEWAYS ---
    @app.route('/subjects', methods=['GET', 'POST'])
    @login_required
    def subject_index():
        if request.method == 'POST':
            name = request.form.get('name')
            color = request.form.get('color_hex', '#6366f1')
            chapters = int(request.form.get('chapter_count', 0))
            topics = int(request.form.get('topic_count', 0))
            
            new_sub = Subject(user_id=current_user.id, name=name, color_hex=color, chapter_count=chapters, topic_count=topics)
            db.session.add(new_sub)
            db.session.commit()
            flash('Subject module added successfully.', 'success')
            return redirect(url_for('subject_index'))
            
        all_subjects = Subject.query.filter_by(user_id=current_user.id).all()
        return render_template('subjects.html', subjects=all_subjects)

    @app.route('/subjects/delete/<int:id>', methods=['POST'])
    @login_required
    def subject_delete(id):
        sub = Subject.query.filter_by(id=id, user_id=current_user.id).first_or_404()
        db.session.delete(sub)
        db.session.commit()
        flash('Subject module eliminated safely.', 'success')
        return redirect(url_for('subject_index'))

    # --- EXAM CRUD GATEWAYS ---
    @app.route('/exams', methods=['GET', 'POST'])
    @login_required
    def exam_index():
        if request.method == 'POST':
            sub_id = request.form.get('subject_id')
            name = request.form.get('exam_name')
            date_str = request.form.get('date')
            time_str = request.form.get('time')
            priority = request.form.get('priority', 'Medium')
            notes = request.form.get('notes', '')
            
            exam_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            exam_time = datetime.strptime(time_str, '%H:%M').time()
            
            new_ex = Exam(user_id=current_user.id, subject_id=sub_id, exam_name=name, date=exam_date, time=exam_time, priority=priority, notes=notes)
            db.session.add(new_ex)
            db.session.commit()
            flash('Exam schedule item added successfully.', 'success')
            return redirect(url_for('exam_index'))
            
        all_exams = Exam.query.filter_by(user_id=current_user.id).order_by(Exam.date.asc()).all()
        all_subjects = Subject.query.filter_by(user_id=current_user.id).all()
        return render_template('exams.html', exams=all_exams, subjects=all_subjects)

    @app.route('/exams/delete/<int:id>', methods=['POST'])
    @login_required
    def exam_delete(id):
        ex = Exam.query.filter_by(id=id, user_id=current_user.id).first_or_404()
        db.session.delete(ex)
        db.session.commit()
        flash('Exam item wiped from records successfully.', 'success')
        return redirect(url_for('exam_index'))

    # --- STUDY TASK SPRINT CRUD GATEWAYS ---
    @app.route('/tasks', methods=['GET', 'POST'])
    @login_required
    def task_index():
        if request.method == 'POST':
            sub_id = request.form.get('subject_id')
            title = request.form.get('task_title')
            priority = request.form.get('priority', 'Medium')
            due_str = request.form.get('due_date')
            hours = float(request.form.get('estimated_hours', 1.0))
            
            due_date = datetime.strptime(due_str, '%Y-%m-%d').date()
            
            new_task = StudyTask(
                user_id=current_user.id, subject_id=sub_id, task_title=title,
                priority=priority, due_date=due_date, estimated_hours=hours,
                status='Pending', completion_percentage=0
            )
            db.session.add(new_task)
            db.session.commit()
            flash('Study sprint milestone logged.', 'success')
            return redirect(url_for('task_index'))
            
        all_tasks = StudyTask.query.filter_by(user_id=current_user.id).order_by(StudyTask.due_date.asc()).all()
        all_subjects = Subject.query.filter_by(user_id=current_user.id).all()
        return render_template('tasks.html', tasks=all_tasks, subjects=all_subjects)

    @app.route('/tasks/toggle/<int:id>', methods=['POST'])
    @login_required
    def task_toggle(id):
        task = StudyTask.query.filter_by(id=id, user_id=current_user.id).first_or_404()
        if task.status == 'Pending':
            task.status = 'Completed'
            task.completion_percentage = 100
            if current_user.last_activity_date != datetime.utcnow().date():
                current_user.current_streak += 1
                current_user.last_activity_date = datetime.utcnow().date()
        else:
            task.status = 'Pending'
            task.completion_percentage = 0
            
        db.session.commit()
        return redirect(url_for('task_index'))

    @app.route('/tasks/delete/<int:id>', methods=['POST'])
    @login_required
    def task_delete(id):
        task = StudyTask.query.filter_by(id=id, user_id=current_user.id).first_or_404()
        db.session.delete(task)
        db.session.commit()
        flash('Task removed from sprint timeline.', 'success')
        return redirect(url_for('task_index'))
    
    # --- AI QUIZ CORE ENGINE GATEWAYS ---
    @app.route('/quizzes', methods=['GET', 'POST'])
    @login_required
    def quiz_dashboard():
        if request.method == 'POST':
            subject_id = request.form.get('subject_id')
            difficulty = request.form.get('difficulty', 'Medium')
            paste_text = request.form.get('paste_text', '').strip()
            
            sub = Subject.query.filter_by(id=subject_id, user_id=current_user.id).first()
            subject_name = sub.name if sub else "General Study Material"
            
            # Catch incoming file system streams safely
            uploaded_file = request.files.get('study_material_file')
            saved_file_path = None
            
            if uploaded_file and uploaded_file.filename != '':
                from werkzeug.utils import secure_filename
                safe_name = secure_filename(uploaded_file.filename)
                saved_file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], safe_name)
                uploaded_file.save(saved_file_path)
            
            reference_text = paste_text if len(paste_text) > 20 else f"Compile academic review evaluation prompts focusing on typical milestones in {subject_name} curriculum courses."
            
            # Pass data context parameters seamlessly down to the enhanced engine pipeline
            quiz_result = AIEngine.generate_quiz_from_text(reference_text, difficulty, subject_name, attachment_path=saved_file_path)
            
            if "error" in quiz_result:
                flash(quiz_result["error"], "error")
                return redirect(url_for('quiz_dashboard'))
                
            new_quiz = Quiz(
                user_id=current_user.id,
                title=quiz_result.get("title", f"AI Evaluation - {subject_name}"),
                difficulty=difficulty,
                quiz_data_json=json.dumps(quiz_result)
            )
            db.session.add(new_quiz)
            db.session.commit()
            return redirect(url_for('quiz_attempt', quiz_id=new_quiz.id))
            
        all_quizzes = Quiz.query.filter_by(user_id=current_user.id).order_by(Quiz.created_at.desc()).all()
        all_subjects = Subject.query.filter_by(user_id=current_user.id).all()
        return render_template('quizzes.html', quizzes=all_quizzes, subjects=all_subjects)

    

    @app.route('/quizzes/attempt/<int:quiz_id>', methods=['GET', 'POST'])
    @login_required
    def quiz_attempt(quiz_id):
        quiz = Quiz.query.filter_by(id=quiz_id, user_id=current_user.id).first_or_404()
        parsed_quiz_data = json.loads(quiz.quiz_data_json)
        
        if request.method == 'POST':
            score = 0
            questions = parsed_quiz_data.get("questions", [])
            total_questions = len(questions)
            responses = {}
            
            for q in questions:
                q_id = str(q.get("id"))
                user_ans = request.form.get(f"question_{q_id}")
                correct_ans = q.get("correct_answer")
                responses[q_id] = user_ans
                
                if user_ans and str(user_ans).strip().lower() == str(correct_ans).strip().lower():
                    score += 1
            
            history = QuizHistory(
                user_id=current_user.id, quiz_id=quiz.id,
                score_achieved=float(score), total_score=float(total_questions),
                user_responses_json=json.dumps(responses)
            )
            db.session.add(history)
            db.session.commit()
            
            flash(f"Evaluation finalized. Yield metric achieved: {score} / {total_questions}", "success")
            return redirect(url_for('quiz_dashboard'))
            
        return render_template('quiz_run.html', quiz=quiz, data=parsed_quiz_data)

    # --- REPORTS EXECUTIVE DOWNLOAD CHANNELS (Safely enclosed inside the factory block) ---
    @app.route('/reports')
    @login_required
    def reports_dashboard():
        return render_template('reports.html')

    @app.route('/reports/download')
    @login_required
    def reports_download_pdf():
        user_subjects = Subject.query.filter_by(user_id=current_user.id).all()
        completed_tasks = StudyTask.query.filter_by(user_id=current_user.id, status='Completed').count()
        pending_tasks = StudyTask.query.filter_by(user_id=current_user.id, status='Pending').count()
        
        pdf_buffer = io.BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        story = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'DocTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=24,
            textColor=colors.HexColor('#1e1b4b'), spaceAfter=12
        )
        body_style = ParagraphStyle(
            'DocBody', parent=styles['Normal'], fontName='Helvetica', fontSize=10,
            textColor=colors.HexColor('#334155'), spaceAfter=10
        )
        
        story.append(Paragraph("Apex Exam Engine - Academic Performance Report", title_style))
        story.append(Paragraph(f"Generated for User: {current_user.name} on {datetime.now().strftime('%Y-%m-%d')}", body_style))
        story.append(Spacer(1, 15))
        
        summary_data = [
            ['Metric Parameter', 'Current Yield Value'],
            ['Active Core Study Streak', f"{current_user.current_streak} Days"],
            ['Completed Sprint Tasks', f"{completed_tasks} Tasks"],
            ['Pending Task Nodes', f"{pending_tasks} Tasks"]
        ]
        
        summary_table = Table(summary_data, colWidths=[250, 250])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (1,0), colors.HexColor('#6366f1')),
            ('TEXTCOLOR', (0,0), (1,0), colors.whitesmoke),
            ('FONTNAME', (0,0), (1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f8fafc'))
        ]))
        
        story.append(Paragraph("Executive Core Metrics Summary", styles['Heading2']))
        story.append(Spacer(1, 8))
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        story.append(Paragraph("Registered Subject Modules Breakdown", styles['Heading2']))
        story.append(Spacer(1, 8))
        
        subject_data = [['Subject Module Title', 'Chapters Listed', 'Topics Listed']]
        for sub in user_subjects:
            subject_data.append([sub.name, str(sub.chapter_count), str(sub.topic_count)])
            
        if len(user_subjects) == 0:
            subject_data.append(['No active tracks registered.', '0', '0'])
            
        sub_table = Table(subject_data, colWidths=[260, 120, 120])
        sub_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (2,0), colors.HexColor('#0f172a')),
            ('TEXTCOLOR', (0,0), (2,0), colors.whitesmoke),
            ('FONTNAME', (0,0), (2,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f8fafc'))
        ]))
        
        story.append(sub_table)
        
        doc.build(story)
        pdf_buffer.seek(0)
        
        response = make_response(pdf_buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        # Change this line:
        response.headers['Content-Disposition'] = f'attachment; filename="Academic_Report_{current_user.name}.pdf"'
        return response
        
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)