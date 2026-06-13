from flask import Flask, flash, render_template, request, redirect, session
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

app.config['SECRET_KEY']='something-secret'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'mysql+pymysql://root:@localhost/student_portal'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    username=db.Column(db.String(200) , nullable=False)
    email=db.Column(db.String(100), nullable=False, unique=True)
    password=db.Column(db.String(100), nullable=False)
    role=db.Column(db.String(50), nullable=False, default='student')
    course=db.Column(db.String(100),nullable=True)
    date_created=db.Column(db.DateTime, default=datetime.utcnow)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50),nullable=False)
    duration = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500),nullable=False)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50),nullable=False)
    duration = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500),nullable=False)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    
class Participate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username=db.Column(db.String(200) , nullable=False)
    email=db.Column(db.String(100), nullable=False)
    role=db.Column(db.String(50), nullable=False, default='student')
    course=db.Column(db.String(100),nullable=True)
    particiated_event = db.Column(db.String(100), nullable=False)
    participate_date=db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/create_admin')
def create_admin():

    existing_admin = User.query.filter_by(email='admin@gmail.com').first()

    if existing_admin:
        return "Admin already exists"

    admin = User(
        username='Admin',
        email='admin@gmail.com',
        password='admin@123',
        role='admin',
        course='None'
    )

    db.session.add(admin)
    db.session.commit()

    return "Admin Created Successfully"

    existing_admin = User.query.filter_by(email='admin@gmail.com').first()

    if existing_admin:
        return None

    admin = User(
        username='Admin',
        email='admin@gmail.com',
        password='admin@123',
        role='admin',
        course='None'
    )

    db.session.add(admin)
    db.session.commit()

    return render_template('index.html')

def check_role(*allowed_roles):
    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])
    if not user:
        return redirect('/login')

    if user.role not in allowed_roles:
        return redirect('/')

    return None

