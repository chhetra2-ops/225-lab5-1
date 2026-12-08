
from flask import Flask, request, render_template_string, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# Database file path - persistent storage
DATABASE = '/data/demo.db'


def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)

    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL
            );
        ''')
        db.commit()
        db.close()


@app.route('/', methods=['GET', 'POST'])
def index():

    if request.method == 'POST':
        message = 'OK'

        if request.form.get('action') == 'delete':
            contact_id = request.form.get('contact_id')

            if contact_id:
                db = get_db()
                db.execute(
                    'DELETE FROM contacts WHERE id = ?',
                    (contact_id,)
                )
                db.commit()
                db.close()
                message = 'Contact deleted successfully.'
            else:
                message = 'Missing contact id.'

            return redirect(url_for('index', message=message))

        name = request.form.get('name')
        phone = request.form.get('phone')

        if name and phone:
            db = get_db()
            db.execute(
                'INSERT INTO contacts (name, phone) VALUES (?, ?)',
                (name, phone)
            )
            db.commit()
            db.close()
            message = 'Contact added successfully.'
        else:
            message = 'Missing name or phone number.'

        return redirect(url_for('index', message=message))

    message = request.args.get('message', '')

    db = get_db()
    contacts = db.execute('SELECT * FROM contacts').fetchall()
    db.close()

    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Contacts</title>
        </head>
        <body>
            <h2>Add Contact</h2>

            <form method="POST" action="{{ url_for('index') }}">
                <label for="name">Name:</label><br>
                <input type="text" id="name" name="name" required><br>

                <label for="phone">Phone Number:</label><br>
                <input type="text" id="phone" name="phone" required><br><br>

                <input type="submit" value="Submit">
            </form>

            {% if message %}
                <p>{{ message }}</p>
            {% endif %}

            {% if contacts %}
                <table border="1" cellpadding="6" cellspacing="0">
                    <tr>
                        <th>Name</th>
                        <th>Phone Number</th>
                        <th>Delete</th>
                    </tr>

                    {% for contact in contacts %}
                        <tr>
                            <td>{{ contact['name'] }}</td>
                            <td>{{ contact['phone'] }}</td>
                            <td>
                                <form method="POST"
                                      action="{{ url_for('index') }}">
                                    <input type="hidden"
                                           name="contact_id"
                                           value="{{ contact['id'] }}">
                                    <input type="hidden"
                                           name="action"
                                           value="delete">
                                    <input type="submit" value="Delete">
                                </form>
                            </td>
                        </tr>
                    {% endfor %}
                </table>
            {% else %}
                <p>No contacts found.</p>
            {% endif %}
        </body>
        </html>
    ''', message=message, contacts=contacts)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    init_db()
    app.run(debug=True, host='0.0.0.0', port=port)
