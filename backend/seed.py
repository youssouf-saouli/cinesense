# -*- coding: utf-8 -*-
"""Demo data so visitors can try the app immediately.

Posters are NOT stored in the repo: `poster_path` is the TMDB path and the
frontend loads https://image.tmdb.org/t/p/<size><poster_path> from TMDB's CDN.
Synopses are original short summaries written for this project.
"""

from models import db, User, Movie, Rating, Review

# One film for each genre shown on the site.
# (title, genre, year, director, poster_path, synopsis EN, synopsis FR)
MOVIES = [
    ("Inception", "Science-Fiction", 2010, "Christopher Nolan", "/ljsZTbVsrQSqZgWeep2B1QiDKuh.jpg",
     "A specialist in stealing secrets from dreams is offered one last job: planting an idea instead of taking one.",
     "Un spécialiste du vol de secrets dans les rêves accepte une dernière mission : implanter une idée plutôt que d'en voler une."),
    ("The Godfather", "Crime", 1972, "Francis Ford Coppola", "/3bhkrj58Vtu7enYsRolD1fZdja1.jpg",
     "The youngest son of a New York mafia family is slowly drawn into the business he swore to stay away from.",
     "Le fils cadet d'une famille mafieuse new-yorkaise est peu à peu entraîné dans les affaires qu'il voulait fuir."),
    ("Spirited Away", "Animation", 2001, "Hayao Miyazaki", "/jUo8cNmU400WtZiJss45HNXlQ2e.jpg",
     "Lost in a world of spirits, ten-year-old Chihiro works in a bathhouse for the gods to free her parents.",
     "Perdue dans un monde d'esprits, Chihiro, dix ans, travaille dans des bains pour les dieux afin de sauver ses parents."),
    ("The Dark Knight", "Action", 2008, "Christopher Nolan", "/qJ2tW6WMUDux911r6m7haRef0WH.jpg",
     "Batman, a determined district attorney and a police lieutenant face the Joker, who wants to watch Gotham burn.",
     "Batman, un procureur intègre et un lieutenant de police affrontent le Joker, bien décidé à faire sombrer Gotham."),
    ("Parasite", "Thriller", 2019, "Bong Joon-ho", "/7IiTTgloJzvGI1TAYymCfbfl3vT.jpg",
     "A poor family cons its way, one job at a time, into the household of a wealthy Seoul family.",
     "Une famille pauvre s'infiltre, emploi après emploi, dans la maison d'une riche famille de Séoul."),
    ("Amélie", "Comedy", 2001, "Jean-Pierre Jeunet", "/nSxDa3M9aMvGVLoItzWTepQ5h5d.jpg",
     "A shy Montmartre waitress secretly arranges small joys for the people around her, while avoiding her own.",
     "Une serveuse timide de Montmartre orchestre en secret le bonheur des autres, en oubliant le sien."),
    ("Whiplash", "Drama", 2014, "Damien Chazelle", "/7fn624j5lj3xTme2SgiLCeuedmO.jpg",
     "A young jazz drummer is pushed to breaking point by a ruthless conservatory instructor.",
     "Un jeune batteur de jazz est poussé à bout par un professeur de conservatoire impitoyable."),
    ("The Shining", "Horror", 1980, "Stanley Kubrick", "/uAR0AWqhQL1hQa69UDEbb2rE5Wx.jpg",
     "A writer looks after an empty mountain hotel for the winter with his family, and the place starts to work on his mind.",
     "Un écrivain garde un hôtel de montagne vide tout l'hiver avec sa famille, et le lieu s'empare peu à peu de son esprit."),
    ("La La Land", "Romance", 2016, "Damien Chazelle", "/uDO8zWDhfWwoFdKS4fzkUJt0Rf0.jpg",
     "In Los Angeles, an actress and a jazz pianist fall in love while each one chases a dream that pulls them apart.",
     "À Los Angeles, une actrice et un pianiste de jazz tombent amoureux, chacun poursuivant un rêve qui les éloigne."),
    ("Free Solo", "Documentary", 2018, "Elizabeth Chai Vasarhelyi & Jimmy Chin", "/v4QfYZMACODlWul9doN9RxE99ag.jpg",
     "Climber Alex Honnold prepares to go up the 900-metre wall of El Capitan alone and without a rope.",
     "Le grimpeur Alex Honnold se prépare à gravir seul et sans corde les 900 mètres de la paroi d'El Capitan."),
]

# (movie index, review) — each review refers to its own film
REVIEWS = [
    (0, "Amazing concept and Hans Zimmer's soundtrack is brilliant, I loved it."),
    (0, "A bit confusing with all the dream levels, but great visuals."),
    (1, "A true masterpiece, the best crime movie ever made."),
    (2, "Beautiful and touching, Miyazaki at his best, perfect for all ages."),
    (3, "Heath Ledger's Joker is incredible. Fantastic movie."),
    (4, "Stunning and smart, the twist is brilliant. Highly recommend."),
    (5, "Charming and poetic, Paris has never looked so lovely."),
    (6, "Intense and stressful, the final drum solo is amazing."),
    (7, "Too long and slow at the start, a little boring despite the great hotel."),
    (8, "Lovely songs and colours, the ending is beautiful and sad."),
    (9, "Incredible courage, I was scared the whole time and I loved it."),
]


def seed_if_empty():
    if Movie.query.first():
        return
    demo = User(username="demo", email="demo@films.local")
    critic = User(username="critic", email="critic@films.local")
    db.session.add_all([demo, critic])
    movies = [Movie(title=t, genre=g, release_year=y, director=d, poster_path=p,
                    description=en, description_fr=fr)
              for t, g, y, d, p, en, fr in MOVIES]
    db.session.add_all(movies)
    db.session.flush()
    for i, m in enumerate(movies):
        db.session.add(Rating(user_id=critic.id, movie_id=m.id, score=float(3 + i % 3)))
    for idx, text in REVIEWS:
        db.session.add(Review(user_id=critic.id, movie_id=movies[idx].id, content=text))
    db.session.commit()
