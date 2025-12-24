import pickle
import streamlit as st
import requests

if "show_trailer" not in st.session_state:
    st.session_state.show_trailer = False

if "trailer_url" not in st.session_state:
    st.session_state.trailer_url = None

if "trailer_title" not in st.session_state:
    st.session_state.trailer_title = None



def fetch_poster(movie_id):
    url = "https://api.themoviedb.org/3/movie/{}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US".format(movie_id)
    data = requests.get(url)
    data = data.json()
    poster_path = data['poster_path']
    full_path = "https://image.tmdb.org/t/p/w500/" + poster_path
    return full_path


@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
        api_key = "8265bd1679663a7ea12ac168da84d2e8"

        headers = {
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }

        # 1️⃣ Try main movie endpoint
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={api_key}"
        try:
            response = requests.get(url, headers=headers, timeout=5)
            data = response.json()
            if data.get("poster_path"):
                return "https://image.tmdb.org/t/p/w500" + data["poster_path"]
        except:
            pass

        # 2️⃣ Fallback to images endpoint
        images_url = f"https://api.themoviedb.org/3/movie/{movie_id}/images?api_key={api_key}"
        try:
            response = requests.get(images_url, headers=headers, timeout=5)
            data = response.json()
            posters = data.get("posters", [])
            if posters:
                return "https://image.tmdb.org/t/p/w500" + posters[0]["file_path"]
        except:
            pass

        # 3️⃣ Final fallback
        return "https://via.placeholder.com/500x750?text=Poster+Not+Available"
@st.cache_data(show_spinner=False)
def fetch_trailer(movie_id):
    api_key = "8265bd1679663a7ea12ac168da84d2e8"
    url = f"https://api.themoviedb.org/3/movie/{movie_id}/videos?api_key={api_key}"

    try:
        response = requests.get(url, timeout=5)
        data = response.json()

        # Prefer official trailers
        for video in data.get("results", []):
            if video.get("site") == "YouTube" and video.get("type") in ["Trailer", "Teaser"]:
                return f"https://www.youtube.com/watch?v={video['key']}"

        # Fallback: ANY YouTube video
        for video in data.get("results", []):
            if video.get("site") == "YouTube":
                return f"https://www.youtube.com/watch?v={video['key']}"

    except Exception as e:
        print(e)

    return None


def recommend(movie):
    index = movies[movies['title'] == movie].index[0]

    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movie_names = []
    recommended_movie_posters = []
    recommended_movie_trailers = []

    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]]['id']

        recommended_movie_names.append(movies.iloc[i[0]]['title'])
        recommended_movie_posters.append(fetch_poster(movie_id))
        recommended_movie_trailers.append(fetch_trailer(movie_id))

    return recommended_movie_names, recommended_movie_posters, recommended_movie_trailers



st.header('Movie Recommender System')
movies = pickle.load(open('movie_list.pkl', 'rb'))
similarity = pickle.load(open('model/similarity.pkl','rb'))
#similarity = pickle.load(open('model/similarity.pkl','rb'))

movie_list = movies['title'].values
selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movie_list
)
st.set_page_config(
    page_title="Movie Recommender",
    layout="wide"  # 🔥 THIS MAKES VIDEOS BIGGER
)

if st.button("Show Recommendation"):
    names, posters, trailers = recommend(selected_movie)

    cols = st.columns(5)

    for i in range(5):
        with cols[i]:
            st.text(names[i])
            st.image(posters[i])

            if trailers[i] is not None:
                st.video(trailers[i])
            else:
                st.caption("Trailer not available")


if st.session_state.show_trailer:


    @st.dialog(st.session_state.trailer_title)
    def trailer_dialog():
        st.video(st.session_state.trailer_url)

        if st.button("Close"):
            st.session_state.show_trailer = False
            st.session_state.trailer_url = None
            st.session_state.trailer_title = None

    trailer_dialog()