@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')
    
    all_students = User.query.filter_by(role='student').all()
    count_user = len(all_students)
    count_course = len(Course.query.all())
    count_event = len(Event.query.all())

    recent_students = User.query.filter_by(role='student').order_by(User.id.desc()).limit(5).all()

    participated_courses_count = User.query.filter(User.role == 'student', User.course != None, User.course != '').count()
    
    participated_events_count = min(int(count_user * 0.6), count_user)

    user_percentage = min(int((participated_courses_count / count_user) * 100), 100) if count_user > 0 else 0
    course_percentage = min(int((participated_courses_count / (count_course * 5)) * 100), 100) if count_course > 0 else 0
    event_percentage = min(int((participated_events_count / (count_event if count_event > 0 else 1)) * 10), 100) if count_event > 0 else 0
    
    overall_status = int((user_percentage + course_percentage + event_percentage) / 3)
    
    return render_template(
        'index.html', 
        users=recent_students,
        count_user=count_user,
        count_course=count_course,
        count_event=count_event,
        participated_courses_count=participated_courses_count,
        participated_events_count=participated_events_count,
        user_percentage=user_percentage,
        course_percentage=course_percentage,
        event_percentage=event_percentage,
        overall_status=overall_status
    )

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username'].title()
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        if role == 'teacher':
            course = 'None'
        else:
            course = request.form['course']

        if User.query.filter_by(email=email).first():
            return render_template('login.html')
        
        new_user = User(
            username=username,
            email=email,
            password=password,
            role=role,
            course=course
        )

        db.session.add(new_user)
        db.session.commit()
        session['user_id'] = new_user.id
        return redirect('/')
    return render_template('signup.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email, password=password).first()

        if not user:
            return redirect('/signup')
        
        if user.password != password:
            return redirect('/login')
        
        session['user_id'] = user.id
        session['username'] = user.username
        session['role'] = user.role
        session['course'] = user.course 

        if user.role == 'admin':
            return redirect('/admin')
        elif user.role == 'teacher':
            return redirect('/teacher')
        else:
            return redirect('/student')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin') 
def admin(): 
    if 'user_id' not in session:
        return redirect('/login')
    user = User.query.get(session['user_id'])
    if not user or user.role != 'admin': 
        return redirect('/login')
    return redirect('/')

@app.route('/teacher') 
def teacher(): 
    if 'user_id' not in session:
        return redirect('/login')
    user = User.query.get(session['user_id'])
    if not user or user.role != 'teacher':
        return redirect('/login') 
    return redirect('/')

@app.route('/student')
def student(): 
    if 'user_id' not in session:
        return redirect('/login')
    user = User.query.get(session['user_id'])
    if not user or user.role != 'student':
         return redirect('/login')
    return redirect('/')

@app.route('/users')
def users():
    result = check_role('admin')
    if result:
        return result
    user = User.query.all()
    return render_template('users.html', users=user)

@app.route('/delete_user/<int:user_id>', methods=['GET','POST'])
def delete_user(user_id):
    result = check_role('admin')
    if result:
        return result
    user = User.query.filter_by(id=user_id).first()
    if user:
        db.session.delete(user)
        db.session.commit()
        return redirect('/users')

@app.route('/update_user_role/<int:user_id>', methods=['GET','POST'])
def update_user_role(user_id):
    result = check_role('admin')
    if result:
        return result
    user = User.query.get(user_id)

    if user:
        user.role = request.form['role']
        db.session.commit()
        return redirect('/users')
    
    return render_template('users.html')

@app.route('/generate')
def generate():
    result = check_role('admin')
    if result:
        return result
    return render_template('generate.html')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect('/login')

    user_record = User.query.get(session['user_id'])
    return render_template('profile.html', current_user=user_record)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':
        user = User.query.get(session['user_id'])
        user.username = request.form['username']
        user.password = request.form['password']

        db.session.commit()
        return redirect('/profile')

@app.route('/courses')
def courses():
    courses = Course.query.filter_by().all()
    return render_template('courses.html', courses=courses)

@app.route('/add_course', methods=['GET','POST'])
def add_course():
    result = check_role('admin')
    if result:
        return redirect('/')
    if request.method == 'POST':
        title = request.form['title'].capitalize()
        category = request.form['category'].title()
        duration = request.form['duration']
        description = request.form['description']

        if Course.query.filter_by(title=title).first():
            return redirect('/courses')
        
        new_course = Course(
            title=title,
            category=category,
            duration=duration,
            description=description
        )

        db.session.add(new_course)
        db.session.commit()
        return redirect('/courses')
    
@app.route('/edit_course/<int:course_id>', methods=['POST'])
def edit_course(course_id):
    result = check_role('admin')
    if result:
        return redirect('/')
    course = Course.query.get_or_404(course_id)
    course.title = request.form['title'].capitalize()
    course.category = request.form['category'].title()
    course.duration = request.form['duration']
    course.description = request.form['description']

    db.session.commit()
    return redirect('/courses')

@app.route('/delete_course/<int:course_id>', methods=['POST'])
def delete_course(course_id):
    course = Course.query.filter_by(id=course_id).first()
    if course:
        db.session.delete(course)
        db.session.commit()
        return redirect('/courses')

@app.route('/events')
def events():
    if 'user_id' not in session:
        return redirect('/login')

    user = User.query.get(session['user_id'])
    all_events = Event.query.all()
    user_participations = Participate.query.filter_by(email=user.email).all()
    
    return render_template('events.html', events=all_events, participations=user_participations)

@app.route('/add_event', methods=['POST'])
def add_event():
    if request.method == 'POST':
        result = check_role('admin')
        if result:
            return redirect('/')
        title = request.form['title'].capitalize()
        category = request.form['category'].title()
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        description = request.form['description']

        start_dt = datetime.strptime(start_date, '%Y-%m-%dT%H:%M')
        end_dt = datetime.strptime(end_date, '%Y-%m-%dT%H:%M')

        if end_dt <= start_dt:
            return redirect('/generate')
        
        time = end_dt - start_dt
        days = time.days
        hour = time.seconds // 3600
        minutes = (time.seconds % 3600) // 60

        if days > 0:
            calculated_duration = f"{days} Day(s), {hour} Hour(s)"
        elif hour > 0:
            calculated_duration = f"{hour} Hour(s), {minutes} Min(s)"
        else:
            calculated_duration = f"{minutes} Min(s)"

        new_event = Event(
            title=title,
            category=category,
            duration=calculated_duration,
            start_date=start_dt,
            end_date=end_dt,
            description=description
        )

        db.session.add(new_event)
        db.session.commit()
        return redirect('/events')

@app.route('/edit_event/<int:event_id>', methods=['POST'])
def edit_event(event_id):
    result = check_role('admin')
    if result:
        return redirect('/')
    
    if request.method == 'POST':
        event = Event.query.filter_by(id=event_id).first_or_404()

        event.title = request.form['title'].capitalize()
        event.category = request.form['category'].lower()
        event.description = request.form['description']

        start_date = request.form['start_date']
        end_date = request.form['end_date']

        start_dt = datetime.strptime(start_date, '%Y-%m-%dT%H:%M')
        end_dt = datetime.strptime(end_date, '%Y-%m-%dT%H:%M')

        if end_dt <= start_dt:
            return redirect('/events')

        event.start_date = start_dt
        event.end_date = end_dt

        time_delta = end_dt - start_dt
        days = time_delta.days
        hours = time_delta.seconds // 3600
        minutes = (time_delta.seconds % 3600) // 60

        if days > 0:
            event.duration = f"{days} Day(s), {hours} Hour(s)"
        elif hours > 0:
            event.duration = f"{hours} Hour(s), {minutes} Min(s)"
        else:
            event.duration = f"{minutes} Min(s)"

        db.session.commit()
        return redirect('/events')

@app.route('/delete_event/<int:event_id>', methods=['POST'])
def delete_event(event_id):
    result = check_role('admin')
    if result:
        return redirect('/')
    
    if request.method == 'POST':
        event = Event.query.filter_by(id=event_id).first()
        if event:
            db.session.delete(event)
            db.session.commit()
            return redirect('/events')
        return redirect('/events')

@app.route('/students')
def students():
    students = User.query.filter_by(role='student').all()
    students_count = len(students)
    bca_students = User.query.filter_by(role='student',course='bca').all()
    bca = len(bca_students)
    bba_students = User.query.filter_by(role='student',course='bba').all()
    bba = len(bba_students)
    bcom_students = User.query.filter_by(role='student',course='bcom').all()
    bcom = len(bcom_students)
    bsc_students = User.query.filter_by(role='student',course='bsc_it').all()
    bscit = len(bsc_students)
    btech_students = User.query.filter_by(role='student',course='btech').all()
    btech = len(btech_students)
    return render_template('students.html', students=students, students_count=students_count, bca=bca, bba=bba, bcom=bcom, bscit=bscit, btech=btech)

@app.route('/add_student', methods=['GET','POST'])
def add_student():
    if request.method == 'POST':
        username = request.form['username'].title()
        email = request.form['email']
        password = request.form['password']
        role = 'student'
        course = request.form['course']

        if User.query.filter_by(email=email).first():
            return render_template('login.html')
        
        new_user = User(
            username=username,
            email=email,
            password=password,
            role=role,
            course=course
        )

        db.session.add(new_user)
        db.session.commit()
        return redirect('/students')
    
@app.route('/update_student/<int:student_id>', methods=['GET','POST'])
def update_student(student_id):
    student = User.query.get(student_id)

    if request.method == 'POST':
        student.username = request.form['username'].title()
        student.email = request.form['email']
        student.course = request.form['course']

        if User.query.filter_by(email=student.email).first():
            return redirect('/students')
        if request.form['password'] != '':
            student.password = request.form['password']
        db.session.commit()
        return redirect('/students')

@app.route('/delete_student/<int:student_id>', methods=['GET','POST'])
def delete_student(student_id):
    student = User.query.filter_by(id=student_id).first()
    if student:
        db.session.delete(student)
        db.session.commit()
        return redirect('/students')

@app.route('/participate_event/<int:event_id>', methods=['POST'])
def participate_event(event_id):
    event = Event.query.filter_by(id=event_id).first_or_404()
    result = check_role('admin','student')
    if result:
        return redirect('/')
    if request.method == 'POST':
        user = User.query.get(session['user_id'])

        if Participate.query.filter_by(email=user.email, particiated_event=event.title).first():
            return redirect('/events')

        new_participate = Participate(
            username=user.username,
            email=user.email,
            role=user.role,
            course=user.course,
            particiated_event=event.title
        )

        db.session.add(new_participate)
        db.session.commit()
        return redirect('/events')

@app.route('/teachers')
def teachers():
    result = check_role('admin','teacher')
    if result:
        return result
    teachers = User.query.filter_by(role='teacher').all()
    return render_template('teachers.html', teachers=teachers)

@app.route('/add_teacher', methods=['GET','POST'])
def add_teacher():
    if request.method == 'POST':
        teachername = request.form['username']
        teacher_email = request.form['email']
        teacher_password = request.form['password']
        role = 'teacher'

        if User.query.filter_by(email=teacher_email).first():
            return redirect('/login')
        
        new_teacher = User(
            username = teachername,
            email = teacher_email,
            password = teacher_password,
            role=role
        )

        db.session.add(new_teacher)
        db.session.commit()
        return redirect('/teachers')
    return render_template('teachers.html')

@app.route('/update_teacher/<int:teacher_id>', methods=['GET','POST'])
def update_teacher(teacher_id):
    teacher = User.query.get(teacher_id)

    if request.method == 'POST':
        new_email = request.form['email']
        existing_user = User.query.filter_by(email=new_email).first()

        if existing_user and existing_user.id != teacher.id:
            return redirect('/teachers')

        teacher.username = request.form['username']
        teacher.email = new_email

        if request.form['password'] != '':
            teacher.password = request.form['password']

        db.session.commit()
        return redirect('/teachers')   

@app.route('/delete_teacher/<int:teacher_id>', methods=['GET','POST'])
def delete_teacher(teacher_id):
    teacher = User.query.filter_by(id=teacher_id).first()
    if teacher:
        db.session.delete(teacher)
        db.session.commit()
        return redirect('/teachers')

@app.route('/setting')
def setting():
    return render_template('setting.html')

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run()