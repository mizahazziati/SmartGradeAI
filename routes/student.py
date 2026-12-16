# student.py

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, Assessment, AssessmentQuestion, Submission, SubmissionAnswer
from utils import student_required

student_bp = Blueprint('student', __name__)


@student_bp.route('/dashboard')
@student_required
def dashboard():
    assessments = Assessment.query.order_by(Assessment.created_at.desc()).all()
    submitted_ids = {
        s.assessment_id for s in Submission.query.filter_by(student_id=session['user_id']).all()
    }
    return render_template(
        'student/dashboard.html',
        assessments=assessments,
        submitted_ids=submitted_ids
    )


@student_bp.route('/assessment/<int:aid>')
@student_required
def take_assessment(aid):
    assessment = Assessment.query.get_or_404(aid)

    already_submitted = Submission.query.filter_by(
        assessment_id=aid, student_id=session['user_id']
    ).first()
    if already_submitted:
        flash('You have already submitted this assessment.', 'info')
        return redirect(url_for('student.results', sid=already_submitted.id))

    return render_template('student/take_assessment.html', assessment=assessment)


@student_bp.route('/assessment/<int:aid>/submit', methods=['POST'])
@student_required
def submit_assessment(aid):

    assessment = Assessment.query.get_or_404(aid)

    already_submitted = Submission.query.filter_by(
        assessment_id=aid,
        student_id=session['user_id']
    ).first()

    if already_submitted:
        flash('You have already submitted this assessment.', 'info')
        return redirect(url_for('student.results', sid=already_submitted.id))

    try:
        from src.marking.semantic_similarity import calculate_similarity
        from src.marking.scoring import calculate_marks

        from src.feedback.generate_feedback import generate_feedback
        from src.feedback.overall_feedback import generate_overall_feedback

        # NEW
        from src.rag.retrieve_feedback_context import retrieve_feedback_context

    except Exception as e:
        flash(f'Backend modules could not be loaded: {e}', 'danger')
        return redirect(url_for('student.take_assessment', aid=aid))

    answers_data = []
    eval_cases = []
    total_score = 0.0
    total_marks = 0.0
    results_parts = []

    for aq in assessment.questions:

        q = aq.question_ref

        student_answer = request.form.get(
            f'answer_{aq.id}',
            ''
        ).strip()

        if not student_answer:
            student_answer = '(No answer provided)'

        retrieved_context = retrieve_feedback_context(
            question=q.question,
            topic=q.topic,
            subtopic=q.subtopic
        )

        try:
            similarity = calculate_similarity(
                q.reference_answer,
                student_answer
            )

            marks = calculate_marks(
                similarity,
                aq.max_marks
            )

        except Exception:

            similarity = 0.0
            marks = 0.0

        feedback_ok = False

        feedback_text = (
            'Feedback generation unavailable. '
            'Please ensure Ollama is running with qwen2.5:3b.'
        )

        try:

            feedback_data = generate_feedback(

                question=q.question,

                student_answer=student_answer,

                reference_answer=q.reference_answer,

                similarity=similarity,

                score=marks,

                max_marks=aq.max_marks,

                context=retrieved_context

            )

            feedback_text = feedback_data["feedback"]

            feedback_ok = True

        except Exception as e:
            print("Feedback Error:", e)

        total_score += marks
        total_marks += aq.max_marks

        answers_data.append({

            'aq_id': aq.id,

            'student_answer': student_answer,

            'similarity': similarity,

            'marks': marks,

            'feedback': feedback_text

        })

        results_parts.append(

            f"""
        Question:
        {q.question}

        Reference Answer:
        {q.reference_answer}

        Marks:
{       round(marks,2)}/{aq.max_marks}

        Personalized Feedback:
        {feedback_text}
        """

        )

        if feedback_ok:

            eval_cases.append({

                'assessment_name': assessment.name,

                'topic': q.topic,

                'subtopic': q.subtopic,

                'question': q.question,

                'student_answer': student_answer,

                'reference_answer': q.reference_answer,

                'retrieved_context': retrieved_context,

                'feedback_data': feedback_data,

                'score': round(marks, 2),

                'max_marks': aq.max_marks,

            })

    percentage = round(
        (total_score / total_marks * 100),
        2
    ) if total_marks > 0 else 0.0

    results_summary = '\n\n'.join(results_parts)

    try:

        overall_feedback = generate_overall_feedback(
            total_score,
            total_marks,
            percentage,
            results_summary
        )

    except Exception as e:

        print(f'Overall Feedback Error: {e}')

        overall_feedback = (
            'Overall feedback unavailable. '
            'Please ensure Ollama is running with qwen2.5:3b.'
        )

    submission = Submission(

        assessment_id=aid,

        student_id=session['user_id'],

        total_score=round(total_score, 2),

        total_marks=total_marks,

        percentage=percentage,

        overall_feedback=overall_feedback

    )

    db.session.add(submission)

    db.session.flush()

    for ans in answers_data:

        sa = SubmissionAnswer(

            submission_id=submission.id,

            assessment_question_id=ans['aq_id'],

            student_answer=ans['student_answer'],

            similarity_score=round(
                ans['similarity'],
                4
            ),

            marks_awarded=round(
                ans['marks'],
                2
            ),

            feedback=ans['feedback']

        )

        db.session.add(sa)

    db.session.commit()

    if eval_cases:

        from evaluation import save_evaluation_case

        for case in eval_cases:

            save_evaluation_case(**case)

    return redirect(
        url_for(
            'student.results',
            sid=submission.id
        )
    )


@student_bp.route('/results/<int:sid>')
@student_required
def results(sid):

    submission = Submission.query.get_or_404(sid)

    if submission.student_id != session['user_id']:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('student.dashboard'))

    from utils import parse_overall_feedback

    strengths, weaknesses = parse_overall_feedback(
        submission.overall_feedback
    )

    return render_template(
        'student/results.html',
        submission=submission,
        strengths=strengths,
        weaknesses=weaknesses
    )