let accessToken = "";
require('dotenv').config();
const express = require('express');
const cors = require('cors');
const SpotifyWebApi = require('spotify-web-api-node');

const app = express();
app.use(cors());
const port = 3000;

const spotifyApi = new SpotifyWebApi({
  clientId: process.env.SPOTIFY_CLIENT_ID,
  clientSecret: process.env.SPOTIFY_CLIENT_SECRET,
  redirectUri: process.env.SPOTIFY_REDIRECT_URI
});

app.get('/login', (req, res) => {
  const scopes = [
    'user-read-private',
    'user-read-email',
    'streaming',
    'user-modify-playback-state',
    'user-read-playback-state'
  ];

  const authorizeURL = spotifyApi.createAuthorizeURL(scopes);
  res.redirect(authorizeURL);
});

app.get('/callback', async (req, res) => {
  const code = req.query.code;

  try {
    const data = await spotifyApi.authorizationCodeGrant(code);
    accessToken = data.body.access_token;
    spotifyApi.setAccessToken(accessToken);
    
    spotifyApi.setRefreshToken(data.body.refresh_token);

    res.send("Spotify connected successfully! You can close this tab.");
  } catch (error) {
    console.log(error);
    res.status(500).json({ error: "Error fetching recommendations" });
  }
});
app.get('/recommend/:mood', async (req, res) => {
    const mood = req.params.mood;
    spotifyApi.setAccessToken(accessToken);
    let query = '';
  
    if (mood === 'sad') query = 'sad calming healing';
    else if (mood === 'neutral') query = 'soft peaceful ambient';
    else if (mood === 'happy') query = 'happy uplifting cheerful';
    else if (mood === 'angry') query = 'calm relaxing stress relief';
    else query = 'lofi chill';
  
    try {
      const data = await spotifyApi.searchTracks(query, { limit: 5 });
  
      const tracks = data.body.tracks.items.map(track => ({
        name: track.name,
        artist: track.artists[0].name,
        id: track.id
      }));
  
      res.json(tracks);
    } catch (error) {
      console.log(error);
      res.send("Error fetching recommendations.");
    }
  });

app.listen(port, () => {
  console.log(`Server running on http://localhost:${port}`);
});
app.get('/search', async (req, res) => {
    const query = req.query.q;

    spotifyApi.setAccessToken(accessToken);

    try {
        const data = await spotifyApi.searchTracks(query, { limit: 5 });

        const tracks = data.body.tracks.items.map(track => ({
            name: track.name,
            artist: track.artists[0].name,
            url: track.external_urls.spotify
        }));

        res.json(tracks);

    } catch (err) {
        console.log(err);
        res.status(500).json({ error: "Search failed" });
    }
});