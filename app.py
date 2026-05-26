from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# ================= SECRET KEY =================

app.secret_key = 'resolveit_secret_key'

# ================= DATABASE CONFIGURATION =================

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///resolveit.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ================= INITIALIZE DATABASE =================

db = SQLAlchemy(app)

# ================= USER MODEL =================

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(100), unique=True, nullable=False)

    password = db.Column(db.String(100), nullable=False)

# ================= TICKET MODEL =================

class Ticket(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    category = db.Column(db.String(100), nullable=False)

    priority = db.Column(db.String(50), nullable=False)

    description = db.Column(db.Text, nullable=False)

    status = db.Column(db.String(50), default='Open')

    solution = db.Column(db.Text)

    user_id = db.Column(db.Integer)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ================= HOME PAGE =================

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/troubleshooting')
def troubleshooting():

    return render_template('troubleshooting.html')

# ================= REGISTER PAGE =================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        full_name = request.form['full_name']
        email = request.form['email']
        password = request.form['password']

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered"

        new_user = User(
            full_name=full_name,
            email=email,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

# ================= USER LOGIN =================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session['user_id'] = user.id
            session['user_name'] = user.full_name

            return redirect('/dashboard')

        else:
            return "Invalid Email or Password"

    return render_template('login.html')

# ================= ADMIN LOGIN =================

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        if email == 'admin@resolveit.com' and password == 'admin123':

            session['admin'] = True

            return redirect('/admin-dashboard')

        else:
            return "Invalid Admin Credentials"

    return render_template('admin_login.html')

# ================= USER DASHBOARD =================

@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    total_tickets = Ticket.query.filter_by(
        user_id=session['user_id']
    ).count()

    open_tickets = Ticket.query.filter_by(
        user_id=session['user_id'],
        status='Open'
    ).count()

    progress_tickets = Ticket.query.filter_by(
        user_id=session['user_id'],
        status='In Progress'
    ).count()

    resolved_tickets = Ticket.query.filter_by(
        user_id=session['user_id'],
        status='Resolved'
    ).count()

    return render_template(
        'dashboard.html',
        user_name=session['user_name'],
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        progress_tickets=progress_tickets,
        resolved_tickets=resolved_tickets
    )

# ================= ADMIN DASHBOARD =================

@app.route('/admin-dashboard')
def admin_dashboard():

    if 'admin' not in session:
        return redirect('/admin-login')

    tickets = Ticket.query.all()

    total_tickets = Ticket.query.count()

    open_tickets = Ticket.query.filter_by(
        status='Open'
    ).count()

    progress_tickets = Ticket.query.filter_by(
        status='In Progress'
    ).count()

    resolved_tickets = Ticket.query.filter_by(
        status='Resolved'
    ).count()

    return render_template(
        'admin_dashboard.html',
        tickets=tickets,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        progress_tickets=progress_tickets,
        resolved_tickets=resolved_tickets
    )

# ================= CREATE TICKET =================

@app.route('/create-ticket', methods=['GET', 'POST'])
def create_ticket():

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':

        title = request.form['title']
        category = request.form['category']
        priority = request.form['priority']
        description = request.form['description']

        new_ticket = Ticket(
            title=title,
            category=category,
            priority=priority,
            description=description,
            user_id=session['user_id']
        )

        db.session.add(new_ticket)
        db.session.commit()

        return redirect('/tickets')

    return render_template('create_ticket.html')

# ================= USER TICKETS =================

@app.route('/tickets')
def tickets():

    if 'user_id' not in session:
        return redirect('/login')

    all_tickets = Ticket.query.filter_by(
        user_id=session['user_id']
    ).all()

    return render_template(
        'tickets.html',
        tickets=all_tickets
    )

# ================= UPDATE TICKET =================

@app.route('/update-ticket/<int:id>', methods=['GET', 'POST'])
def update_ticket(id):

    if 'admin' not in session:
        return redirect('/admin-login')

    ticket = db.session.get(Ticket, id)

    if request.method == 'POST':

        ticket.status = request.form['status']

        ticket.solution = request.form['solution']

        db.session.commit()

        return redirect('/admin-dashboard')

    return render_template(
        'update_ticket.html',
        ticket=ticket
    )

# ================= DELETE TICKET =================

@app.route('/delete-ticket/<int:id>')
def delete_ticket(id):

    if 'admin' not in session:
        return redirect('/admin-login')

    ticket = db.session.get(Ticket, id)

    if ticket:

        db.session.delete(ticket)
        db.session.commit()

    return redirect('/admin-dashboard')

# ================= RESOLVE TICKET =================

@app.route('/resolve-ticket/<int:id>')
def resolve_ticket(id):

    if 'admin' not in session:
        return redirect('/admin-login')

    ticket = db.session.get(Ticket, id)

    if ticket:

        ticket.status = "Resolved"

        db.session.commit()

    return redirect('/admin-dashboard')

# ================= USER LOGOUT =================

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')

# ================= ADMIN LOGOUT =================

@app.route('/admin-logout')
def admin_logout():

    session.pop('admin', None)

    return redirect('/admin-login')

# ================= RUN APP =================

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)