from flask import Flask, render_template, request
import firebase_admin
from firebase_admin import credentials, db
import os, json

app = Flask(__name__)

# ✅ Load Firebase config JSON from environment variable
firebase_json = os.environ.get("FIREBASE_CONFIG")

if not firebase_json:
    raise Exception("❌ FIREBASE_CONFIG environment variable not found!")

cred = credentials.Certificate(json.loads(firebase_json))

firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://blood-bank-cloud-default-rtdb.firebaseio.com/'
})

@app.route('/')
def index():
    return render_template('index.html')


# ✅ Add Donor
@app.route('/add', methods=['GET', 'POST'])
def add_donor():
    if request.method == 'POST':
        name = request.form['name']
        blood_group = request.form['blood_group']
        location = request.form['location']
        mobile = request.form['mobile']

        donor_data = {
            'name': name,
            'blood_group': blood_group,
            'location': location,
            'mobile': mobile,
            'price': request.form['price']
        }

        ref = db.reference('donors')
        ref.push(donor_data)

        return render_template('add_donor.html', message="Donor added successfully!")

    return render_template('add_donor.html')


# ✅ Search Donor — case-insensitive for name + location
@app.route('/search', methods=['GET', 'POST'])
def search_donor():
    donors = []
    if request.method == 'POST':
        blood_group = request.form['blood_group'].strip().lower()
        location = request.form['location'].strip().lower()

        ref = db.reference('donors')
        all_donors = ref.get()

        if all_donors:
            for donor in all_donors.values():
                if (
                    donor['blood_group'].strip().lower() == blood_group and
                    donor['location'].strip().lower() == location
                ):
                    donors.append(donor)

    return render_template('search.html', donors=donors)


# ✅ Run locally
if __name__ == '__main__':
    app.run(debug=True)
