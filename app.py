from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "clave_secreta"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///eventos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# MODELOS

class Evento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.String(200), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora = db.Column(db.Time, nullable=False)

    registros = db.relationship('Registro', backref='evento', cascade="all, delete")

class Registro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre_alumno = db.Column(db.String(100), nullable=False)
    evento_id = db.Column(db.Integer, db.ForeignKey('evento.id'), nullable=False)

with app.app_context():
    db.create_all()

# RUTA PRINCIPAL

@app.route('/')
def inicio():
    eventos = Evento.query.order_by(Evento.fecha).all()
    return render_template('index.html', eventos=eventos)

# CREAR EVENTO

@app.route('/crear_evento', methods=['GET', 'POST'])
def crear_evento():
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        fecha = datetime.strptime(request.form['fecha'], "%Y-%m-%d").date()
        hora = datetime.strptime(request.form['hora'], "%H:%M").time()

        nuevo_evento = Evento(
            nombre=nombre,
            descripcion=descripcion,
            fecha=fecha,
            hora=hora
        )

        db.session.add(nuevo_evento)
        db.session.commit()

        flash("✅ El evento se ha creado con éxito")
        return redirect(url_for('inicio'))

    return render_template('crear_evento.html')

# REGISTRAR ALUMNO

@app.route('/registrar/<int:evento_id>', methods=['POST'])
def registrar(evento_id):
    nombre_alumno = request.form['nombre_alumno']

    nuevo_registro = Registro(
        nombre_alumno=nombre_alumno,
        evento_id=evento_id
    )

    db.session.add(nuevo_registro)
    db.session.commit()

    return redirect(url_for('inicio'))

import os

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))