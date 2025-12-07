"""
Management command to seed the database with sample test data
Usage: python manage.py seed_tests
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from cards.models import Test, Question, Answer

User = get_user_model()


class Command(BaseCommand):
    help = 'Seeds the database with sample test data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding test data...')

        # Get or create a user for the tests
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={'email': 'test@example.com'}
        )
        if created:
            user.set_password('testpass123')
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Created user: testuser'))
        else:
            self.stdout.write(f'Using existing user: testuser')

        # Clear existing test data for this user
        Test.objects.filter(owner=user).delete()
        self.stdout.write('Cleared existing test data')

        # Test 1: Python Basics (Private, Single Choice)
        test1 = Test.objects.create(
            owner=user,
            title='Python Basics',
            description='Test your knowledge of Python fundamentals',
            time_limit=30,
            access_type='private',
            is_public=False
        )

        q1 = Question.objects.create(
            test=test1,
            question_text='Which of the following is the correct way to define a function in Python?',
            points=1,
            position=0,
            shuffle_answers=True,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q1, answer_text='def my_function():', is_correct=True, position=0)
        Answer.objects.create(question=q1, answer_text='function my_function():', is_correct=False, position=1)
        Answer.objects.create(question=q1, answer_text='func my_function():', is_correct=False, position=2)
        Answer.objects.create(question=q1, answer_text='define my_function():', is_correct=False, position=3)

        q2 = Question.objects.create(
            test=test1,
            question_text='What is the output of: print(type([]))',
            points=1,
            position=1,
            shuffle_answers=False,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q2, answer_text="<class 'list'>", is_correct=True, position=0)
        Answer.objects.create(question=q2, answer_text="<class 'dict'>", is_correct=False, position=1)
        Answer.objects.create(question=q2, answer_text="<class 'tuple'>", is_correct=False, position=2)
        Answer.objects.create(question=q2, answer_text="<class 'array'>", is_correct=False, position=3)

        q3 = Question.objects.create(
            test=test1,
            question_text='Which keyword is used to create a class in Python?',
            points=1,
            position=2,
            shuffle_answers=True,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q3, answer_text='class', is_correct=True, position=0)
        Answer.objects.create(question=q3, answer_text='Class', is_correct=False, position=1)
        Answer.objects.create(question=q3, answer_text='object', is_correct=False, position=2)
        Answer.objects.create(question=q3, answer_text='new', is_correct=False, position=3)

        self.stdout.write(self.style.SUCCESS(f'✓ Created test: {test1.title} (3 questions)'))

        # Test 2: Web Development Fundamentals (Public, Multiple Choice)
        test2 = Test.objects.create(
            owner=user,
            title='Web Development Fundamentals',
            description='Advanced web development concepts with multiple correct answers',
            time_limit=45,
            access_type='public',
            is_public=True
        )

        q4 = Question.objects.create(
            test=test2,
            question_text='Which of the following are valid HTTP methods? (Select all that apply)',
            points=2,
            position=0,
            shuffle_answers=True,
            allow_multiple_answers=True
        )
        Answer.objects.create(question=q4, answer_text='GET', is_correct=True, position=0)
        Answer.objects.create(question=q4, answer_text='POST', is_correct=True, position=1)
        Answer.objects.create(question=q4, answer_text='PUT', is_correct=True, position=2)
        Answer.objects.create(question=q4, answer_text='SEND', is_correct=False, position=3)

        q5 = Question.objects.create(
            test=test2,
            question_text='Which technologies are used for styling web pages? (Select all that apply)',
            points=2,
            position=1,
            shuffle_answers=True,
            allow_multiple_answers=True
        )
        Answer.objects.create(question=q5, answer_text='CSS', is_correct=True, position=0)
        Answer.objects.create(question=q5, answer_text='SCSS/SASS', is_correct=True, position=1)
        Answer.objects.create(question=q5, answer_text='JavaScript', is_correct=False, position=2)
        Answer.objects.create(question=q5, answer_text='HTML', is_correct=False, position=3)

        q6 = Question.objects.create(
            test=test2,
            question_text='What is the purpose of a CDN (Content Delivery Network)?',
            points=1,
            position=2,
            shuffle_answers=False,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q6, answer_text='To deliver content faster by using geographically distributed servers', is_correct=True, position=0)
        Answer.objects.create(question=q6, answer_text='To store user passwords securely', is_correct=False, position=1)
        Answer.objects.create(question=q6, answer_text='To compile JavaScript code', is_correct=False, position=2)
        Answer.objects.create(question=q6, answer_text='To manage database connections', is_correct=False, position=3)

        self.stdout.write(self.style.SUCCESS(f'✓ Created test: {test2.title} (3 questions)'))

        # Test 3: JavaScript Quick Quiz (Assessment)
        test3 = Test.objects.create(
            owner=user,
            title='JavaScript Quick Quiz',
            description='Short assessment on JavaScript basics',
            time_limit=15,
            access_type='assessment',
            is_public=False
        )

        q7 = Question.objects.create(
            test=test3,
            question_text='What does "const" do in JavaScript?',
            points=1,
            position=0,
            shuffle_answers=True,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q7, answer_text='Declares a constant variable that cannot be reassigned', is_correct=True, position=0)
        Answer.objects.create(question=q7, answer_text='Declares a variable with global scope', is_correct=False, position=1)
        Answer.objects.create(question=q7, answer_text='Declares a mutable variable', is_correct=False, position=2)
        Answer.objects.create(question=q7, answer_text='Declares a function', is_correct=False, position=3)

        q8 = Question.objects.create(
            test=test3,
            question_text='Which are falsy values in JavaScript? (Select all that apply)',
            points=3,
            position=1,
            shuffle_answers=True,
            allow_multiple_answers=True
        )
        Answer.objects.create(question=q8, answer_text='false', is_correct=True, position=0)
        Answer.objects.create(question=q8, answer_text='0', is_correct=True, position=1)
        Answer.objects.create(question=q8, answer_text='null', is_correct=True, position=2)
        Answer.objects.create(question=q8, answer_text='1', is_correct=False, position=3)

        self.stdout.write(self.style.SUCCESS(f'✓ Created test: {test3.title} (2 questions)'))

        # Test 4: Database Concepts (No time limit)
        test4 = Test.objects.create(
            owner=user,
            title='Database Concepts',
            description='Test your understanding of relational databases',
            time_limit=None,
            access_type='private',
            is_public=False
        )

        q9 = Question.objects.create(
            test=test4,
            question_text='What does SQL stand for?',
            points=1,
            position=0,
            shuffle_answers=True,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q9, answer_text='Structured Query Language', is_correct=True, position=0)
        Answer.objects.create(question=q9, answer_text='Simple Question Language', is_correct=False, position=1)
        Answer.objects.create(question=q9, answer_text='Standard Query Language', is_correct=False, position=2)
        Answer.objects.create(question=q9, answer_text='System Query Language', is_correct=False, position=3)

        q10 = Question.objects.create(
            test=test4,
            question_text='Which of the following are types of database relationships? (Select all that apply)',
            points=2,
            position=1,
            shuffle_answers=False,
            allow_multiple_answers=True
        )
        Answer.objects.create(question=q10, answer_text='One-to-One', is_correct=True, position=0)
        Answer.objects.create(question=q10, answer_text='One-to-Many', is_correct=True, position=1)
        Answer.objects.create(question=q10, answer_text='Many-to-Many', is_correct=True, position=2)
        Answer.objects.create(question=q10, answer_text='None-to-All', is_correct=False, position=3)

        q11 = Question.objects.create(
            test=test4,
            question_text='What is a primary key?',
            points=2,
            position=2,
            shuffle_answers=True,
            allow_multiple_answers=False
        )
        Answer.objects.create(question=q11, answer_text='A unique identifier for each record in a table', is_correct=True, position=0)
        Answer.objects.create(question=q11, answer_text='The first column in a table', is_correct=False, position=1)
        Answer.objects.create(question=q11, answer_text='A password for database access', is_correct=False, position=2)
        Answer.objects.create(question=q11, answer_text='The main table in a database', is_correct=False, position=3)

        self.stdout.write(self.style.SUCCESS(f'✓ Created test: {test4.title} (3 questions)'))

        # Summary
        total_tests = Test.objects.filter(owner=user).count()
        total_questions = Question.objects.filter(test__owner=user).count()
        total_answers = Answer.objects.filter(question__test__owner=user).count()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(self.style.SUCCESS('✓ Test data seeding completed!'))
        self.stdout.write(self.style.SUCCESS('=' * 60))
        self.stdout.write(f'Total tests created: {total_tests}')
        self.stdout.write(f'Total questions created: {total_questions}')
        self.stdout.write(f'Total answers created: {total_answers}')
        self.stdout.write('')
        self.stdout.write('Login credentials:')
        self.stdout.write(f'  Username: testuser')
        self.stdout.write(f'  Password: testpass123')
        self.stdout.write('')
