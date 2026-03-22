from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS 
from db import db
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os, time

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


#----------------USERS-----------
@app.route('/register', methods=['POST'])
def register():
    cursor = db.cursor()
    data = request.json

    cursor.execute("INSERT INTO users (email, password) VALUES (?,?)", (data['email'], generate_password_hash(data['password'])))
    db.commit()

    return jsonify({"message": "created"})

#--------------------
@app.route('/login', methods=['POST'])
def login():
    cursor = db.cursor()
    data = request.json

    cursor.execute("SELECT * FROM users WHERE email=?", (data['email'],))
    user = cursor.fetchone()

    if user and check_password_hash(user[2], data['password']):
        return jsonify({"user_id": user[0]})

    return jsonify({"message": "invalid"})

#--------------------
@app.route('/user/<int:user_id>')
def get_user(user_id):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE id=?", (user_id,))
    user = cursor.fetchone()

    return jsonify({
        "id": user[0],
        "email": user[1],
        "profile_image": user[3]
    })        


#-------------------Profile image---------------
@app.route('/upload-profile/<int:user_id>', methods=['POST'])
def upload_profile(user_id):
    cursor = db.cursor()
    file = request.files['image']

    filename = str(time.time()) +"_" + secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    cursor.execute("UPDATE users SET profile_image=? WHERE id=?", (filepath, user_id))
    db.commit()

    return jsonify({"path": filepath})


#----------------
@app.route('/uploads/<filename>')
def get_file(filename):
    cursor = db.cursor()
    return send_from_directory(UPLOAD_FOLDER, filename)


#----------------------Items----------------
@app.route('/items', methods=['POST'])
def add_item():
    cursor = db.cursor()
    data = request.json

    cursor.execute("INSERT INTO items (name,user_id) VALUES (?,?)", (data['name'],data['user_id']))
    db.commit()

    return jsonify({"message": "added"})


#-----------
@app.route('/items/<int:user_id>')
def get_items(user_id):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM items WHERE user_id=?", (user_id,))
    item = cursor.fetchall()

    return jsonify([
        {"id": i[0], "name": i[1]} for i in item
    ])                

#-----------
@app.route('/item/<int:item_id>')
def get_item(item_id):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM items WHERE id=?", (item_id,))
    item = cursor.fetchone()

    return jsonify({
        "id": item[0],
        "name": item[1]
    })

#-----------
@app.route('/delete-item/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM items WHERE id=?", (item_id,))
    db.commit()

    return jsonify({"message": "item deleted"})



#----------------------Notes--------------
@app.route('/notes', methods=['POST'])
def add_note():
    cursor = db.cursor()
    data = request.json

    cursor.execute("INSERT INTO notes (context, item_id) VALUES (?,?)", (data['content'], data['item_id']))
    db.commit()

    return jsonify({"message": "added"})


#----------
@app.route('/notes/<int:item_id>')
def get_notes(item_id):
    cursor = db.cursor()

    cursor.execute("SELECT * FROM notes WHERE item_id=?", (item_id,))
    notes = cursor.fetchall()

    return jsonify([
        {"id": n[0], "content": n[1]} for n in notes
    ])   


#-------
@app.route('/delete-note/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM notes WHERE id=?", (note_id,))
    db.commit()

    return jsonify({"message": "deleted"})  



#------------------Files-------------
@app.route('/upload-file/<int:item_id>', methods=['POST'])
def upload_file(item_id):
    cursor = db.cursor()
    file = request.files['file']

    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    cursor.execute("INSERT INTO files (file_path, item_id) VALUES (?,?)", (filepath, item_id))
    db.commit()
    return jsonify({"message": "uploaded"})

#-----------
@app.route('/files/<int:item_id>')
def get_files(item_id):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM files WHERE item_id=?", (item_id,))
    files = cursor.fetchall()

    return jsonify([
        {"id": f[0], "path": f[1]} for f in files
    ])    


#-----
@app.route('/delete-file/<int:file_id>', methods=['DELETE'])
def delete_file(file_id):
    cursor = db.cursor()

    cursor.execute("SELECT file_path FROM files WHERE id=?", (file_id,))
    file = cursor.fetchone()

    if file:
        import os
        if os.path.exists(file[0]):
            os.remove(file[0])

    cursor.execute("DELETE FROM files WHERE id=?", (file_id,))
    db.commit()

    return jsonify({"message": "file deleted"})


#------------Calender------------
@app.route('/appointments', methods=['POST'])
def add_appointment():
    cursor = db.cursor()

    data = request.json

    cursor.execute(
        "INSERT INTO appointments (title, date, item_id, user_id) VALUES (?, ?, ?, ?)",
        (data['title'], data['date'], data['item_id'], data['user_id'])
    )

    db.commit()

    return jsonify({"message": "added"})

    
#------------------
@app.route('/appointments/<int:user_id>')
def get_appointments(user_id):
    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM appointments WHERE user_id=?",
        (user_id,)
    )

    data = cursor.fetchall()

    return jsonify([
        {"title": d[1], "date": d[2]} for d in data
    ])    

#-------------------Run-----------
if __name__ == '__main__':
    app.run(debug=True)