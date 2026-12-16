#lecturer.py
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from models import db, User, QuestionBank, Assessment, AssessmentQuestion, Submission, SubmissionAnswer
from utils import lecturer_required, get_topic_data

lecturer_bp = Blueprint('lecturer', __name__)


@lecturer_bp.route('/dashboard')
@lecturer_required
def dashboard():
    total_assessments = Assessment.query.filter_by(created_by=session['user_id']).count()
    total_questions = QuestionBank.query.count()
    total_students = User.query.filter_by(role='student').count()

    submissions = Submission.query.join(Assessment).filter(
        Assessment.created_by == session['user_id']
    ).all()
    avg_performance = 0.0
    if submissions:
        avg_performance = round(sum(s.percentage for s in submissions) / len(submissions), 1)

    recent_submissions = Submission.query.join(Assessment).filter(
        Assessment.created_by == session['user_id']
    ).order_by(Submission.submitted_at.desc()).limit(5).all()

    return render_template(
        'lecturer/dashboard.html',
        total_assessments=total_assessments,
        total_questions=total_questions,
        total_students=total_students,
        avg_performance=avg_performance,
        recent_submissions=recent_submissions
    )


@lecturer_bp.route('/generate')
@lecturer_required
def generate():
    topic_data = get_topic_data()
    return render_template('lecturer/generate_questions.html', topic_data=topic_data)


@lecturer_bp.route('/generate/topics')
@lecturer_required
def get_topics():
    topic_data = get_topic_data()
    return jsonify(sorted(list(topic_data.keys())))


@lecturer_bp.route('/generate/subtopics')
@lecturer_required
def get_subtopics():
    topic = request.args.get('topic', '')
    topic_data = get_topic_data()
    subtopics = topic_data.get(topic, [])
    return jsonify(subtopics)


