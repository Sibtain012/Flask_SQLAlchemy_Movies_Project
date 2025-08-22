from importlib.metadata import pass_none

from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
import requests


headers = {
    "accept": "application/json",
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJlYTg5MThkNzVjOWQ3MTYzNDQ1M2FhNmZlMDFlZWM3MCIsIm5iZiI6MTc1NTEyOTU4NC40OTUwMDAxLCJzdWIiOiI2ODlkMjZmMDczMzVhMzAzY2U2ZDdkOTkiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0.jNR2GTOaY0OkNS69cy4_a90K5Q3kpijIC1gth26cPm4",
}


app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)

# CREATE DB
class Base(DeclarativeBase):
    pass
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movies-collection.db"
db = SQLAlchemy(model_class=Base)
db.init_app(app)

# CREATE TABLE
class Movie(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=True)
    ranking: Mapped[int] = mapped_column(Integer, nullable=True)
    review: Mapped[str] = mapped_column(String(250), nullable=True)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)


with app.app_context():
    db.create_all()

    # new_movie = Movie(
    #     title="Phone Booth",
    #     year=2002,
    #     description="Publicist Stuart Shepard finds himself trapped in a phone booth, pinned down by an extortionist's sniper rifle. Unable to leave or receive outside help, Stuart's negotiation with the caller leads to a jaw-dropping climax.",
    #     rating=7.3,
    #     ranking=10,
    #     review="My favourite character was the caller.",
    #     img_url="https://image.tmdb.org/t/p/w500/tjrX2oWRCM3Tvarz38zlZM7Uc10.jpg"
    # )
    # second_movie = Movie(
    #     title="Avatar The Way of Water",
    #     year=2022,
    #     description="Set more than a decade after the events of the first film, learn the story of the Sully family (Jake, Neytiri, and their kids), the trouble that follows them, the lengths they go to keep each other safe, the battles they fight to stay alive, and the tragedies they endure.",
    #     rating=7.3,
    #     ranking=9,
    #     review="I liked the water.",
    #     img_url="https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg"
    # )
    # # db.session.add(new_movie)
    # db.session.add(second_movie)
    # db.session.commit()
class Form(FlaskForm):
    # title = StringField(label="Movie Title", validators=[DataRequired()])
    rating = StringField(label="Your rating out of 10 e.g. 7.5", validators=[DataRequired()])
    review = StringField(label="Your review", validators=[DataRequired()])
    submit = SubmitField("Submit", validators=[DataRequired()])

class AddMovieForm(FlaskForm):
    title = StringField(label="Movie Title", validators=[DataRequired()])
    # year = StringField(label="Year", validators=[DataRequired()])
    # description = StringField(label="Description", validators=[DataRequired()])
    submit = SubmitField("Submit", validators=[DataRequired()])


@app.route("/")
def home():
    result = db.session.execute(db.select(Movie).order_by(Movie.rating))
    all_movies = result.scalars().all()
    for i in range(len(all_movies)):
        all_movies[i].ranking = len(all_movies) - i
        db.session.commit()
    return render_template("index.html", movies=all_movies)

@app.route("/edit/<id>", methods=["GET", "POST"])
def edit(id):
    form = Form()
    movie = db.session.get(Movie, int(id))
    if movie:
        if form.validate_on_submit():
            movie.rating = float(form.rating.data)
            movie.review = str(form.review.data)
            db.session.commit()
            return redirect(url_for("home"))

    current_result = db.session.get(Movie, int(id))
    return render_template("edit.html", id=id, form=form , title=current_result.title)

@app.route("/delete")
def delete():
    movie_id = request.args.get("id")
    movie = db.get_or_404(Movie, movie_id)
    if movie:
        db.session.delete(movie)
        db.session.commit()
        return redirect(url_for("home"))

@app.route("/add", methods=["GET","POST"])
def add_movie():
    form = AddMovieForm()
    if form.validate_on_submit():
        global test_movie
        test_movie = str(form.title.data)

        search_results = search_movies_api(test_movie)
        return render_template("select.html", result=search_results)
    return render_template("add.html", form=form)

def search_movies_api(movie_name):
    response = requests.get(url=f"https://api.themoviedb.org/3/search/movie?query={movie_name}", headers=headers)
    result = response.json()["results"]
    return  result
@app.route("/find/<id>")
def find_movie(id):
    response = requests.get(url=f"https://api.themoviedb.org/3/movie/{id}", headers=headers)
    data = response.json()
    new_movie = Movie(
        title=data["original_title"],
        year=data["release_date"][:4],
        description=data["overview"],
        img_url=f"https://image.tmdb.org/t/p/w500{data["poster_path"]}"
    )
    db.session.add(new_movie)
    db.session.commit()
    return redirect(url_for("home"))




if __name__ == '__main__':
    app.run(debug=True)