@lecturer_bp.route('/generate/new', methods=['POST'])
@lecturer_required
def generate_new():
    data = request.get_json(force=True, silent=True) or {}
    topic = data.get('topic', '').strip()
    subtopic = data.get('subtopic', '').strip()
    question_type = data.get('question_type', 'short').strip()

    if not topic or not subtopic:
        return jsonify({'success': False, 'error': 'Topic and subtopic are required.'})

    try:
        from src.rag.retrieve_context import retrieve_context
        from src.question_generation.generate_question import generate_question

        context_data = retrieve_context(topic, subtopic, question_type)
        if not context_data:
            return jsonify({'success': False, 'error': f'No records found for topic="{topic}", subtopic="{subtopic}", type="{question_type}". Try a different combination.'})

        context          = context_data['context']
        reference_answer = context_data['reference_answer']

        question = generate_question(
            topic,
            subtopic,
            context,
            question_type,
        
        )

        # If both generation attempts failed validation, fall back to the
        # original dataset question which is guaranteed to match the answer.
        is_generated = question is not None
        if not is_generated:
            question = context_data.get('question', '').strip()
        if not question:
            return jsonify({'success': False, 'error': 'No valid question could be generated. Please try a different topic or subtopic.'})

        return jsonify({
            'success': True,
            'question': question,
            'reference_answer': reference_answer,
            'context': context,
            'topic': topic,
            'subtopic': subtopic,
            'question_type': question_type,
            'is_generated': is_generated
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@lecturer_bp.route('/generate/accept', methods=['POST'])
@lecturer_required
def accept_question():
    data = request.get_json()
    question_id = str(uuid.uuid4())

    try:
        from src.question_generation.question_bank import save_question

        save_question(
            question_id=question_id,
            topic=data['topic'],
            subtopic=data['subtopic'],
            question_type=data['question_type'],
            question=data['question'],
            reference_answer=data['reference_answer'],
            context=data.get('context', '')
        )

        q = QuestionBank(
            chroma_id=question_id,
            topic=data['topic'],
            subtopic=data['subtopic'],
            question_type=data['question_type'],
            question=data['question'],
            reference_answer=data['reference_answer'],
            context=data.get('context', '')
        )
        db.session.add(q)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Question saved to question bank.'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@lecturer_bp.route('/question-bank')
@lecturer_required
def question_bank():
    topic_filter = request.args.get('topic', '')
    type_filter = request.args.get('type', '')

    query = QuestionBank.query
    if topic_filter:
        query = query.filter(QuestionBank.topic == topic_filter)
    if type_filter:
        query = query.filter(QuestionBank.question_type == type_filter)

    questions = query.order_by(QuestionBank.created_at.desc()).all()
    topics = db.session.query(QuestionBank.topic).distinct().all()
    topics = [t[0] for t in topics]

    return render_template(
        'lecturer/question_bank.html',
        questions=questions,
        topics=topics,
        topic_filter=topic_filter,
        type_filter=type_filter
    )


@lecturer_bp.route('/question-bank/<int:qid>/delete', methods=['POST'])
@lecturer_required
def delete_question(qid):
    q = QuestionBank.query.get_or_404(qid)
    db.session.delete(q)
    db.session.commit()
    flash('Question deleted.', 'success')
    return redirect(url_for('lecturer.question_bank'))


@lecturer_bp.route('/assessments')
@lecturer_required
def assessments():
    all_assessments = Assessment.query.filter_by(
        created_by=session['user_id']
    ).order_by(Assessment.created_at.desc()).all()
    return render_template('lecturer/assessments.html', assessments=all_assessments)


@lecturer_bp.route('/assessments/create', methods=['GET', 'POST'])
@lecturer_required
def create_assessment():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        question_ids = request.form.getlist('question_ids[]')
        max_marks_list = request.form.getlist('max_marks[]')

        if not name:
            flash('Assessment name is required.', 'danger')
            return redirect(url_for('lecturer.create_assessment'))

        if not question_ids:
            flash('Please add at least one question.', 'danger')
            return redirect(url_for('lecturer.create_assessment'))

        assessment = Assessment(
            name=name,
            description=description,
            created_by=session['user_id']
        )
        db.session.add(assessment)
        db.session.flush()

        for i, (qid, marks) in enumerate(zip(question_ids, max_marks_list)):
            try:
                max_marks = float(marks)
            except (ValueError, TypeError):
                max_marks = 10.0
            aq = AssessmentQuestion(
                assessment_id=assessment.id,
                question_bank_id=int(qid),
                max_marks=max_marks,
                order_num=i
            )
            db.session.add(aq)

        db.session.commit()
        flash(f'Assessment "{name}" created successfully.', 'success')
        return redirect(url_for('lecturer.assessments'))

    questions = QuestionBank.query.order_by(QuestionBank.topic, QuestionBank.subtopic).all()
    return render_template('lecturer/create_assessment.html', questions=questions)


@lecturer_bp.route('/assessments/<int:aid>/delete', methods=['POST'])
@lecturer_required
def delete_assessment(aid):
    assessment = Assessment.query.get_or_404(aid)
    if assessment.created_by != session['user_id']:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('lecturer.assessments'))
    db.session.delete(assessment)
    db.session.commit()
    flash('Assessment deleted.', 'success')
    return redirect(url_for('lecturer.assessments'))


@lecturer_bp.route('/performance')
@lecturer_required
def student_performance():
    submissions = (
        Submission.query
        .join(Assessment)
        .filter(Assessment.created_by == session['user_id'])
        .order_by(Submission.submitted_at.desc())
        .all()
    )
    return render_template('lecturer/student_performance.html', submissions=submissions)


@lecturer_bp.route('/performance/<int:sid>')
@lecturer_required
def performance_detail(sid):
    submission = Submission.query.get_or_404(sid)
    if submission.assessment.created_by != session['user_id']:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('lecturer.student_performance'))
    return render_template('lecturer/performance_detail.html', submission=submission)
